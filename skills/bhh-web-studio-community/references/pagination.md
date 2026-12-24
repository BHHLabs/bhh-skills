# Logic phân trang (Pagination)
 
## Chọn theo mục đích
- Danh sách sản phẩm, bài viết, khóa học, kết quả tìm kiếm, bảng quản trị: trang số nếu cần nhảy trực tiếp và biết tổng. UI ví dụ: Trước · 1 · 2 · **3** · 4 · 5 · … · 20 · Sau. Danh sách nhỏ hiển thị một lần; chỉ dùng Load more/cursor khi phù hợp luồng đọc (không gọi là trang 1–20 nếu không biết tổng).
- Bước nhập biểu mẫu là stepper, không phải phân trang. Giữ tiến độ nhập và validation từng bước nếu được yêu cầu.

## Hợp đồng dữ liệu
1. Đọc page là số nguyên dương; giới hạn pageSize (ví dụ 10/20/50, tối đa 100). Ngăn số âm, NaN, số thập phân, quá lớn. Đổi bộ lọc, từ khóa, sort hoặc pageSize thì về trang 1; Back/Forward phục hồi trạng thái URL.
2. Chuẩn hóa đầu vào, kiểm quyền, lọc toàn bộ tập được phép, sort ổn định có ID khóa phụ, tính total sau lọc. totalPages = ceil(total/pageSize). Khi total = 0, hiện "Không có kết quả", ẩn điều hướng; page hợp lệ nội bộ = 1. Khi total > 0, kẹp page vào [1,totalPages]; offset = (page-1)*pageSize. Trả items, page, pageSize, total, totalPages; chỉ hiển thị tổng đã biết.
3. Với mảng nhỏ có sẵn, slice từ offset đến offset+pageSize sau lọc/sort. Với DB/API, chỉ lấy phần trang cần; count và query cùng bộ lọc/quyền, bind tham số và whitelist tên cột sort. Thứ tự cố định (ví dụ created_at DESC, id DESC); index phù hợp; ghi rõ offset có thể trùng/thiếu khi dữ liệu thay đổi giữa các lần đọc. Dữ liệu lớn và biến động dùng cursor khi không cần số trang; lấy next/previous từ API hợp lệ (như Link header), không tự dựng URL nếu API đã trả link.
4. Thay trang dùng URL có page, pageSize, q, filter, sort nếu dữ liệu không nhạy cảm; dùng URLSearchParams, không nhúng bí mật. Với SPA, lưu history, xử lý popstate; tránh tạo lịch sử thừa khi sửa URL không hợp lệ. Khi nhiều yêu cầu chạy song song, hủy hoặc bỏ qua phản hồi cũ; hiển thị loading/error/retry, không đổi trang thành công khi request lỗi. 
5. Sau khi xóa bản ghi cuối trang, nạp lại và chuyển về trang hợp lệ; nếu danh sách thay đổi, báo số kết quả mới. Hành vi thêm/sửa không phá bộ lọc; kiểm quyền server kể cả đổi tham số URL.

## UI
Đặt thanh phân trang ngay sau danh sách. Giữ trang đầu/cuối, trang hiện tại và lân cận; dấu … không bấm được trừ khi có chức năng rõ. Khi ở đầu/cuối, ẩn hoặc vô hiệu Trước/Sau đúng ngữ nghĩa; không link đến trang giả. Dùng nav có aria-label, aria-current="page" cho trang hiện tại, focus rõ, link thật cho điều hướng, button cho cập nhật cục bộ; thông báo số kết quả bằng vùng status khi cập nhật động. Mobile rút gọn còn Trước · Trang X/Y · Sau nếu thiếu chỗ; không tràn ngang.

## Nghiệm thu
Danh sách 47 mục, 10/trang -> 5 trang, trang 5 có 7 mục. Kiểm 0, 1, đúng 10, 11 mục; page 0/âm/NaN/rất lớn; lọc không kết quả; đổi size; Back/Forward; xóa mục cuối trang; lỗi mạng, phản hồi cũ đến sau; không lộ mục trái quyền. Kiểm ID không trùng giữa trang với dữ liệu cố định; không hứa chống trùng tuyệt đối ở dữ liệu biến động nếu không có snapshot/cursor thiết kế phù hợp. Dùng desktop/mobile và bàn phím.

## Nguồn đã đối chiếu
- [USWDS](https://designsystem.digital.gov/components/pagination/)
- [GOV.UK](https://design-system.service.gov.uk/components/pagination/)
- [GitHub REST](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api)
- [Laravel 13.x docs](https://github.com/laravel/docs/blob/13.x/pagination.md), đối chiếu đúng phiên bản khi triển khai.
- [MDN URLSearchParams](https://developer.mozilla.org/en-US/docs/Web/API/URLSearchParams)
