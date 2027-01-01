# Timeline, cài và mở rộng

## Phụ thuộc

- Python 3.10+, Pillow: `python -m pip install -r requirements.txt`
- FFmpeg có libx264 và ffprobe trong PATH. Linux, Windows, macOS có thể dùng cùng cú pháp Python; bản nghiệm thu này chỉ chạy Linux.
- Cần font TTF/OTF hỗ trợ dấu tiếng Việt. Mặc định đường dẫn Noto Sans Bold trên Linux; nếu khác dùng `--font /duong/dan/font.ttf`. Không tự tải font; giữ giấy phép khi đóng gói.
- Không cần Node, Chromium, tài khoản, API hoặc máy chủ.

## JSON

`title`: tên clip. `actors`: khóa ID và tùy chỉnh màu `shirt/hair/skin` (mã HEX hoặc màu Pillow). `scenes`: 1–60 cảnh, tổng tối đa 300 giây.

Mỗi cảnh:
- `setting`: cho-noi | hem-sai-gon | san-que | tiem-tap-hoa | nha-tro.
- `seconds`: 0,5–60 giây.
- `caption`: phụ đề trong cả cảnh, hoặc thay bằng `cues`: danh sách đối tượng `start,end,text` theo thời gian **cục bộ của cảnh**, không chồng nhau. Mỗi đoạn ≤150 ký tự; chia ngắn để tránh quá 4 dòng.
- `cast`: tối đa 3 nhân vật. Mỗi phần tử: `id` đã khai báo; `x` vị trí bắt đầu 25–335 trên khung chuẩn 360; `target_x` điểm đi đến, `scale` 0.5–1.5; `action`: idle, walk, wave, talk, surprise; `expression`: vui, buon, ngac-nhien, thuong.
- `visual_mode`: 2d (mặc định) hoặc 2.5d ở cấp dự án/cảnh; `camera` tùy chọn `pan_start/pan_end` (-35..35), `zoom_start/zoom_end` (1..1.25), `foreground` (boolean). Các lớp nền xa, nhân vật và vật gần camera dịch khác nhau; `depth` của nhân vật từ -1 (xa) đến 1 (gần). Camera nội suy mượt và giữ khu vực nhân vật trong khung.
- `speech`: danh sách mốc cục bộ `id,start,end` cho nhân vật đang nói, được voice.py tự tạo từ clip từng câu. Nếu có speech, nhân vật chỉ mấp máy trong lượt được gán. Người dẫn ngoài khung không gán miệng.
- Chuyển cảnh mặc định là cut; có thể khai báo transition={"type":"dissolve","seconds":0.25} ở cảnh sau (0.1–0.5 giây, tối đa nửa cảnh). Blend hình cuối cảnh trước vào hình mới, giữ nguyên timeline và phủ phụ đề mới sau blend. 2.5D là lớp ảnh 2D giả lập độ sâu, không phải renderer 3D hay hoạt ảnh xương. Miệng theo lượt không phải căn âm vị.

## Animation theo nhiều pose

Khai báo animations ở từng actor, action_track/keyframes ở từng cast; xem [motion.md](motion.md). Hỗ trợ cycle hoặc one-shot, vẫn tương thích mốc thoại.

## Hình minh họa tùy chọn

Thêm assets, background_asset, sprite/talk_sprite và layers theo [quy trình ảnh](art.md); dự án vẫn chạy 2D/2.5D cũ nếu không có tài nguyên ảnh.

## TTS tùy chọn

Khai báo `voices` ở cấp dự án và `dialogue` ở từng cảnh; xem [hướng dẫn giọng Việt](tts.md). Script đo âm thanh từng câu, căn cue cục bộ và chỉ tăng số khung để câu thoại không bị cắt.

## Kiểm chứng âm thanh

