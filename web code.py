import html
import os
from datetime import datetime, time, timedelta

import pandas as pd
import streamlit as st

from src import assignments as asg
from src import storage
from src import students as stu


st.set_page_config(page_title="Bài tập và hạn nộp", page_icon="📘", layout="wide")
storage.init_data()

TEACHER_PASSWORD = os.environ.get("TEACHER_PASSWORD", "giaovien123")
COLORS = {
    "Đã nộp": "#2E9E7B",
    "Nộp trễ": "#8A6FBF",
    "Quá hạn": "#D64933",
    "Sắp đến hạn": "#E89F2C",
    "Còn thời gian": "#3B7DB5",
}
LABELS = {
    "mssv": "MSSV",
    "ho_ten": "Họ tên",
    "lop": "Lớp",
    "email": "Email",
    "trang_thai": "Trạng thái",
    "thoi_gian_nop": "Nộp lúc",
    "ghi_chu": "Ghi chú",
    "diem": "Điểm",
}


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800&display=swap');
    html, body, [class*="css"] { font-family: "Nunito", sans-serif; }
    .stApp {
        background:
            radial-gradient(circle at 10% 12%, rgba(255, 194, 216, .38) 0 70px, transparent 71px),
            radial-gradient(circle at 90% 18%, rgba(187, 220, 255, .42) 0 95px, transparent 96px),
            linear-gradient(135deg, #fffaf2 0%, #f4efff 100%);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #e8ddff 0%, #fff1f6 100%);
        border-right: 1px solid rgba(117, 97, 157, .12);
    }
    [data-testid="stMetric"] {
        background: rgba(255,255,255,.92);
        border-radius: 18px;
        padding: 16px;
        box-shadow: 0 8px 20px rgba(106,87,145,.10);
    }
    .stButton > button {
        border: 0;
        border-radius: 999px;
        background: linear-gradient(135deg, #ffb2ca, #b9a7e8);
        color: #4d4561;
        font-weight: 800;
        box-shadow: 0 7px 16px rgba(103,84,142,.14);
    }
    .card {
        --c: #3B7DB5;
        background: rgba(255,255,255,.96);
        border-left: 8px solid var(--c);
        border-radius: 18px;
        padding: 16px 18px;
        margin: 10px 0;
        box-shadow: 0 8px 20px rgba(106,87,145,.09);
    }
    .badge {
        --c: #3B7DB5;
        float: right;
        background: color-mix(in srgb, var(--c) 16%, white);
        color: var(--c);
        border-radius: 999px;
        padding: 4px 10px;
        font-size: 13px;
        font-weight: 800;
    }
    .muted { color: #7b7489; margin: 5px 0; font-size: 14px; }
    .mascot {
        position: fixed;
        right: 22px;
        bottom: 18px;
        z-index: 999;
        font-size: 52px;
        animation: hop 2.3s ease-in-out infinite;
        filter: drop-shadow(0 8px 6px rgba(86,68,120,.18));
    }
    .stationery {
        position: fixed;
        left: 5px;
        bottom: 10px;
        z-index: 998;
        font-size: 42px;
        animation: drift 4s ease-in-out infinite;
    }
    @keyframes hop { 0%,100% { transform: translateY(0) rotate(-4deg); } 50% { transform: translateY(-13px) rotate(4deg); } }
    @keyframes drift { 0%,100% { transform: translateX(0) rotate(-3deg); } 50% { transform: translateX(22px) rotate(3deg); } }
    </style>
    <div class="stationery">📚 ✏️</div>
    <div class="mascot">🦉</div>
    """,
    unsafe_allow_html=True,
)


def flash(message: str) -> None:
    st.session_state["flash"] = message
    st.rerun()


def card(row: pd.Series, status: str, extra: str = "") -> None:
    color = COLORS[status]
    left = "" if status in asg.DONE else f" – {asg.time_left(row['han_nop'], datetime.now())}"
    st.markdown(
        f"<div class='card' style='--c:{color}'><b>{html.escape(row['tieu_de'])}</b>"
        f"<span class='badge' style='--c:{color}'>{status}</span>"
        f"<div class='muted'>Hạn nộp: {row['han_nop']}{left} | Lớp: {html.escape(row['lop'])}</div>"
        f"<div>{html.escape(row.get('mo_ta', ''))}</div>{extra}</div>",
        unsafe_allow_html=True,
    )


def show(df: pd.DataFrame) -> None:
    st.dataframe(df.rename(columns=LABELS), hide_index=True, use_container_width=True)


def csv_bytes(df: pd.DataFrame) -> bytes:
    return df.rename(columns=LABELS).to_csv(index=False).encode("utf-8-sig")


def page_login() -> None:
    st.title("📘 Bài tập và hạn nộp")
    st.write("Theo dõi bài tập, hạn nộp và tiến độ của cả lớp.")
    student_tab, teacher_tab = st.tabs(["Học viên", "Giáo viên"])

    with student_tab:
        mssv = st.text_input("Nhập MSSV của bạn", key="login_mssv").strip()
        if st.button("Vào xem bài tập"):
            students = storage.load("students")
            if (students["mssv"] == mssv).any():
                st.session_state.update(role="student", mssv=mssv)
                st.rerun()
            st.error("Không tìm thấy MSSV này.")

    with teacher_tab:
        password = st.text_input("Mật khẩu giáo viên", type="password")
        if st.button("Đăng nhập giáo viên"):
            if password == TEACHER_PASSWORD:
                st.session_state["role"] = "teacher"
                st.rerun()
            st.error("Mật khẩu chưa đúng.")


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
        lop = c2.selectbox("Lớp", ["Tất cả"] + sorted(df["lop"].dropna().unique()) if not df.empty else ["Tất cả"])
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
                format_func=lambda mssv: f"{mssv} – {df.loc[df['mssv'] == mssv, 'ho_ten'].iloc[0]}",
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
            confirm = st.checkbox("Tôi hiểu: xóa học viên sẽ xóa các bài đã nộp của học viên này")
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
                            f"Thêm mới {report['added']}, bỏ qua trùng MSSV {report['duplicate']}, "
                            f"lỗi {len(report['invalid'])}."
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
            status = "Còn thời gian" if asg.parse(row["han_nop"]) > datetime.now() else "Quá hạn"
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
            due_date = c1.date_input("Ngày hết hạn", datetime.now().date() + timedelta(days=7))
            due_time = c2.time_input("Giờ hết hạn", time(23, 59))
            lop = c3.selectbox("Giao cho lớp", ["Tất cả"] + sorted(students["lop"].dropna().unique()) if not students.empty else ["Tất cả"])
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
        submitted[["mssv", "ho_ten", "trang_thai", "ghi_chu", "diem"]].rename(columns=LABELS),
        hide_index=True,
        use_container_width=True,
        disabled=["MSSV", "Họ tên", "Trạng thái", "Ghi chú"],
    )
    if st.button("Lưu điểm"):
        errors = []
        for _, item in edited.iterrows():
            if str(item["Điểm"]).strip() in ("", "nan", "None"):
                continue
            submissions, error = asg.grade(submissions, aid, item["MSSV"], item["Điểm"])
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


def page_student() -> None:
    mssv = st.session_state["mssv"]
    students, assignments, submissions = (
        storage.load(name) for name in ("students", "assignments", "submissions")
    )
    me = students[students["mssv"] == mssv]
    if me.empty:
        st.error("Tài khoản này không còn trong danh sách.")
        return
    me = me.iloc[0]
    st.header(f"Xin chào, {me['ho_ten']}")
    st.caption(f"MSSV {mssv} • Lớp {me['lop']}")

    mine = asg.for_class(assignments, me["lop"]).sort_values("han_nop")
    now = datetime.now()
    todo, finished = [], []
    for _, row in mine.iterrows():
        submission = submissions[
            (submissions["assignment_id"].astype(str) == str(row["id"]))
            & (submissions["mssv"] == mssv)
        ]
        sub = submission.iloc[0] if not submission.empty else None
        status = asg.status_of(
            row["han_nop"],
            sub["thoi_gian_nop"] if sub is not None else "",
            now,
        )
        (finished if sub is not None else todo).append((row, status, sub))

    c1, c2, c3 = st.columns(3)
    c1.metric("Cần làm", len(todo))
    c2.metric("Đã nộp", len(finished))
    c3.metric("Quá hạn chưa nộp", sum(1 for _, status, _ in todo if status == "Quá hạn"))

    tab_todo, tab_done = st.tabs(["Việc cần làm", "Đã nộp và điểm"])
    with tab_todo:
        if not todo:
            st.success("Bạn đã nộp hết bài.")
        for row, status, _ in todo:
            card(row, status)
            with st.form(f"submit_{row['id']}", clear_on_submit=True):
                note = st.text_input("Ghi chú hoặc link bài làm (không bắt buộc)")
                if st.form_submit_button("Nộp bài"):
                    storage.save(
                        "submissions",
                        asg.submit(submissions, row["id"], mssv, note, datetime.now()),
                    )
                    flash(f"Đã nộp: {row['tieu_de']}")

    with tab_done:
        if not finished:
            st.info("Bạn chưa nộp bài nào.")
        for row, status, sub in finished:
            extra = (
                "<div class='muted'>"
                f"Nộp lúc {sub['thoi_gian_nop']} | "
                f"Điểm: {sub['diem'] or 'chưa chấm'}"
                "</div>"
            )
            card(row, status, extra)


def main() -> None:
    message = st.session_state.pop("flash", None)
    if message:
        st.toast(message, icon="✅")

    role = st.session_state.get("role")
    if role is None:
        page_login()
        return

    st.sidebar.write(
        "Đang đăng nhập: "
        + ("Giáo viên" if role == "teacher" else st.session_state["mssv"])
    )
    if st.sidebar.button("Đăng xuất"):
        st.session_state.clear()
        st.rerun()

    page_teacher() if role == "teacher" else page_student()


main()
