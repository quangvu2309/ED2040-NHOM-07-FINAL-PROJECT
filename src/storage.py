from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SCHEMAS = {
    "students": ["mssv", "ho_ten", "lop", "email"],
    "assignments": ["id", "tieu_de", "mo_ta", "lop", "han_nop"],
    "submissions": ["assignment_id", "mssv", "thoi_gian_nop", "ghi_chu", "diem"],
}


def init_data() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, columns in SCHEMAS.items():
        path = DATA_DIR / f"{name}.csv"
        if not path.exists():
            pd.DataFrame(columns=columns).to_csv(
                path, index=False, encoding="utf-8-sig"
            )


def load(name: str) -> pd.DataFrame:
    if name not in SCHEMAS:
        raise ValueError(f"Unknown data table: {name}")

    path = DATA_DIR / f"{name}.csv"
    if not path.exists():
        return pd.DataFrame(columns=SCHEMAS[name])

    df = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    if name == "students":
        df = df.rename(
            columns={
                "student_id": "mssv",
                "name": "ho_ten",
                "class_name": "lop",
                "phone": "email",
            }
        )
    elif name == "assignments":
        df = df.rename(
            columns={
                "assignment_id": "id",
                "title": "tieu_de",
                "description": "mo_ta",
                "class_name": "lop",
            }
        )
        if "han_nop" not in df.columns and "due_date" in df.columns:
            due_dates = df["due_date"].fillna("").astype(str).str.replace(
                r"T.*$", "", regex=True
            )
            df["han_nop"] = due_dates + " 23:59"

    for column in SCHEMAS[name]:
        if column not in df.columns:
            df[column] = ""
    return df


def save(name: str, df: pd.DataFrame) -> None:
    if name not in SCHEMAS:
        raise ValueError(f"Unknown data table: {name}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_DIR / f"{name}.csv", index=False, encoding="utf-8-sig")
