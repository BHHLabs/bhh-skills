---
name: bhh-anime-studio
description: Lập phim hoạt hình kiểu anime nguyên bản, tạo storyboard, nhân vật nhất quán, bộ key pose và in-between, ghép chuỗi khung hình thực tế thành MP4 24/25/30/60fps có thoại và phụ đề. Dùng cho phim ngắn nhiều cảnh; không giả lập chuyển động hoặc mô hình 3D.
metadata:
  version: 0.2.0
  author: BHH Labs
---
# BHH Anime Studio

Một quy trình làm phim dựa trên khung hình đã vẽ, không phải bộ sinh ảnh/video tự động. Dùng cho anime 2D hoặc frame đã render từ công cụ 3D thực tế; không gọi parallax, zoom, hoặc ảnh giữ lâu là hoạt ảnh 3D.

1. Chốt chủ đề, tỷ lệ, thời lượng, phong cách gốc, nhân vật, bối cảnh. Lập continuity sheet, shot list và đường hành động; đọc [quy trình sản xuất](references/production.md).
2. Tạo hoặc dùng asset hợp lệ. Render từng frame/pose bằng công cụ ảnh, animation hoặc 3D thực tế nếu có. Giữ tỷ lệ, màu, trang phục, ánh sáng, hướng nhìn, trục chuyển động và pivot. Chỉ tạo frame mới từ key pose khi có công cụ thực; không tự gọi tween ảnh tĩnh là anime hoàn chỉnh.
3. Khi cần chuyển động cơ thể và miệng theo thoại, đọc [rig chuyển động](references/rig-motion.md), dùng ảnh bộ phận thật, keyframe/pivot cha-con, 3 trạng thái miệng theo WAV hoặc mốc khẩu hình đã có. Chạy `python scripts/anime_motion.py rig.json --out rig-build` để tạo frame và manifest. Không gọi amplitude mouth là lip-sync âm vị.
4. Chuẩn bị lời thoại và giọng thật bằng [BHH Voice Studio](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-voice-studio/SKILL.md) hoặc engine offline phù hợp. Ưu tiên VieNeu-TTS; kiểm âm thanh, thoại đúng tiếng, căn từng cue từ WAV. Không clone giọng, không dùng API trả phí hoặc nhạc không có quyền.
5. Chuẩn bị manifest theo [README](README.md), ví dụ [assets/project.example.json](assets/project.example.json); full-frame ảnh tổng hợp hoàn chỉnh, đồng tỷ lệ, các exposure cho từng drawing. Kiểm bằng `python scripts/anime_frames.py project.json --validate`. Nếu chỉ có sprite/lớp ảnh, dùng [BHH Hoạt Hình 2D/2.5D Việt](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-hoat-hinh-2d-viet/SKILL.md) để composite trước; nếu muốn ảnh nguồn nguyên bản dùng [BHH Image Creator](https://github.com/BHHLabs/bhh-skills/blob/main/skills/bhh-image-creator/SKILL.md) tùy chọn.
6. Dựng `python scripts/anime_frames.py project.json --out clip.mp4`; video có FPS thực đã kiểm bằng FFprobe. Phân biệt drawing FPS và output FPS. Nếu video 60 fps chứa hình giữ lâu, không khẳng định có 60 tranh mới mỗi giây.
7. Xem đầu/giữa/cuối, kiểm hình và chuyển động thực, kiểm âm thanh/subtitle, không số cảnh, huy hiệu, thanh tiến trình; chỉ tiêu đề đầu 2–3 giây nếu yêu cầu. Không tự tạo nhạc. Báo giới hạn; nếu thiếu tranh khung hình hoặc TTS, không giao tệp giả như phim hoàn chỉnh.

Mẫu yêu cầu có thể sao chép từ [prompt chung](assets/PROMPT.txt) hoặc [prompt ngang 16:9](assets/PROMPT-NGANG.txt).
