# Giọng đọc tiếng Việt ngoại tuyến

Tích hợp tùy chọn **VieNeu-TTS v3 Turbo** bằng Python SDK `vieneu==3.9.2`. Mô hình và SDK do Phạm Nguyễn Ngọc Bảo phát triển; [mã nguồn](https://github.com/pnnbao97/VieNeu-TTS), [model card](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo) ghi Apache-2.0. Chỉ dùng preset v3 Turbo, không dùng giọng v2 hạn chế thương mại, không đóng gói trọng số hoặc mẫu giọng, không clone giọng. Kiểm tra giấy phép của đúng phiên bản và giọng trước khi phân phối.

## Cài đặt

- Python 3.10+, Pillow, FFmpeg, FFprobe và font Unicode; xem [README](../README.md).
- `python -m pip install -r requirements-tts.txt` (Windows có thể dùng `py -3`).
- Lần đầu `python scripts/voice.py --download-model --list-voices` tải mô hình từ Hugging Face; cần đủ RAM, dung lượng đĩa và Internet. Không cần API key. Không tải nếu người dùng chưa đồng ý.
- Mặc định script đặt `HF_HUB_OFFLINE=1`; bỏ cờ tải sau khi có cache. Bản 0.5 gọi API tắt telemetry của ONNX Runtime và tắt telemetry Hub trước khi khởi tạo engine; nếu không có API bắt buộc thì báo lỗi. Không coi cờ này là bằng chứng mọi phụ thuộc không có mạng. Nếu thiếu cache, báo lỗi; không chuyển sang API dịch vụ.
- Mặc định ONNX CPU fp32; `--precision int8` chỉ nên thử trên CPU hỗ trợ VNNI.

## Chọn engine

- `--engine vieneu-turbo`: 48 kHz, CPU ONNX mặc định, nhiều preset.
- `--engine vieneu-nano`: cùng SDK, model Nano 24 kHz chạy CPU, ưu tiên máy yếu. [Model Apache-2.0](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Nano). WAV tổng hợp được chuẩn hóa 48 kHz để ghép; không tăng chất lượng gốc.
- `--engine korva`: cài `python -m pip install -r requirements-korva.txt`; 44,1 kHz, CPU, 10 giọng theo tài liệu [KorvaTTS](https://github.com/dogenthq/KorvaTTS), [giấy phép model](https://github.com/dogenthq/KorvaTTS/blob/main/MODEL_LICENSE.md). Cũng chuẩn hóa WAV để ghép.

Ví dụ lần đầu `python scripts/voice.py --engine vieneu-nano --download-model --list-voices`; khi chạy lại bỏ cờ tải. Với Korva dùng `--engine korva`. Không tự thay engine nếu thiếu model hoặc tên giọng không hợp lệ. Có thể chọn tên giọng theo danh sách của từng engine.

## Nguồn nghiên cứu thêm (chưa tích hợp)

- [Piper](https://github.com/OHF-Voice/piper1-gpl) có giọng [vi_VN-vais1000-medium](https://huggingface.co/rhasspy/piper-voices/blob/main/vi/vi_VN/vais1000/medium/MODEL_CARD), một giọng 22.05 kHz; dữ liệu ghi CC BY 4.0. Kiểm riêng giấy phép code GPL và model.
- [VietTTS](https://github.com/dangvansam/viet-tts) code Apache-2.0, cần kiểm riêng giấy phép các model/giọng và phần cứng trước khi dùng.
- [eSpeak NG](https://github.com/espeak-ng/espeak-ng) nhẹ, GPL-3.0+, hỗ trợ tiếng Việt, chất giọng tổng hợp cơ bản. Chỉ tham khảo, không dùng thay khi lỗi.

## Danh mục giọng tích hợp

Đọc [46 preset theo engine](voices.md) và assets/voice-catalog.json. Dùng scripts/voice_catalog.py không cần model để chọn mã, sau đó --list-voices khi engine đã cài để xác minh. Giữ giọng nhất quán trong timeline; không tự đổi giọng.

## Khai báo giọng

Trong JSON cấp dự án: `"voices":{"nam":"Thiện Minh","mai":"Trúc Ly"}`.
Trong cảnh: `"dialogue":[{"speaker":"nam","text":"Mai ơi!"},{"speaker":"mai","text":"Em đây!"}]`.
Tên giọng lấy từ danh sách do model trả về (Turbo: Thiện Minh/Trúc Ly; Nano: Minh Quân/Trúc Ly; Korva: gia_bao/khanh_vy); tùy chọn `voice` ghi đè cho một câu; nếu không có speaker thì dùng giọng mặc định. Không đọc caption nếu `dialogue: []`. Khi chưa có dialogue, dùng các cue sẵn có hoặc caption làm câu đọc. Câu tối đa 150 ký tự; chia mỗi ý thành câu ngắn.

```bash
python scripts/voice.py assets/mau-giong.json --out-dir voice-build --render
```

TTS sinh từng câu riêng, xuất WAV mono PCM 48 kHz; đo số mẫu thật, tạo cue theo câu, thêm khoảng nghỉ 0.2 giây, giữ 0.25 giây cuối và căn số khung theo FPS. Không ghi đè đầu ra. Không rút ngắn cảnh hoặc cắt lời để ép vào clip; nếu vượt 60 giây/cảnh hay 300 giây/clip, chia clip. Có thể bỏ `--render` để kiểm tra WAV và timeline trước.

Đầu ra: `voice.wav`, `timeline.json`, và `clip.mp4` nếu render. Dùng `--default-voice` để chọn giọng dẫn, `--fps 24|25|30|60|120` (mặc định 24), `--width` và `--font` cho renderer. TTS không tách giọng từ video; nếu nhập tệp ghi âm, trích đúng audio bằng FFmpeg và căn cue theo lời đã nghe.

## Nghiệm thu

Mở nghe hết WAV và MP4; xem chữ tiếng Việt, tiếng cuối câu không bị mất, nội dung đọc đúng và không bị lặp. Kiểm tra FFprobe xác nhận video có audio, thời lượng khớp và khung 9:16. Lượt miệng theo câu có speaker trong cast khi có pose tương ứng; body animation đang đi/chạy được ưu tiên. Cue khớp ở cấp câu, chưa phải căn từng từ hoặc lip-sync âm vị. Test fixture sóng âm không chứng minh chất lượng đọc tiếng Việt. Không gọi một bản có tiếng rỗng là đã có lời nói.

### Kết quả chạy thực tế

Thử Linux CPU ONNX INT8 với VNNI, SDK 3.9.2, cache đã tải; đặt HF_HUB_OFFLINE=1. Hai câu tạo giọng thực, lần lượt 1,36 và 1,68 giây; timeline tăng từ 4 giây lên 4,167 giây, MP4 100 khung H.264/AAC. Kiểm tra tín hiệu không im lặng và thông số bằng FFprobe. Chưa xác minh chất lượng phát âm bằng người nghe.

### Nghiệm thu v0.3.0

Linux CPU ngoại tuyến sau tải cache: Turbo INT8 4,083 giây (98 khung), Nano 6 giây (144 khung, 720×1280), Korva 6 giây (144 khung, 360×640); FFprobe xác nhận H.264/AAC và thời lượng. RMS WAV tương ứng -21,4, -19,83, -19,39 dBFS. Không phải kết quả chấm chất lượng giọng hay đồng bộ âm vị; không thử trên máy người dùng.

Từ v0.6.0 voice.py tạo mouth_track bằng RMS của từng đoạn PCM thật ở 12 mẫu/giây; nếu không nói, miệng đóng. Không phải căn âm vị. Renderer kiểm audio không im lặng, FFprobe kiểm FPS, số khung và thời lượng. 120fps không nâng số pose.
