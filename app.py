import streamlit as st

from src import storage
from src.pages.login import page_login
from src.pages.student import page_student
from src.pages.teacher import page_teacher
from src.ui import apply_styles


st.set_page_config(page_title="Bài tập và hạn nộp", page_icon="📘", layout="wide")
storage.init_data()
apply_styles()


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
