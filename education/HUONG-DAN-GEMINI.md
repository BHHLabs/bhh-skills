# Cài skill BHH vào Gemini

## Tạo và lưu ngay từ chat (Gemini có mục Skills)

1. Mở Gemini và bắt đầu cuộc trò chuyện mới. Gửi: **Tạo một kỹ năng mới từ nội dung mình sắp gửi.**
2. Mở đúng tệp `skills/<tên-skill>/SKILL.md` trong bộ đã giải nén. Sao chép nguyên tệp, từ dòng `---` mở đầu đến dòng cuối. Dán vào Gemini, kèm lời nhắn: **Tạo và lưu kỹ năng này vào mục Skills. Giữ nguyên quy tắc trong tệp.** Bấm **Gửi**.
3. Khi Gemini báo đã tạo, mở **Menu → Tùy chỉnh (Customize) → Skills** và kiểm tra đúng tên, ví dụ `bhh-cham-va-phan-hoi`. Nếu chưa thấy, đừng coi là đã lưu. Có thể gộp hai tin thành một: “Tạo và lưu kỹ năng theo nội dung sau:” rồi dán nguyên tệp.
4. Mở chat khác để thử và yêu cầu Gemini dùng đúng skill đã lưu. Cài skill không tự gửi bài thật; dùng bài mẫu không có thông tin cá nhân để thử.

[Google xác nhận cách tạo từ chat và lưu vào Skills](https://support.google.com/gemini/answer/17094296). Nếu tài khoản hoặc trường chưa bật Skills, chỉ dán tệp `.txt` trong thư mục `CHAT` và giao việc trong chat đó; cách này không cài kỹ năng để dùng lại. Trên Gemini web có mục Skills, cũng có thể nhập trực tiếp tệp `SKILL.md` qua nút Upload nếu nút đó hiện.

**Ví dụ chấm thử:** “Dùng kỹ năng bhh-cham-va-phan-hoi. Bài mẫu: ‘5% của 200 là 5’. Tiêu chí: 1 điểm cách tính, 1 điểm kết quả. Chỉ đề xuất điểm và góp ý.”
