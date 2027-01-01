# Rig chuyển động cơ thể và miệng (v0.2.0)

Tách bộ phận PNG/WebP alpha thật: đầu, cổ, thân, tóc, tay trên/tay dưới, bàn tay, chân trên/chân dưới, bàn chân. Miệng là lớp riêng 3 trạng thái cùng kích thước: closed, mid, open. Vẽ khuôn mặt nền không có miệng chồng. Giữ cùng nhân vật, tỷ lệ và ánh sáng. Đừng cắt tay/chân từ một ảnh nếu phần che khuất không đủ; tạo lại asset gốc.

## Rig JSON
[assets/rig.example.json](../assets/rig.example.json) là ví dụ schema, cần cung cấp ảnh và WAV thật trước khi chạy.
- size: kích thước video. fps: 24/25/30/60; drawing_fps: số khung composite / giây (nên 12–24).
- seconds phải chia hết theo drawing FPS. background là ảnh hoàn chỉnh đúng tỷ lệ.
- parts: mỗi bộ phận có id, parent (bộ phận cha), anchor [x,y] tính từ pivot cha, pivot [x,y] trên ảnh bộ phận. Part gốc có anchor theo tọa độ màn hình. Độ sâu z nhỏ vẽ trước.
- keyframes theo giây tăng dần: t, x/y dịch tương đối từ anchor, angle (độ, chiều kim đồng hồ trong hệ tọa độ ảnh), scale, ease linear/smooth. Giá trị chưa đổi được giữ, nội suy giữa 2 keyframe. Cha xoay thì con đi theo. Tạo động tác đi, vẫy tay, quay đầu, cúi người bằng keyframe riêng từng khớp. Đây là rig cứng 2D, không skin weights, IK hay mô phỏng tóc tự động.
- mouth: mode audio chọn closed/mid/open từ RMS WAV theo từng drawing. WAV PCM16 mono/stereo 8–48 kHz, thời lượng khớp. speaker_windows khoanh đoạn thực sự nói để nhân vật khác không mở miệng. Nếu hơn một mouth audio, bắt buộc có speaker_windows cho từng nhân vật. Dùng đoạn WAV tiếng nói riêng, không trộn nhạc/tiếng ồn trước bước này.
- mouth: mode cues cho phép dùng các trạng thái hình miệng bất kỳ đã cung cấp từ mốc khẩu hình thật (start,end,state); ngoài mốc dùng closed. Script không tự nhận dạng âm vị. RMS không phải kiểm chứng lip-sync âm vị, chỉ nhép theo âm lượng.

## Chạy
```sh
python scripts/anime_motion.py rig.json --validate
python scripts/anime_motion.py rig.json --out rig-build
python scripts/anime_frames.py rig-build/project.json --out anime.mp4
```
Rig xuất PNG full-frame và manifest; copy audio/SRT để ghép. Bước cuối kiểm FPS/codec/audio bằng FFprobe. Nếu thoại dài hơn thời lượng, chỉnh timeline trước. Kiểm thân/tay/chân không rời khớp và mouth đúng lượt; thêm pose nguyên bản cho chuyển động phức tạp. Với phim anime frame-by-frame thật, vẫn có thể dùng chuỗi drawing riêng thay cho rig.

## Nghiệm thu kỹ thuật
Linux: 17/17 test gồm 9 test renderer + 8 rig tests. Test tích hợp đã tạo 12 drawing và MP4 30fps có audio từ fixture hình học/âm thanh (không phải anime hoặc TTS). Kiểm riêng bằng WAV VieNeu Turbo đã tạo lần trước: 4 giây, 48 drawing, 120 output frames, H.264 có audio; hai mouth đều đổi 10 lần và không mở ngoài lượt được gán. Không có demo anime art mới, chưa nghiệm thu lip-sync âm vị hoặc chất lượng phim bằng người xem.

Kiểm thử riêng màn hình ngang: 1280×720 30fps và 1920×1080 60fps có audio fixture, không phải demo anime. [Rig ngang](../assets/rig-landscape.example.json).
