# Nguồn tham khảo

- Lương Việt Hoàng, [Hoạt hình 2D Việt](https://github.com/lvhoang90/hoat-hinh-2d-viet), MIT (2026). Tham khảo mô hình kịch bản JSON, dựng bằng mã, xem trước, giọng đọc/phụ đề theo mốc và vùng an toàn. Đã đọc README, SKILL.md, LICENSE, GHI-CONG.md. Đây không phải fork, không sao chép mã hoặc tài nguyên, không mạo nhận vai trò tác giả của dự án gốc.
- Pillow và FFmpeg: phụ thuộc cục bộ, không đóng gói binary. Font mẫu Noto Sans có sẵn ở máy nghiệm thu, không đóng gói. Không chuyển kèm tài nguyên nhạc, audio hoặc mô hình giọng của kho tham khảo.

## TTS tùy chọn (v0.2.0)

[VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) và [VieNeu-TTS v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo) của Phạm Nguyễn Ngọc Bảo. SDK/mô hình cài riêng theo giấy phép Apache-2.0 của phiên bản này; không sao chép hoặc phân phối lại trọng số hay giọng, không dùng mô hình v2 để mặc định. BHH chỉ cung cấp mã tích hợp và đồng bộ timeline.

## Nguồn bổ sung v0.3.0

[VieNeu-TTS v3 Nano](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Nano) (Phạm Nguyễn Ngọc Bảo) và [KorvaTTS](https://github.com/dogenthq/KorvaTTS) (dogenthq) được sử dụng như phụ thuộc tùy chọn, không phân phối trọng số. KorvaTTS ghi công Supertonic, BlueTTS/BlueCodec và PhoAudiobook; xem giấy phép và NOTICE của dự án. BHH tự phát triển renderer 2D/2.5D và timeline.

## Bộ tranh mẫu v0.4.0

Nền chợ nổi, nhân vật Nam/Mai và trạng thái idle/talk là tranh minh họa nguyên bản được BHH chuẩn bị bằng công cụ tạo ảnh; không lấy hình của kho tham khảo hay IP game.
