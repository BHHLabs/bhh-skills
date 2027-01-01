# BHH Anime Studio v0.2.0

Frame assembler offline cho phim ngắn 2D, 2.5D hoặc khung hình từ phần mềm 3D. Đây không phải mô hình sinh anime, không phải Blender và không tự vẽ in-between. Tách quy trình vẽ/hoạt họa khỏi xuất video. Chọn 24/25/30/60 FPS đầu ra; 4–60 drawing FPS. 9:16 hoặc 16:9. H.264/yuv420p, AAC nếu có âm thanh. Tự kiểm FFprobe.

## Cài
Có Python 3.10+, Pillow và FFmpeg/FFprobe trong PATH. Phụ đề yêu cầu FFmpeg libass và font Unicode hỗ trợ tiếng Việt.
```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/anime_frames.py project.json --validate
python scripts/anime_frames.py project.json --out film.mp4
```
Không API key. Chỉ tải thư viện/model khi được phép. Linux đã kiểm thử; Windows/macOS/Termux chưa nghiệm thu.

## Manifest
Đặt JSON cùng thư mục với frame, WAV và SRT. Đường dẫn tương đối POSIX, ảnh PNG/JPEG/WebP full-frame không alpha hở. Khung hình tất cả có tỷ lệ đúng. Mỗi shot có drawing_fps và frames theo thứ tự; exposure là số tick giữ tranh. Ví dụ 12 drawing FPS, exposure=2 là 1/6 giây. Timeline cộng dồn dùng phân số, làm tròn theo FPS xuất. Mặc định require_audio=true; khi cố ý làm clip không tiếng phải khai báo false. Có audio thì thời lượng phải khớp trong 0,25 giây; không im lặng. Tùy chọn subtitles là SRT UTF-8 mốc toàn video; script kiểm cue và burn-in bằng libass. Không tự thêm title, watermark, số cảnh hay progress.

[assets/project.example.json](assets/project.example.json) là **schema mẫu**, chưa có ảnh hoặc file âm thanh tương ứng; không phải bản demo hoàn chỉnh. Chỉ điền frame/gốc thực. Không ghi đè file. Tối đa 300 giây, 60 cảnh, 18.000 khung xuất.

## Chất lượng
Mẫu test hình học chỉ xác nhận thời lượng, số khung, audio mux, xử lý lỗi. Chưa có anime art demo mới ở bản này; không gọi fixture là anime. Sau khi có frame thật, chạy kiểm nghiệm continuity, tay/chân, biểu cảm và nghe thoại, rồi xuất MP4. Không yêu cầu video mô phỏng người thật hoặc bản nhạc/vật liệu chưa được phép.

## Chuyển động cơ thể và khẩu hình

Dùng [rig cơ thể](references/rig-motion.md) và [manifest mẫu](assets/rig.example.json) khi có bộ ảnh tách lớp. Rig tạo chuỗi frame từ pivot, keyframe cha/con, mouth poses theo WAV hoặc cue thật. [Prompt chuẩn](assets/PROMPT.txt). Nghiệm thu v0.2.0: 17/17 test kỹ thuật; WAV VieNeu đã có được dùng kiểm lượt miệng và mux thực. Chưa có anime art demo mới.

## Màn hình ngang YouTube

Dùng 16:9 với size [1280,720] hoặc [1920,1080], fps 24/25/30/60. Dùng nền ngang đúng tỷ lệ, đặt lại anchor và camera/bố cục; không kéo giãn bản dọc. [Rig mẫu ngang](assets/rig-landscape.example.json) · [Prompt ngang](assets/PROMPT-NGANG.txt).
