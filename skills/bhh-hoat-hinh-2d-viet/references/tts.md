# Giọng đọc tiếng Việt ngoại tuyến

Tích hợp tùy chọn **VieNeu-TTS v3 Turbo** bằng Python SDK `vieneu==3.9.2`. Mô hình và SDK do Phạm Nguyễn Ngọc Bảo phát triển; [mã nguồn](https://github.com/pnnbao97/VieNeu-TTS), [model card](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo) ghi Apache-2.0. Chỉ dùng preset v3 Turbo, không dùng giọng v2 hạn chế thương mại, không đóng gói trọng số hoặc mẫu giọng, không clone giọng. Kiểm tra giấy phép của đúng phiên bản và giọng trước khi phân phối.

## Cài đặt

- Python 3.10+, Pillow, FFmpeg, FFprobe và font Unicode; xem [README](../README.md).
- `python -m pip install -r requirements-tts.txt` (Windows có thể dùng `py -3`).
- Lần đầu `python scripts/voice.py --list-voices` tải mô hình từ Hugging Face; cần đủ RAM, dung lượng đĩa và Internet. Không cần API key. Không tải nếu người dùng chưa đồng ý.
- Sau khi mô hình nằm trong bộ nhớ đệm, đặt `HF_HUB_OFFLINE=1` nếu cần cưỡng chế ngoại tuyến. Nếu thiếu cache, báo lỗi; không chuyển sang API dịch vụ.
- Mặc định ONNX CPU fp32; `--precision int8` chỉ nên thử trên CPU hỗ trợ VNNI.

## Khai báo giọng

Trong JSON cấp dự án: `"voices":{"nam":"Thiện Minh","mai":"Trúc Ly"}`.
Trong cảnh: `"dialogue":[{"speaker":"nam","text":"Mai ơi!"},{"speaker":"mai","text":"Em đây!"}]`.
Tên giọng lấy từ danh sách do model trả về; tùy chọn `voice` ghi đè cho một câu; nếu không có speaker thì dùng giọng mặc định. Không đọc caption nếu `dialogue: []`. Khi chưa có dialogue, dùng các cue sẵn có hoặc caption làm câu đọc. Câu tối đa 150 ký tự; chia mỗi ý thành câu ngắn.

```bash
python scripts/voice.py assets/mau-giong.json --out-dir voice-build --render
```

TTS sinh từng câu riêng, xuất WAV mono PCM 48 kHz; đo số mẫu thật, tạo cue theo câu, thêm khoảng nghỉ 0.2 giây, giữ 0.25 giây cuối và căn số khung theo FPS. Không ghi đè đầu ra. Không rút ngắn cảnh hoặc cắt lời để ép vào clip; nếu vượt 60 giây/cảnh hay 300 giây/clip, chia clip. Có thể bỏ `--render` để kiểm tra WAV và timeline trước.

Đầu ra: `voice.wav`, `timeline.json`, và `clip.mp4` nếu render. Dùng `--default-voice` để chọn giọng dẫn, `--fps 24|25|30` (mặc định 24), `--width` và `--font` cho renderer. TTS không tách giọng từ video; nếu nhập tệp ghi âm, trích đúng audio bằng FFmpeg và căn cue theo lời đã nghe.

## Nghiệm thu

Mở nghe hết WAV và MP4; xem chữ tiếng Việt, tiếng cuối câu không bị mất, nội dung đọc đúng và không bị lặp. Kiểm tra FFprobe xác nhận video có audio, thời lượng khớp và khung 9:16. Cue khớp ở cấp câu, chưa phải căn từng từ hoặc lip-sync âm vị. Test fixture sóng âm không chứng minh chất lượng đọc tiếng Việt. Không gọi một bản có tiếng rỗng là đã có lời nói.

### Kết quả chạy thực tế

Thử Linux CPU ONNX INT8 với VNNI, SDK 3.9.2, cache đã tải; đặt HF_HUB_OFFLINE=1. Hai câu tạo giọng thực, lần lượt 1,36 và 1,68 giây; timeline tăng từ 4 giây lên 4,167 giây, MP4 100 khung H.264/AAC. Kiểm tra tín hiệu không im lặng và thông số bằng FFprobe. Chưa xác minh chất lượng phát âm bằng người nghe.
