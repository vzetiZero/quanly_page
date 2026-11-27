# Hướng dẫn phát triển nội bộ

Tài liệu này mô tả cách chạy, kiểm tra và thay đổi ứng dụng desktop hiện tại. MVP trước mắt dành cho sử dụng nội bộ; chưa đặt mục tiêu multi-user, cloud sync hay phát hành công khai.

## Môi trường

- Windows 10/11
- Python 3.10 trở lên (khuyến nghị Python 3.12)
- Git

Không dùng dữ liệu/token thật trong test. Các test phải dùng dữ liệu giả và SQLite trong thư mục tạm.

## Cài đặt và chạy

```bat
install.bat
START.bat
```

Entry point của ứng dụng desktop là `gui.py`. `main.py` là CLI riêng, không phải cách khởi chạy GUI.

## Kiểm tra trước khi commit

```bat
python -m pip install -r requirements-dev.txt
check.bat
```

`check.bat` chạy kiểm tra cú pháp và `unittest` discovery, không gọi Facebook Graph API. Khi thêm chức năng, bổ sung test trong `tests/` cùng thay đổi đó. Có thể chạy riêng:

```bat
python -m unittest tests.test_schedule_queue -v
```

## Bản đồ kiến trúc hiện tại

```text
gui.py
  └─ di/container.py        khởi tạo dependency
      ├─ views/             PyQt widgets, không đặt nghiệp vụ/API ở đây
      ├─ presenters/        nối event giao diện và điều phối use case
      ├─ services/          nghiệp vụ, Graph API và scheduler
      └─ models/             SQLite/config và các adapter dữ liệu hiện có
```

Khi thêm tính năng:

1. Xác định use case và trạng thái/dữ liệu cần thay đổi.
2. Đặt logic nghiệp vụ trong service; truy cập API/DB qua dependency được truyền vào.
3. Presenter gọi service và chuyển kết quả sang view; không gọi SQL/HTTP trực tiếp từ widget.
4. Tác vụ dài không chạy trên GUI thread; cập nhật widget qua Qt signal/slot.
5. Bổ sung test cho logic thành công, lỗi và dữ liệu biên.
6. Chạy `check.bat`; không commit token, cấu hình runtime, database hoặc log.

## Dữ liệu và thông tin nhạy cảm

Ứng dụng hiện lưu dữ liệu runtime trong `facebook_config.json` và `facebook_cache.sqlite3` cạnh thư mục ứng dụng; database/config có thể chứa access token. Không gửi các file này qua chat, email hoặc commit Git. Hãy sao lưu database trước khi thử thay đổi schema. Không ghi token đầy đủ vào log hay thông báo lỗi.

Với app nội bộ, bước bảo vệ tiếp theo là chuyển dữ liệu runtime sang thư mục người dùng Windows và đánh giá mã hóa token tại máy. Chưa thay đổi vị trí dữ liệu trong giai đoạn này để tránh làm mất hoặc bỏ sót dữ liệu hiện có.

## Quy tắc thay đổi schema

Hiện schema SQLite được khởi tạo trong `models/database.py`; chưa có migration framework chuẩn. Trước khi đổi schema:

- Thêm test khởi tạo DB mới và mở DB cũ.
- Giữ nguyên dữ liệu cũ; không xóa DB để “sửa” migration.
- Sao lưu file DB trước khi chạy bản thử nghiệm trên dữ liệu thật.
- Thảo luận migration có phiên bản trước khi phát hành nội bộ rộng hơn.

## Phạm vi giai đoạn đầu

Ưu tiên theo thứ tự: làm cho kiểm thử lặp lại được → bảo vệ luồng đăng/lịch → quản lý dữ liệu/token → tách dần repository/use case khỏi các module lớn → cải thiện onboarding. Không viết lại toàn bộ ứng dụng trong một lần và không thêm framework UI/backend nếu chưa có nhu cầu nội bộ cụ thể.
