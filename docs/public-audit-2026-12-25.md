# Rà soát toàn bộ BHH Skills · 25/12/2026

## Phạm vi
22 skill Community, 45 phiên bản skill Giáo dục ở bốn cấp, 1 skill Giá trị sống và Tiếng Việt. Kiểm nội dung công khai và gói tải hiện hành của kho này, không gồm kho khác hoặc ứng dụng AI của người dùng.

## Phát hiện và xử lý

| Phát hiện từ bản trước | Điều chỉnh | Bằng chứng |
|---|---|---|
| Validator của kho còn yêu cầu frontmatter chỉ có name/description, nên từ chối metadata hợp lệ của Web Studio v1.3.1 | Chấp nhận thêm metadata dạng chuỗi → chuỗi, vẫn từ chối khóa gốc không hỗ trợ, khóa trùng và giá trị không đúng kiểu | Cấu trúc trước 21/22, sau 22/22 |
| Skill Doctor đọc YAML trùng khóa mà không cảnh báo; giá trị metadata dạng số không được phát hiện | Dùng loader an toàn yêu cầu key duy nhất, kiểm metadata theo dạng chuỗi; cập nhật v0.2.1 | Ca hồi quy trùng khóa gốc/lồng và metadata sai kiểu; ca hợp lệ vẫn đạt |
| ZIP Web Studio v1.3.1 chứa file trực tiếp, không có thư mục tên skill, khác định dạng gói tải khác | Web Studio v1.3.2 đặt `bhh-web-studio-community/SKILL.md` ở thư mục đúng tên. Giữ quy tắc và prompt đã ổn | Đối chiếu từng byte của tất cả 12 tệp |
| README Skill Doctor/Context Guard ghi phiên bản cũ | Đồng bộ từ danh mục hiện hành; không sửa quy tắc Context Guard | So khớp nhãn phiên bản |
| Kiểm tra hiện tại chủ yếu ở Community; Giáo dục đóng nhiều bản TXT/ZIP nhưng chưa có cổng kiểm chung tự động | Thêm kiểm tra manifest, SHA-256, CRC, mã skill, nội dung SKILL/TXT/ZIP Claude và link; kiểm ZIP không giải nén, chặn tên đường dẫn/khóa trùng/giới hạn kích thước | Cả 8 gói Giáo dục, 5 gói Community hiện hành và 1 gói Giá trị sống khớp |
| Các nhóm chức năng gần nhau dễ gọi nhầm (kế hoạch vs thực thi, thiết kế vs chấm hành vi, tối ưu ngữ cảnh vs giữ ràng buộc) | Thêm [bảng chọn skill và tình huống ranh giới](skill-routing.md), giữ các skill hiện có khi chưa có lỗi chức năng có bằng chứng | Bảng hướng dẫn 22 skill, không giả đã chạy ca LLM |

Nguồn quy ước metadata: [Agent Skills specification](https://agentskills.io/specification). Kiểm thử cấu trúc của dự án chỉ hỗ trợ name, description và optional metadata; không tự cho phép khai báo công cụ/quyền.

## Kết quả thực tế trên Linux

- Community: 128 ca Python chạy, 0 bỏ qua, 22/22 cấu trúc skill hợp lệ; kiểm manifest và agent pack đạt. Phiên bản Python 3.12.16, PyYAML 6.0.3, Pillow 13.0.0, FFmpeg 7.1.6.
- Kiểm gói và liên kết: 68 SKILL.md, 14 ZIP hiện hành, đường dẫn nội bộ và link GitHub main trên các trang chính đạt. 45 phiên bản Giáo dục khớp SKILL.md, TXT và ZIP đơn lẻ trong gói. Không kiểm quyền sử dụng nội dung từ việc kiểm ZIP.
- 5.453 ca JavaScript kiểm tra tổ hợp chọn prompt, phân trang, logic bàn giao, danh mục theo cấp/vai trò và checklist tệp chấm. Đây là kiểm định tất định đầu ra của hàm tạo prompt, không phải đánh giá mô hình AI hay thao tác trình duyệt.
- Skill Doctor rà 68 thư mục ghi nhận hai cảnh báo heuristic: LICENSE chưa được quét và chính biểu thức phát hiện lệnh từ xa trong mã scanner. Giữ cảnh báo, không tắt để làm đẹp báo cáo.
- Chromium cục bộ chưa chạy được do thiếu executable; chưa tuyên bố UI live, cài đặt trên sáu nền tảng hay kết quả chấm bài thật đã được kiểm chứng. Không dùng API trả phí hay dữ liệu học sinh thật.

## Chạy lại từ bản sao kho

```bash
python -m pip install -r requirements-community-dev.txt
python -B scripts/verify_public_library.py
python -B scripts/verify_community.py
node scripts/test_page_prompts.js
```

CI metadata chạy kiểm tra thư viện, bộ test Community và prompt trên runner Linux tiêu chuẩn khi mã hoặc gói giáo dục thay đổi. Kết quả CI mới cần xem GitHub Actions, không suy từ kiểm thử địa phương. Mạng, môi trường thực thi AI, quyền và tài liệu nguồn vẫn cần kiểm cho từng dự án. Không cần API trả phí để chạy các kiểm tra này.
