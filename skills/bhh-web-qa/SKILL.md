---
name: bhh-web-qa
description: "Kiểm thử website hoặc PWA đã có bằng trình duyệt thật: tái hiện lỗi mobile, nút bấm, điều hướng, biểu mẫu, responsive, console, request, ảnh chụp và kiểm hồi quy. Dùng khi người dùng yêu cầu rà lỗi, nghiệm thu, hoặc kiểm tra trước/sau cập nhật; không thay thiết kế web mới."
metadata:
  version: "1.0.0"
  scope: "browser-testing-and-regression"
---

# BHH Web QA

1. Xác định URL/môi trường đã được phép, phiên bản, lỗi quan sát, hành vi mong đợi và thiết bị. Ưu tiên bản local/test có dữ liệu giả. Không dùng tài khoản, đơn hàng, thanh toán hoặc gửi thông báo thật khi chưa có yêu cầu.
2. Ghi ca tái hiện tối thiểu, trạng thái trước, hành động và kết quả mong đợi. Với lỗi sau sửa, giữ ca cũ làm hồi quy. Chỉ kiểm trong phạm vi được yêu cầu.
3. Dùng công cụ trình duyệt thật sẵn có hoặc Playwright. Đọc [quy trình](references/browser.md). Đợi trạng thái giao diện (locator, response mong đợi), không dựa vào thời gian ngủ cố định. Ưu tiên selector theo role, label hoặc test ID ổn định; không ép click vào phần bị che.
4. Với web local đã chạy, có thể dùng `python scripts/smoke.py assets/smoke.example.json --out qa-result` (Python 3.10+, Playwright, Chromium đã cài và được phép). Cấu hình URL loopback, viewport và selector thực tế; helper kiểm HTTP, element hiển thị, tràn ngang, lỗi console/page, HTTP 4xx/5xx và tài nguyên lỗi, lưu screenshot từng viewport vào thư mục mới. Không click/gửi form, không mở trang bên ngoài loopback; chặn cross-origin và service worker để smoke test cô lập. Đây không phải sandbox bảo mật hoặc công cụ kiểm thử PWA offline đầy đủ.
5. Kiểm các luồng quan trọng thực tế theo yêu cầu: thành công, lỗi, dữ liệu rỗng, Back/Forward, refresh, thao tác lặp; mobile 320/360/390, desktop 1280, bàn phím, focus, chữ Việt dài. PWA/nhạc: cài đặt, cache, chuyển trang, pause/resume và offline trên môi trường thích hợp. Smoke helper không chứng minh các ca tương tác này.
6. Phân biệt lỗi thực tế, cảnh báo và phần chưa kiểm. Nếu được yêu cầu sửa, chỉnh nhỏ rồi chạy lại ca lỗi và hồi quy liên quan. Không tuyên bố pass trên Android/iOS thật từ viewport giả lập; không công bố ảnh/log chứa dữ liệu riêng.
7. Bàn giao bảng ca thử (môi trường/phiên bản, bước, mong đợi, thực tế, PASS/FAIL/BLOCKED), ảnh đã kiểm, console/request đã loại nội dung riêng tư, thay đổi nếu có và giới hạn.

Khi thiết kế hoặc xây website mới, dùng Web Studio nếu có; kiểm thử chung của phần mềm khác dùng Developer Workflow. Không tự triển khai lên production.
