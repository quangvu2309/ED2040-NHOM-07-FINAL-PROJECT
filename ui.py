import html
from datetime import datetime

import pandas as pd
import streamlit as st

from src import assignments as asg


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


def apply_styles() -> None:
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
