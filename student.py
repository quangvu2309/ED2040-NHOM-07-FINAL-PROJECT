from datetime import datetime

import streamlit as st

from src import assignments as asg
from src import storage
from src.ui import card, flash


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
    c3.metric(
        "Quá hạn chưa nộp",
        sum(1 for _, status, _ in todo if status == "Quá hạn"),
    )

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
