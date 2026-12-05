import os

import streamlit as st

from src import storage


TEACHER_PASSWORD = os.environ.get("TEACHER_PASSWORD", "giaovien123")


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
