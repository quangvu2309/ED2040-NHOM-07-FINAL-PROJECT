# Bài tập và hạn nộp

Ứng dụng web dùng Streamlit để giáo viên quản lý học viên, giao bài tập, theo dõi tiến độ nộp và nhập điểm. Học viên đăng nhập bằng MSSV để xem và nộp bài.

## Chức năng

### Giáo viên

- Xem tổng quan số lượng học viên, bài tập và tiến độ nộp.
- Thêm, sửa, xóa, tìm kiếm học viên; nhập hoặc xuất danh sách CSV.
- Tạo bài tập, giao cho toàn bộ học viên hoặc một lớp cụ thể.
- Xem và tải bảng tiến độ nộp CSV.
- Chấm điểm từ 0 đến 10.

### Học viên

- Đăng nhập bằng MSSV.
- Xem bài tập theo lớp và hạn nộp.
- Nộp bài kèm ghi chú hoặc liên kết bài làm.
- Xem trạng thái nộp và điểm.

## Yêu cầu

- Python được cài đặt trên máy.
- Các thư viện trong `requirements.txt`.

## Cài đặt và chạy trên Windows

Mở PowerShell tại thư mục dự án:

```powershell
cd C:\Users\HP\Downloads\TEST
```

Nếu dự án chưa có môi trường `.venv`, tạo một lần:

```powershell
py -m venv .venv
```

Cài thư viện và khởi động ứng dụng:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

Mở trình duyệt tại [http://localhost:8502](http://localhost:8502). Chạy lệnh từ thư mục dự án để Python tìm thấy các module trong `src/`. Không cần ghép các file mã nguồn lại với nhau.

Để dừng ứng dụng, nhấn `Ctrl+C` trong cửa sổ PowerShell đang chạy Streamlit.

## Đăng nhập

- **Giáo viên:** mật khẩu mặc định là `giaovien123`.
- **Học viên:** đăng nhập bằng MSSV đã có trong danh sách.

Có thể đặt mật khẩu giáo viên riêng trong PowerShell trước khi chạy ứng dụng:

```powershell
$env:TEACHER_PASSWORD = "mat-khau-moi"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

Không nên sử dụng mật khẩu mặc định khi triển khai cho người dùng khác.

## Dữ liệu

Dữ liệu được lưu thành CSV trong thư mục `data/`:

- `students.csv`: học viên.
- `assignments.csv`: bài tập và hạn nộp.
- `submissions.csv`: bài nộp và điểm.

Ứng dụng tự tạo các tệp này nếu chưa có. Sao lưu thư mục `data/` định kỳ để giữ lại dữ liệu.

## Cấu trúc mã nguồn

```text
app.py                  Điểm khởi chạy và điều phối ứng dụng
src/
  ui.py                 Giao diện và tiện ích dùng chung
  assignments.py        Logic bài tập, tiến độ, bài nộp và chấm điểm
  students.py           Logic quản lý và nhập học viên
  storage.py            Đọc và ghi dữ liệu CSV
  pages/
    login.py            Trang đăng nhập
    teacher.py          Các trang chức năng giáo viên
    student.py          Trang chức năng học viên
data/                   Các tệp dữ liệu CSV
requirements.txt        Danh sách thư viện Python
```
