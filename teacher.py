from datetime import datetime, time, timedelta

import pandas as pd
import streamlit as st

from src import assignments as asg
from src import storage
from src import students as stu
from src.ui import LABELS, card, csv_bytes, flash, show


def page_overview() -> None:
    st.header("🌈 Tổng quan")
    students, assignments, submissions = (
        storage.load(name) for name in ("students", "assignments", "submissions")
    )
    now = datetime.now()
    soon = [
        row for _, row in assignments.iterrows()
        if timedelta(0) <= asg.parse(row["han_nop"]) - now <= timedelta(hours=48)
    ]
    rows = []
    for _, row in assignments.iterrows():
        progress = asg.class_progress(row, students, submissions, now)
        done = (
            progress["trang_thai"].isin(asg.DONE).sum()
            if "trang_thai" in progress.columns
            else 0
        )
        rows.append({
            "Bài tập": row["tieu_de"],
            "Đã nộp": int(done),
            "Chưa nộp": len(progress) - int(done),
        })

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Học viên", len(students))
    c2.metric("Bài tập", len(assignments))
    c3.metric("Sắp đến hạn (48 giờ)", len(soon))
    total_done = sum(row["Đã nộp"] for row in rows)
    total = sum(row["Đã nộp"] + row["Chưa nộp"] for row in rows)
    c4.metric("Tỉ lệ nộp chung", f"{round(total_done * 100 / total)}%" if total else "0%")

    if rows:
        st.subheader("Tiến độ nộp theo bài")
        st.bar_chart(pd.DataFrame(rows).set_index("Bài tập"), color=["#2E9E7B", "#D64933"])
    else:
        st.info("Chưa có bài tập nào.")


def page_students() -> None:
    st.header("👥 Quản lý học viên")
    df = storage.load("students")
    tab_list, tab_add, tab_edit, tab_csv = st.tabs(
        ["Danh sách", "Thêm học viên", "Sửa hoặc xóa", "Nhập và xuất CSV"]
    )

    with tab_list:
        c1, c2 = st.columns([2, 1])
        keyword = c1.text_input("Tìm theo MSSV hoặc họ tên")
        lop = c2.selectbox(
            "Lớp",
            ["Tất cả"] + sorted(df["lop"].dropna().unique()) if not df.empty else ["Tất cả"],
        )
        result = stu.search_students(df, keyword, lop)
        st.caption(f"Hiển thị {len(result)} / {len(df)} học viên")
        show(result) if not result.empty else st.info("Không có học viên phù hợp.")

    with tab_add:
        with st.form("add_student", clear_on_submit=True):
            c1, c2 = st.columns(2)
            mssv = c1.text_input("MSSV")
            name = c2.text_input("Họ tên")
            lop = c1.text_input("Lớp")
            email = c2.text_input("Email (không bắt buộc)")
            if st.form_submit_button("Thêm học viên"):
                updated, errors = stu.add_student(df, mssv, name, lop, email)
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    storage.save("students", updated)
                    flash(f"Đã thêm {name.strip()} ({mssv.strip()}).")

    with tab_edit:
        if df.empty:
            st.info("Danh sách đang trống.")
        else:
            picked = st.selectbox(
                "Chọn học viên",
                df["mssv"],
                format_func=lambda mssv: (
                    f"{mssv} – {df.loc[df['mssv'] == mssv, 'ho_ten'].iloc[0]}"
                ),
            )
            current = df[df["mssv"] == picked].iloc[0]
            with st.form("edit_student"):
                c1, c2 = st.columns(2)
                name = c1.text_input("Họ tên", current["ho_ten"])
                lop = c2.text_input("Lớp", current["lop"])
                email = c1.text_input("Email", current["email"])
                if st.form_submit_button("Lưu thay đổi"):
                    updated, errors = stu.update_student(df, picked, name, lop, email)
                    if errors:
                        for error in errors:
                            st.error(error)
                    else:
                        storage.save("students", updated)
                        flash(f"Đã cập nhật {picked}.")

            st.divider()
            confirm = st.checkbox(
                "Tôi hiểu: xóa học viên sẽ xóa các bài đã nộp của học viên này"
            )
            if st.button("Xóa học viên", disabled=not confirm):
                storage.save("students", stu.delete_student(df, picked))
                storage.save(
                    "submissions",
                    asg.remove_student_submissions(storage.load("submissions"), picked),
                )
                flash(f"Đã xóa {picked}.")

    with tab_csv:
        st.download_button(
            "Tải danh sách hiện tại (CSV)",
            csv_bytes(df),
            "danh_sach_hoc_vien.csv",
        )
        uploaded = st.file_uploader(
            "Nhập danh sách từ CSV",
            type=["csv"],
            help="Cột: mssv, ho_ten, lop, email",
        )
        if uploaded:
            try:
                incoming = pd.read_csv(uploaded, dtype=str, encoding="utf-8-sig").fillna("")
                st.dataframe(incoming.head(10), hide_index=True, use_container_width=True)
                if st.button("Nhập vào hệ thống"):
                    updated, report = stu.import_students(df, incoming)
                    if "error" in report:
                        st.error(report["error"])
                    else:
                        storage.save("students", updated)
                        st.success(
                            f"Thêm mới {report['added']}, bỏ qua trùng MSSV "
                            f"{report['duplicate']}, lỗi {len(report['invalid'])}."
                        )
                        for message in report["invalid"]:
                            st.warning(message)
            except Exception:
                st.error("Không đọc được tệp CSV.")


