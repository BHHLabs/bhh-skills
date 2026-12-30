# Chọn kỹ thuật kiểm trình duyệt

- Dùng browser connector hiện có nếu cần trạng thái web đã được phép; không tự đăng nhập, thao tác dữ liệu thật hay lấy secret. Dùng headless Playwright cho bản local đã kiểm mã nguồn. Browser smoke chỉ quan sát trang nạp, không chứng nhận bảo mật, accessibility hay hành vi người dùng.
- Với tương tác có thể kiểm trong fixture riêng, dùng role/label/test ID đã quan sát; chờ element có thể thao tác, rồi assert kết quả có ý nghĩa (nội dung, URL, dữ liệu trả về, không phải chỉ nút đã click). Kiểm trạng thái lỗi bằng mock hoặc server thử; không gửi request phá dữ liệu production.
- Với layout ghi viewport CSS px và kích thước scroll; tràn do carousel có chủ ý cần đánh dấu. Screenshot cần xem bằng mắt. Responsive emulation không thay thiết bị thật.
- Khi dùng Playwright ngoài helper: cô lập browser context, không dùng profile cá nhân. Không tắt browser sandbox tùy tiện; không trace/screenshot token, mật khẩu hay dữ liệu nhạy cảm. Dùng mã thử đã xem xét; đóng tiến trình do mình mở.
- Trình duyệt và phiên bản là dữ kiện: ghi Chromium/Firefox/WebKit nếu chạy thực tế; không suy đoán Safari/iOS từ WebKit desktop.

## Nguồn tham khảo
Đối chiếu ngày 31/12/2026: [Anthropic webapp-testing (Apache-2.0)](https://github.com/anthropics/skills/tree/main/skills/webapp-testing), [Playwright locators](https://playwright.dev/python/docs/locators), [assertions](https://playwright.dev/python/docs/test-assertions). Skill, helper và fixture do BHH viết riêng, không sao chép mã nguồn upstream.
