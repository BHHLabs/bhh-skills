# Trợ lý nổi và mascot động

| Kiểu | Khi dùng | Yêu cầu |
| --- | --- | --- |
| FAQ cục bộ | Web tĩnh, không có ngân sách API | Trả lời từ danh sách đã duyệt; nói rõ không phải AI live. |
| Chat người thật | Website có đội hỗ trợ | Dùng endpoint được phép, trạng thái kết nối đúng, lịch phục vụ. |
| AI chat | Có dịch vụ AI và backend được phép | Không nhúng khoá API, giới hạn dữ liệu/quyền, xác thực khi cần, rate limit, timeout, stop/retry, thông báo khi mất kết nối. |
| Mascot CSS/SVG/PNG | Hiệu ứng nhân vật anime nhẹ, offline | Dùng hình của người dùng hoặc có quyền; idle/hover/typing biểu cảm, giảm motion và tắt, không giả AI. |
| Rive/Live2D | Chuyển động rig hoặc biểu cảm phức tạp | Model và asset hợp lệ, tải có kiểm soát, fallback hình tĩnh. Xác nhận license/cost trước khi tải hoặc phát hành. |

Nguồn: [Rive Web Runtime](https://rive.app/docs/runtimes/web/web-js), [Live2D Cubism Web](https://docs.live2d.com/en/cubism-sdk-manual/cubism-sdk-for-web/), [Live2D SDK release license](https://www.live2d.com/en/sdk/license/), [Flowbite chat bubble](https://flowbite.com/docs/components/chat-bubble/).

## Trải nghiệm
- Một nút nổi gọn, vị trí an toàn và không che nội dung nhập/chính; mobile có sheet hoặc dialog với X/Esc, focus trở về launcher. Trạng thái idle, đang tải, sẵn sàng hoặc lỗi có text thích hợp.
- Mascot gắn với sự kiện thực, không giả trạng thái AI/online. CSS giảm chuyển động theo prefers-reduced-motion. Không tự phát âm thanh hay xin quyền camera/mic; chỉ kích hoạt theo yêu cầu và hành động rõ.
- Dữ liệu chat tối thiểu; thông báo cách lưu nếu có, quyền xoá/cancel; ẩn token, không render nội dung người dùng bằng innerHTML.
- Với API chưa sẵn sàng, giữ FAQ cục bộ hoặc bản demo ghi rõ trạng thái.

## Khi bật nhiều kiểu hỗ trợ

- Một widget, có menu/tab rõ: FAQ, AI, Người thật theo các kênh đã chọn; người dùng đổi kênh chủ động. FAQ dùng tri thức đã duyệt. Nếu chưa giải quyết, AI có thể trả lời khi người dùng chọn; khi AI thiếu căn cứ/hỏng hoặc người dùng yêu cầu, đề nghị hỗ trợ người thật. Chỉ chuyển thông tin tối thiểu sau đồng ý; không gửi dữ liệu hoặc tạo ticket ngầm.
- Nếu FAQ + người thật mà không chọn AI, không gọi AI. Nếu chỉ AI + người thật, không tự tạo FAQ giả. Khi thiếu backend/kênh, hiển thị trạng thái chưa kết nối và hướng dẫn tương ứng. Mascot chỉ là giao diện; một renderer chính và fallback tĩnh hoặc CSS nhẹ.
