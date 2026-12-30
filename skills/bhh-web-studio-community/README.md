# BHH Web Studio Community · v1.3.3

Thiết kế website từ nghiên cứu tham chiếu đến bàn giao: UI/UX, hệ màu, icon, trợ lý nổi, HTML/CSS/JS, PHP/MySQL và kiểm thử. Trình chọn prompt hỗ trợ nhiều lựa chọn và ý tưởng nhập tự do, kết hợp FAQ, AI, người thật, mascot và chức năng bổ sung. Một khung prompt dùng chung tạo đặc tả tích hợp theo nhu cầu; có logic phân trang, dữ liệu, lỗi và nghiệm thu.

**[Chọn loại website và sao chép prompt](https://bhhlabs.github.io/bhh-skills/web-studio.html)**

## Cách dùng
1. Dán toàn bộ [SKILL.md](SKILL.md) vào ChatGPT, Gemini hoặc Claude; kèm [nguồn giao diện](references/design-sources.md), [PHP/MySQL](references/php-mysql.md) và [trợ lý](references/assistant-widget.md), [phân trang](references/pagination.md) theo nhu cầu.
2. Nếu nền tảng hỗ trợ thư mục skill, cài cả thư mục này, chọn đúng môi trường. CLI tùy chọn: `npx skills add BHHLabs/bhh-skills --skill bhh-web-studio-community` sau khi xem xét mã nguồn CLI.
3. Chọn prompt hoặc dán yêu cầu, cung cấp stack và đường dẫn web tham khảo. Yêu cầu thiết kế và kiểm thử thực tế.

Công cụ màu chạy không cần thư viện ngoài: `python scripts/contrast.py assets/palette.example.json`. Xem tài liệu [quy trình](SKILL.md); công cụ chỉ kiểm cặp màu sRGB đặc, không chứng nhận toàn trang.

Các nguồn là ví dụ nghiên cứu xem công khai. Ưu tiên tài nguyên miễn phí được cấp phép (WooCommerce Storefront để tham khảo bố cục, Flowbite core để tìm component phù hợp); không cần mua theme hoặc plugin. Kiểm giấy phép trước khi dùng mã hoặc ảnh. Việc chạy phụ thuộc quyền môi trường AI.

**v1.3.2:** SKILL.md dùng độc lập khi thiếu tệp phụ, chống chỉ dẫn nhiễu trong nguồn tham chiếu, sáu mục bàn giao bắt buộc. Kiểm tương phản bằng quy tắc trong skill nếu không có script; không báo đã chạy script hoặc mở trang khi chưa làm.

**v1.3.2:** ZIP có thư mục gốc `bhh-web-studio-community/` khớp tên skill. Giải nén rồi chọn đúng thư mục này để cài; nội dung logic/prompt v1.3.1 không thay đổi.

**v1.3.3:** Tách quy trình kiểm thử web hiện có và triển khai Cloudflare theo skill chuyên biệt nếu có; giữ bản dùng độc lập, không phụ thuộc các skill khác.