def page_assignments() -> None:
    st.header("📝 Bài tập")
    students, assignments, submissions = (
        storage.load(name) for name in ("students", "assignments", "submissions")
    )
    tab_progress, tab_new = st.tabs(["Tiến độ từng bài", "Tạo bài tập mới"])

    with tab_progress:
        if assignments.empty:
            st.info("Chưa có bài tập nào.")
        else:
            aid = st.selectbox(
                "Chọn bài tập",
                assignments["id"],
                format_func=lambda value: assignments.loc[
                    assignments["id"].astype(str) == str(value), "tieu_de"
                ].iloc[0],
            )
            row = assignments[assignments["id"].astype(str) == str(aid)].iloc[0]
            status = (
                "Còn thời gian"
                if asg.parse(row["han_nop"]) > datetime.now()
                else "Quá hạn"
            )
            card(row, status)
            progress = asg.class_progress(row, students, submissions, datetime.now())
            only_missing = st.checkbox("Chỉ hiện học viên chưa nộp")
            view = progress[~progress["trang_thai"].isin(asg.DONE)] if only_missing else progress
            show(view)
            st.download_button(
                "Tải bảng tiến độ (CSV)",
                csv_bytes(progress),
                f"tien_do_bai_{aid}.csv",
            )
            confirm = st.checkbox("Tôi muốn xóa bài tập này")
            if confirm and st.button("Xác nhận xóa bài tập"):
                updated_assignments, updated_submissions = asg.delete_assignment(
                    assignments, submissions, aid
                )
                storage.save("assignments", updated_assignments)
                storage.save("submissions", updated_submissions)
                flash("Đã xóa bài tập.")

    with tab_new:
        with st.form("new_assignment", clear_on_submit=True):
            title = st.text_input("Tiêu đề")
            description = st.text_area("Mô tả / yêu cầu")
            c1, c2, c3 = st.columns(3)
            due_date = c1.date_input(
                "Ngày hết hạn", datetime.now().date() + timedelta(days=7)
            )
            due_time = c2.time_input("Giờ hết hạn", time(23, 59))
            classes = (
                ["Tất cả"] + sorted(students["lop"].dropna().unique())
                if not students.empty
                else ["Tất cả"]
            )
            lop = c3.selectbox("Giao cho lớp", classes)
            if st.form_submit_button("Tạo bài tập"):
                updated, errors = asg.add_assignment(
                    assignments,
                    title,
                    description,
                    datetime.combine(due_date, due_time),
                    lop,
                )
                if errors:
                    st.error(errors[0])
                else:
                    storage.save("assignments", updated)
                    flash("Đã tạo bài tập.")


def page_grading() -> None:
    st.header("📊 Chấm điểm")
    students, assignments, submissions = (
        storage.load(name) for name in ("students", "assignments", "submissions")
    )
    if assignments.empty:
        st.info("Chưa có bài tập để chấm.")
        return
    aid = st.selectbox(
        "Chọn bài tập",
        assignments["id"],
        format_func=lambda value: assignments.loc[
            assignments["id"].astype(str) == str(value), "tieu_de"
        ].iloc[0],
    )
    row = assignments[assignments["id"].astype(str) == str(aid)].iloc[0]
    progress = asg.class_progress(row, students, submissions, datetime.now())
    submitted = progress[progress["trang_thai"].isin(asg.DONE)].reset_index(drop=True)
    if submitted.empty:
        st.info("Chưa có học viên nào nộp bài.")
        return

    edited = st.data_editor(
        submitted[["mssv", "ho_ten", "trang_thai", "ghi_chu", "diem"]].rename(
            columns=LABELS
        ),
        hide_index=True,
        use_container_width=True,
        disabled=["MSSV", "Họ tên", "Trạng thái", "Ghi chú"],
    )
    if st.button("Lưu điểm"):
        errors = []
        for _, item in edited.iterrows():
            if str(item["Điểm"]).strip() in ("", "nan", "None"):
                continue
            submissions, error = asg.grade(
                submissions, aid, item["MSSV"], item["Điểm"]
            )
            if error:
                errors.append(f"{item['MSSV']}: {error}")
        if errors:
            for error in errors:
                st.error(error)
        else:
            storage.save("submissions", submissions)
            flash("Đã lưu điểm.")


def page_teacher() -> None:
    page = st.sidebar.radio("Chức năng", ["Tổng quan", "Học viên", "Bài tập", "Chấm điểm"])
    {
        "Tổng quan": page_overview,
        "Học viên": page_students,
        "Bài tập": page_assignments,
        "Chấm điểm": page_grading,
    }[page]()
