from datetime import datetime
import uuid

import pandas as pd


DONE = {"Đã nộp", "Nộp trễ"}


def parse(value: str) -> datetime:
    return datetime.strptime(str(value), "%Y-%m-%d %H:%M")


def time_left(due: str, now: datetime) -> str:
    delta = parse(due) - now
    if delta.total_seconds() < 0:
        return "đã quá hạn"
    days = delta.days
    hours = delta.seconds // 3600
    if days:
        return f"còn {days} ngày {hours} giờ"
    if hours:
        return f"còn {hours} giờ"
    return "còn ít hơn 1 giờ"


def status_of(due: str, submitted_at: str, now: datetime) -> str:
    if submitted_at:
        return "Nộp trễ" if parse(submitted_at) > parse(due) else "Đã nộp"
    return "Quá hạn" if parse(due) < now else "Còn thời gian"


def for_class(assignments: pd.DataFrame, lop: str) -> pd.DataFrame:
    return assignments[
        (assignments["lop"] == "Tất cả") | (assignments["lop"] == lop)
    ].copy()


def class_progress(
    row: pd.Series,
    students: pd.DataFrame,
    submissions: pd.DataFrame,
    now: datetime,
) -> pd.DataFrame:
    students_for_assignment = students.copy()
    if row["lop"] != "Tất cả":
        students_for_assignment = students_for_assignment[
            students_for_assignment["lop"] == row["lop"]
        ]

    result = []
    for _, student in students_for_assignment.iterrows():
        matches = submissions[
            (submissions["assignment_id"].astype(str) == str(row["id"]))
            & (submissions["mssv"] == student["mssv"])
        ]
        submission = matches.iloc[0] if not matches.empty else None
        submitted_at = (
            submission["thoi_gian_nop"] if submission is not None else ""
        )
        result.append(
            {
                "mssv": student["mssv"],
                "ho_ten": student["ho_ten"],
                "lop": student["lop"],
                "trang_thai": status_of(row["han_nop"], submitted_at, now),
                "thoi_gian_nop": submitted_at,
                "ghi_chu": submission["ghi_chu"] if submission is not None else "",
                "diem": submission["diem"] if submission is not None else "",
            }
        )

    return pd.DataFrame(
        result,
        columns=[
            "mssv",
            "ho_ten",
            "lop",
            "trang_thai",
            "thoi_gian_nop",
            "ghi_chu",
            "diem",
        ],
    )


def add_assignment(
    df: pd.DataFrame,
    title: str,
    description: str,
    due: datetime,
    lop: str,
) -> tuple[pd.DataFrame, list[str]]:
    title = title.strip()
    if not title:
        return df, ["Tiêu đề không được để trống."]

    new_row = {
        "id": uuid.uuid4().hex[:10],
        "tieu_de": title,
        "mo_ta": description.strip(),
        "lop": lop,
        "han_nop": due.strftime("%Y-%m-%d %H:%M"),
    }
    return pd.concat([df, pd.DataFrame([new_row])], ignore_index=True), []


def delete_assignment(
    assignments: pd.DataFrame, submissions: pd.DataFrame, aid: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    return (
        assignments[assignments["id"].astype(str) != str(aid)].copy(),
        submissions[submissions["assignment_id"].astype(str) != str(aid)].copy(),
    )


def remove_student_submissions(
    submissions: pd.DataFrame, mssv: str
) -> pd.DataFrame:
    return submissions[submissions["mssv"] != mssv].copy()


def submit(
    submissions: pd.DataFrame,
    assignment_id: str,
    mssv: str,
    note: str,
    submitted_at: datetime,
) -> pd.DataFrame:
    result = submissions[
        ~(
            (submissions["assignment_id"].astype(str) == str(assignment_id))
            & (submissions["mssv"] == mssv)
        )
    ].copy()
    new_submission = pd.DataFrame(
        [
            {
                "assignment_id": assignment_id,
                "mssv": mssv,
                "thoi_gian_nop": submitted_at.strftime("%Y-%m-%d %H:%M"),
                "ghi_chu": note.strip(),
                "diem": "",
            }
        ]
    )
    return pd.concat([result, new_submission], ignore_index=True)


def grade(
    submissions: pd.DataFrame, assignment_id: str, mssv: str, score
) -> tuple[pd.DataFrame, str | None]:
    try:
        score = float(score)
        if score < 0 or score > 10:
            raise ValueError
    except (ValueError, TypeError):
        return submissions, "điểm phải từ 0 đến 10"

    result = submissions.copy()
    mask = (
        (result["assignment_id"].astype(str) == str(assignment_id))
        & (result["mssv"] == mssv)
    )
    result.loc[mask, "diem"] = str(score)
    return result, None
