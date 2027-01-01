# Tiêu chuẩn phim hoạt hình Việt và tương tác người xem

## Phim, không phải trình chiếu
- Dùng cấu trúc cảnh → hành động → phản ứng → chuyển cảnh; khóa ngoại hình, vị trí và hướng nhìn nhân vật. Tạo pose, keyframe cho cử động thật; đạo cụ có thể chuyển tay bằng attachment_track. Camera và pan/zoom chỉ hỗ trợ kể chuyện.
- Bật require_motion=true để kiểm bằng chứng chuyển động pose (ảnh pixel khác nhau), body vector hoặc đạo cụ di chuyển. Không tính zoom/pan/caption/dissolve là hoạt họa. Cảnh giữ hình ngắn có thể khai báo intentional_hold=true tối đa 1,5 giây; toàn phim vẫn cần chuyển động thân thể/đạo cụ.
- Khi cần thoại bật require_audio=true; không có WAV hoặc audio lệch/rỗng thì từ chối xuất hoàn chỉnh. Mouth track dùng biên độ WAV, không phải lip-sync âm vị. Để đi, nói và chuyển động từng bộ phận độc lập, có thể dùng [Anime Studio](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-anime-studio/SKILL.md).
- Chuyển cảnh liên tục: cùng không gian thì ưu tiên cut đúng hành động hoặc camera nhẹ; đổi địa điểm/thời gian thì dissolve ngắn 0,1–0,5 giây. Tan mờ trộn hình cảnh trước, không trộn phụ đề/tiêu đề cũ, không đổi tổng thời lượng/timeline. Không lạm dụng chồng hình nhân vật khi cùng một cảnh.
- Xuất 24/25/30/60/120fps nếu môi trường cho phép. 120fps là tốc độ khung xuất; pose gốc vẫn tối đa 24fps, không hứa 120 drawing độc lập. 60/120fps tốn thời gian render và dung lượng; đo trước khi dựng dài.
- 16:9 dùng nền ngang riêng và sprite của mọi nhân vật, bố cục ngang; không kéo giãn scene vector 9:16. 9:16 là mặc định. 

## Lịch sử, văn hóa, đồ vật Việt và khoa học
- Chủ đề có câu hỏi, bằng chứng, hành trình, ví dụ: trống đồng, nón lá, nghề gốm, áo dài, lễ hội hoặc hiện tượng khoa học. Ưu tiên nguồn bảo tàng/cơ quan văn hóa/tài liệu khoa học. Xác minh mốc thời kỳ, hiện vật, địa danh, vật liệu và quy trình; phân biệt bằng chứng, giả thuyết, truyền thuyết và tái hiện hư cấu. Không bịa lời lịch sử, không dùng ảnh tái hiện như tư liệu thật.
- Nếu người dùng muốn tương tác: mở đầu hỏi trực tiếp khán giả, cho 2–3 giây suy nghĩ (không dùng thanh tiến trình), tiếp theo bật mí bằng hành động, kết thúc câu hỏi để họ bình luận. MP4 là tuyến tính; không giả nhận người xem đã trả lời. Có thể bỏ tương tác nếu làm phim kể chuyện.
- Dùng phụ đề sạch, lời đọc tự nhiên; không có số cảnh, huy hiệu hoặc watermark.

[Prompt phim](../assets/PROMPT-VIDEO.txt) · [Prompt hỏi khán giả](../assets/PROMPT-TUONG-TAC.txt).
