import pandas as pd


def search_students(
    df: pd.DataFrame, keyword: str = "", lop: str = "Tất cả"
) -> pd.DataFrame:
    result = df.copy()
    if lop != "Tất cả":
        result = result[result["lop"] == lop]
    keyword = keyword.strip().lower()
    if keyword:
        result = result[
            result["mssv"].str.lower().str.contains(keyword, na=False)
            | result["ho_ten"].str.lower().str.contains(keyword, na=False)
        ]
    return result


def add_student(
    df: pd.DataFrame, mssv: str, name: str, lop: str, email: str
) -> tuple[pd.DataFrame, list[str]]:
    mssv, name, lop, email = (
        value.strip() for value in (mssv, name, lop, email)
    )
    errors = []
    if not mssv or not name or not lop:
        errors.append("MSSV, họ tên và lớp không được để trống.")
    if mssv and (df["mssv"] == mssv).any():
        errors.append("MSSV đã tồn tại.")
    if errors:
        return df, errors

    new_student = pd.DataFrame(
        [{"mssv": mssv, "ho_ten": name, "lop": lop, "email": email}]
    )
    return pd.concat([df, new_student], ignore_index=True), []


def update_student(
    df: pd.DataFrame, mssv: str, name: str, lop: str, email: str
) -> tuple[pd.DataFrame, list[str]]:
    name, lop, email = name.strip(), lop.strip(), email.strip()
    if not name or not lop:
        return df, ["Họ tên và lớp không được để trống."]

    updated = df.copy()
    mask = updated["mssv"] == mssv
    updated.loc[mask, ["ho_ten", "lop", "email"]] = [name, lop, email]
    return updated, []


def delete_student(df: pd.DataFrame, mssv: str) -> pd.DataFrame:
    return df[df["mssv"] != mssv].copy()


def import_students(
    current: pd.DataFrame, incoming: pd.DataFrame
) -> tuple[pd.DataFrame, dict]:
    required = {"mssv", "ho_ten", "lop", "email"}
    if not required.issubset(incoming.columns):
        return current, {"error": "CSV thiếu cột: mssv, ho_ten, lop, email"}

    result = current.copy()
    duplicate = 0
    added = 0
    invalid = []
    for _, row in incoming.fillna("").iterrows():
        mssv = str(row["mssv"]).strip()
        name = str(row["ho_ten"]).strip()
        lop = str(row["lop"]).strip()
        email = str(row["email"]).strip()
        if not mssv or not name or not lop:
            invalid.append(f"{mssv or '(thiếu MSSV)'}: thiếu dữ liệu")
        elif (result["mssv"] == mssv).any():
            duplicate += 1
        else:
            result = pd.concat(
                [
                    result,
                    pd.DataFrame(
                        [{"mssv": mssv, "ho_ten": name, "lop": lop, "email": email}]
                    ),
                ],
                ignore_index=True,
            )
            added += 1

    return result, {
        "added": added,
        "duplicate": duplicate,
        "invalid": invalid,
    }
