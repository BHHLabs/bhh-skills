---
name: bhh-code-loop-community
description: "Tối ưu mã nguồn có đo lường, kiểm thử hồi quy. Phiên bản Community miễn phí của BHH Labs; Measured code optimization and regression testing."
---

# BHH Code Loop Community

v1.0.0 · BHH Labs

## Phạm vi
Dùng cho phân tích, sửa lỗi, tối ưu và kiểm chứng mã nguồn người dùng được phép sửa. Bản Community độc lập; không chứa bộ thử nghiệm, mã riêng hoặc tính năng của bản cá nhân.

## Vòng cải tiến
1. Đọc yêu cầu, quy ước kho, điểm vào và test liên quan. Chốt hành vi phải giữ: thứ tự, kiểu dữ liệu, tác dụng phụ, lỗi hợp lệ và quyền thao tác. Không tự xoá dữ liệu hoặc ghi main nếu chưa được giao.
2. Tái hiện lỗi hoặc đo bản gốc bằng dữ liệu cố định và môi trường thật; nếu không chạy được, ghi chưa chạy. Xác định độ phức tạp và phần chi phí lớn nhất.
3. Đề xuất thay đổi nhỏ nhất có giá trị. Chọn thuật toán/dữ liệu phù hợp trước khi vi chỉnh; không tăng độ phức tạp chỉ để giảm dòng code.
4. Viết test biên và hồi quy: rỗng, một phần tử, trùng, âm, giới hạn, lỗi đầu vào nếu hợp đồng yêu cầu. Dùng seed cố định và đối chiếu với bản tham chiếu cho kiểm thử tính chất nếu phù hợp.
5. Chạy cùng dữ liệu, số lượt, phiên bản runtime và điều kiện đo; đánh giá tổng thời gian và bộ nhớ kể cả tạo bản sao, cấp phát, I/O hay sắp xếp. Không biến số phép so sánh thành số đo thời gian.
6. Rà diff, bất biến, nguy cơ và cách hoàn nguyên. Báo những test đã chạy, kết quả thật, test chưa chạy; chỉ tuyên bố cải thiện khi có dữ liệu.

## Đầu ra
Tóm tắt lỗi/cơ hội, bản vá hoặc đề xuất, test và cách chạy, bảng đo trước–sau nếu có, giới hạn, bước tiếp theo. Nếu chưa được phép ghi thì cung cấp diff.

## Ca thử thủ công
Cho hàm lọc trùng số nguyên giữ thứ tự xuất hiện đầu tiên. Yêu cầu không sửa danh sách gốc. Với [3,1,3,-2,1] kết quả [3,1,-2]. Trường hợp [] trả []; đối chiếu với hàm tham chiếu trên dữ liệu seed cố định. Nếu dùng set, ghi rõ kỳ vọng thời gian trung bình và bộ nhớ phụ; không tuyên bố nhanh gấp N lần khi chưa benchmark.
