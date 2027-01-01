# Danh mục giọng BHH Voice Studio

46 lựa chọn theo engine; có thể trùng tên giữa engine. Chọn mã giọng trực tiếp, không cần truy cập web. Dữ liệu metadata đối chiếu SDK 3.9.2 và Korva 0.1.3. Chưa nghe kiểm từng giọng; không gán vùng miền Korva khi chưa có nguồn.

Dùng `python scripts/voice_catalog.py --engine vieneu-turbo` hoặc `--engine korva --role narrator_female`. Sau khi cài model kiểm `python scripts/voice_studio.py --engine vieneu-turbo --list-voices`. Không tự thay thế nếu thiếu mã giọng.

## vieneu-turbo · 25 preset

Cài đặt: `vieneu==3.9.2`; [mã nguồn](https://github.com/pnnbao97/VieNeu-TTS) · [model](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo).

| Mã dùng trực tiếp | Tên/giới | Vùng | Đặc điểm nguồn |
|---|---|---|---|
| `Adam bựa` | Adam bựa / Nam | Bắc | Phong cách tự nhiên |
| `Trúc Ly` | Trúc Ly / Nữ | Bắc | Phong cách tự nhiên |
| `Thiện Minh` (alias: Anh Khôi) | Thiện Minh / Nam | Bắc | Phong cách kể chuyện |
| `Mai Anh` | Mai Anh / Nữ | Bắc | Phong cách tin tức |
| `Hải Đăng` (alias: Minh Quân Pro, Minh Quân) | Hải Đăng / Nam | Bắc | Phong cách tự nhiên |
| `Thùy Dung` | Thùy Dung / Nữ | Nam | Phong cách tin tức |
| `Thiền Tâm Đức` | Thiền Tâm Đức / Nam | Bắc | Phong cách kể chuyện |
| `Ngọc Huyền` | Ngọc Huyền / Nữ | Bắc | Giọng đọc tự nhiên |
| `Quang Sơn` | Quang Sơn / Nam | Trung | Phong cách tự nhiên |
| `Ngọc Trân` | Ngọc Trân / Nữ | Trung | Phong cách tự nhiên |
| `Minh Đức` | Minh Đức / Nam | Bắc | Phong cách tin tức |
| `Phạm Tuyên` | Phạm Tuyên / Nam | Bắc | Phong cách tự nhiên |
| `Thái Sơn` | Thái Sơn / Nam | Nam | Phong cách kể chuyện |
| `Xuân Vĩnh` | Xuân Vĩnh / Nam | Bắc | Phong cách tự nhiên |
| `Thanh Bình` | Thanh Bình / Nam | Bắc | Phong cách kể chuyện |
| `Ngọc Linh` | Ngọc Linh / Nữ | Bắc | Phong cách kể chuyện |
| `Đoan Trang` | Đoan Trang / Nữ | Bắc | Phong cách tự nhiên |
| `Thục Đoan` | Thục Đoan / Nữ | Nam | Phong cách kể chuyện |
| `Minh Triết` | Minh Triết / Nam | Nam | Phong cách tin tức |
| `Mỹ Duyên` | Mỹ Duyên / Nữ | Nam | Phong cách đọc truyện |
| `Quỳnh Anh` | Quỳnh Anh / Nữ | Bắc | Phong cách đọc truyện |
| `Đức Trí` | Đức Trí / Nam | Nam | Phong cách đọc truyện |
| `Kim Thanh` | Kim Thanh / Nữ | Nam | Phong cách đọc truyện |
| `Adam` | Adam / Nam | Nam | Giọng đọc tự nhiên |
| `Quốc Tuấn` (alias: Mạnh Dũng) | Quốc Tuấn / Nam | Bắc | Phong cách tự nhiên |

Gợi ý vai: narrator_male = Thiện Minh; narrator_female = Trúc Ly; science_male = Minh Đức; science_female = Mai Anh; south_male = Thái Sơn; south_female = Mỹ Duyên; central_male = Quang Sơn; central_female = Ngọc Trân.

## vieneu-nano · 11 preset

Cài đặt: `vieneu==3.9.2`; [mã nguồn](https://github.com/pnnbao97/VieNeu-TTS) · [model](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Nano).

| Mã dùng trực tiếp | Tên/giới | Vùng | Đặc điểm nguồn |
|---|---|---|---|
| `Adam` | Adam / Nam | Nam | Giọng đọc tự nhiên |
| `Ái Hân` | Ái Hân / Nữ | Nam | Phong cách tin tức |
| `Mỹ Duyên` | Mỹ Duyên / Nữ | Bắc | Phong cách đọc truyện |
| `Đức Trí` | Đức Trí / Nam | Bắc | Phong cách đọc truyện |
| `Hữu Quân` | Hữu Quân / Nam | Bắc | Phong cách tin tức |
| `Xuân Tiên` | Xuân Tiên / Nữ | Bắc | Phong cách tin tức |
| `Mai Anh` | Mai Anh / Nữ | Bắc | Phong cách tin tức |
| `Trúc Ly` | Trúc Ly / Nữ | Bắc | Phong cách tự nhiên |
| `Anh Khôi` | Anh Khôi / Nam | Bắc | Phong cách kể chuyện |
| `Minh Quân` | Minh Quân / Nam | Bắc | Phong cách tự nhiên |
| `Mạnh Dũng` | Mạnh Dũng / Nam | Bắc | Phong cách tự nhiên |

Gợi ý vai: narrator_male = Minh Quân; narrator_female = Trúc Ly; science_male = Hữu Quân; science_female = Mai Anh; south_male = Adam; south_female = Ái Hân.

## korva · 10 preset

Cài đặt: `korvatts==0.1.3`; [mã nguồn](https://github.com/dogenthq/KorvaTTS) · [model](https://huggingface.co/dogenthq/KorvaTTS).

| Mã dùng trực tiếp | Tên/giới | Vùng | Đặc điểm nguồn |
|---|---|---|---|
| `gia_bao` | Gia Bảo / Nam | Chưa xác minh | Chưa xác minh |
| `hoang_nam` | Hoàng Nam / Nam | Chưa xác minh | Chưa xác minh |
| `huu_dat` | Hữu Đạt / Nam | Chưa xác minh | Chưa xác minh |
| `quang_huy` | Quang Huy / Nam | Chưa xác minh | Chưa xác minh |
| `thanh_phong` | Thanh Phong / Nam | Chưa xác minh | Chưa xác minh |
| `bao_kim` | Bảo Kim / Nữ | Chưa xác minh | Chưa xác minh |
| `khanh_vy` | Khánh Vy / Nữ | Chưa xác minh | Chưa xác minh |
| `ngoc_huyen` | Ngọc Huyền / Nữ | Chưa xác minh | Chưa xác minh |
| `phuong_linh` | Phương Linh / Nữ | Chưa xác minh | Chưa xác minh |
| `quynh_nhu` | Quỳnh Như / Nữ | Chưa xác minh | Chưa xác minh |

Gợi ý vai: narrator_male = gia_bao; narrator_female = khanh_vy; science_male = quang_huy; science_female = phuong_linh.

