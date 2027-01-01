# Quy trình anime nguyên bản

## 1. Tạo bản thiết kế sản xuất
- Hook 2–3 giây, hoàn cảnh, hành động nhân vật, kết quả. Dùng shot list có chủ thể, hành động, camera, ánh sáng, thời lượng, lời thoại.
- Character bible: thiết kế trước sau bên, tóc, mắt, quần áo, bảng màu, tỷ lệ, đạo cụ, biểu cảm, mouth shapes và identity reference.
- Background bible: chốt địa điểm, thời kỳ, phối cảnh, điểm nhìn, bảng màu, nguồn ánh sáng và đạo cụ. Với lịch sử Việt Nam, kiểm nguồn chính thống; không đưa trang phục/vũ khí sai thời kỳ hoặc biến hư cấu thành sự kiện thật.

## 2. Làm motion
- Anime 2D vẽ theo key pose, breakdown/in-between, timing và exposure. 12 drawing FPS có thể xuất 24fps bằng giữ mỗi drawing 2 khung, hoặc 60fps bằng giữ 5 khung. Đây vẫn là 12 drawing/giây.
- Mỗi shot có ít nhất thay đổi thật ở nhân vật hoặc môi trường; dùng animation mắt, tóc, tay/chân, phản ứng cơ thể, chuyển động lực/sự kiện. Camera hỗ trợ hành động thay vì thay thế hoạt họa. Hạn chế nhân vật biến dạng, đổi quần áo, đảo hướng, xuyên đồ.
- Khi công cụ chỉ tạo ảnh tĩnh, dùng nhiều pose được tạo thực tế hoặc chỉ giao storyboard. Không tự giả tạo khung trung gian bằng cách tuyên bố frame interpolation nếu không có công cụ và kiểm tra.
- 2.5D tách lớp là lựa chọn tiết kiệm; phim 3D cần model/rig/material/lighting, animate và render frame bằng công cụ 3D thật. Script của skill chỉ nhận frame hoàn chỉnh, không thực hiện rig hay 3D.

## 3. Âm thanh
Ưu tiên VieNeu-TTS v3 Turbo/nano hoặc KorvaTTS từ preset hợp lệ, không clone. Tách lời từng câu, nghe kiểm và căn theo WAV thật. Dựng/ghép cuối cùng dựa trên độ dài thoại; phụ đề 1–150 ký tự và mốc không chồng nhau.

## 4. Nghiệm thu
Bằng chứng: số drawing độc lập, số changes, thời lượng, FPS, độ phân giải, audio stream. Xem đủ các shot và kiểm chuyển động, so sánh với character bible, nghe âm thanh, đọc phụ đề. Báo rõ nguồn hình, model giọng, frame giữ lại, hạn chế. Chỉ dùng tài sản gốc/hợp pháp, không tự tải nhạc hoặc sao chép nhân vật/franchise.

Khi có bộ phận tách lớp, áp dụng [rig chuyển động cơ thể và miệng](rig-motion.md): keyframe cha/con, pose mouth 3 trạng thái, xác định lượt nói. Không thay chuyển động hình thể bằng pan.