Chỉ nhập audio do người dùng cung cấp hoặc được phép tạo/dùng. Voice-over nên có giọng tiếng Việt hợp lệ; có thể thu thủ công hoặc dùng TTS offline đã cài. BHH hỗ trợ VieNeu-TTS v3 Turbo cài riêng; không đóng gói mô hình hoặc giọng. Kiểm tra giấy phép riêng của mô hình/giọng và sự đồng thuận khi sử dụng giọng nhận diện được. Không tự clone giọng. Mốc cue căn theo audio thật, không giả lập căn từng từ. 

```bash
ffprobe -v error -show_streams -show_format -of json voice.wav
python scripts/render.py project.json --audio voice.wav --out clip.mp4 --width 720 --fps 24
```

Renderer từ chối tệp không có luồng audio và thời lượng lệch hơn 0,25 giây. Nếu audio ngắn hơn clip trong dung sai, bổ sung im lặng cuối; nếu dài hơn trong dung sai, cắt đúng thời lượng. Không có nhạc tự động. Chỉ sử dụng nhạc gốc được phép hoặc âm thanh người dùng cung cấp.

## Mở rộng

Thêm thiết kế nhân vật bằng cách sửa `draw_actor`, thêm cảnh trong `SCENES` và `background`, thử `--preview` các mốc. Giữ tính xác định: cùng dự án và thời điểm tạo cùng khung hình, không dùng ngẫu nhiên không seed. Lưu bản gốc khi chỉnh sửa và dùng tên đầu ra mới. 

```bash
python -m unittest discover -s tests -v
python scripts/render.py assets/mau.json --validate
python scripts/render.py assets/mau.json --preview 1 --out shot1.png
python scripts/render.py assets/mau.json --out demo.mp4 --width 720 --fps 24
```

Bản xem trước 720×1280. MP4 H.264/yuv420p, tùy chọn width 360–1080 (số chẵn, 9:16 với chiều cao nguyên chẵn), fps 24/25/30/60/120. Ngang 16:9 dùng --aspect 16:9 --width 1280 hoặc 1920, cần ảnh nền ngang riêng và sprite cho tất cả nhân vật. Font được hệ thống dùng tại lúc dựng, không bán kèm trong ZIP.

## Màn hình sạch

`title_seconds` cấp dự án: mặc định 2.5 giây, chấp nhận 2–3 hoặc 0 để ẩn. Đồng hồ tính từ đầu video, không lặp lại khi sang cảnh. Không tự chèn số cảnh, nhãn bước, watermark góc hay thanh tiến trình. Phụ đề tiếng Việt ở phía dưới vùng an toàn.

`subtitle_style` cấp dự án: minimal (mặc định, chữ sáng viền nhẹ), outline (viền rõ, không nền), soft (nền mờ nhẹ). Không tạo hộp cứng hoặc nhãn bước. Cut là mặc định; dissolve đã thực hiện ở v0.6.0, giữ độ dài cảnh, không trộn phụ đề cũ.

## V0.6.0 phim chuyển động

- require_motion=true chặn phim chỉ pan/zoom; intentional_hold tối đa 1,5 giây, toàn phim phải có chuyển động thân hoặc đạo cụ. Báo motion trong JSON. require_audio=true chặn render thiếu hoặc rỗng audio.
- mouth_poses ở actor (closed, mid, open là ID sprite đã khai báo); mouth_track ở scene là danh sách {id,start,end,state}, ưu tiên khi idle/talk. Walking pose giữ ưu tiên; dùng Anime Studio rig nếu cần đồng thời toàn thân/miệng.
- attachment_track ở layer: [{start,end,actor,offset_x,offset_y}]; offset theo anchor/ground nhân vật, cho đạo cụ bám theo hoặc chuyển tay theo timeline. visible_start/visible_end điều khiển xuất hiện. Căn pose tay và vị trí bàn giao thủ công.
- Tỷ lệ 16:9 chỉ dùng asset nền ngang và sprite, không kéo giãn cảnh mặc định. Xem [tiêu chuẩn phim](film-standards.md).
