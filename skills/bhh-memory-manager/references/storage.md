# Hợp đồng bộ nhớ SQLite

## Chạy

Python 3.10+ với thư viện chuẩn. Truyền `--db` và `--namespace` trước lệnh con. Thư mục cha của file DB phải có sẵn. Không đưa DB, file WAL/SHM hoặc dữ liệu thật vào Git công khai.

| Lệnh | Tác dụng |
| --- | --- |
| `put --key KEY --kind decision --content TEXT --source SOURCE` | Tạo bản ghi mới với phiên bản được trả về |
| `put ... --expected-version 1` | Sửa bản có phiên bản 1 và nhận phiên bản mới |
| `get --key KEY` | Đọc bản ghi chưa hết hạn |
| `get --key KEY --include-expired` | Đọc bản cũ để đối chiếu, có cờ expired |
| `list` | Liệt kê bản ghi chưa hết hạn trong namespace |
| `list --include-expired` | Liệt kê cả bản ghi hết hạn để rà soát |
| `forget --key KEY --expected-version N` | Xóa logic đúng phiên bản đã đọc |

`put` nhận `--content-file file.txt` thay cho `--content`. File được đọc UTF-8; dùng khi văn bản nhiều dòng để tránh lỗi quoting shell. `--kind` gồm fact, decision, preference, task. `--confidence` mặc định unverified, có thể chọn confirmed sau khi đối chiếu. Nguồn bắt buộc là đường dẫn, URL hoặc tham chiếu yêu cầu cụ thể; script không xác minh sự thật của nguồn.

`--source-revision` lưu commit, phiên bản tài liệu hoặc mốc quan sát. `--expires-at` nhận ISO 8601 có múi giờ, ví dụ `2030-01-01T00:00:00Z`. Không truyền đồng nghĩa không tự hết hạn; agent cần chọn thời hạn theo tính ổn định của dữ kiện.

## Bảo toàn dữ liệu

Mỗi khóa nằm trong một namespace. Tạo khóa đã tồn tại mà thiếu expected-version bị từ chối. Sửa bằng phiên bản cũ và xóa bằng phiên bản cũ đều bị từ chối. Phiên bản được cấp từ bộ đếm tăng trên toàn DB, không nhất thiết liên tiếp cho từng khóa và không tái dùng khi xóa rồi tạo lại. Bộ đếm không giữ nội dung hoặc định danh của bản đã xóa. Cập nhật thực hiện trong giao dịch SQLite IMMEDIATE; không tự giải quyết xung đột nội dung.

Đọc file chưa tồn tại trả lỗi và không tạo file. File SQLite thuộc ứng dụng khác bị từ chối theo application_id và schema version. Lệnh ghi tạo DB mới nếu chưa có; không xóa file ngoài DB được chỉ định. Bản ghi không còn tồn tại khi forget được gọi trả lỗi, giúp phát hiện thao tác lặp sau lỗi chưa rõ trạng thái.

Đọc DB dùng kết nối SQLite mode=ro, không cập nhật bản ghi. SQLite có thể tạo/đọc file `-wal` và `-shm` bên cạnh DB WAL, nên đây không phải cam kết không chạm filesystem; cần quyền thư mục phù hợp. Không dùng immutable mode cho DB còn được tiến trình khác ghi.

Mã thoát 0 là thao tác thành công, 2 là lỗi đầu vào, không tìm thấy, xung đột hoặc lỗi I/O. Đầu ra thành công là JSON stdout; lỗi thao tác là JSON stderr, lỗi cú pháp CLI hiển thị hướng dẫn argparse. Không có kết nối mạng. Namespace là bộ lọc dữ liệu, không phải xác thực hay mã hóa.

## Sao lưu và xóa

Đóng kết nối ghi và dùng SQLite backup API hoặc cơ chế sao lưu đã kiểm chứng của ứng dụng. Không chỉ chép file `.sqlite3` trong lúc còn giao dịch WAL rồi giả định có bản sao đầy đủ. Xóa bản ghi không hứa tẩy sạch vật lý hoặc xóa mọi bản sao.

Chạy kiểm tra: `python -m unittest discover -s scripts -p 'test_memory_store.py' -v`.
