# BHH Image Creator v0.2.1

Skill tạo hình ảnh thực tế, banner, minh họa, tài nguyên hoạt hình và game đa phong cách. Không mặc định một engine, game hoặc thương hiệu. Có công cụ kiểm ảnh, tách sprite và đóng gói asset hoạt hình.

## Cài đặt

- Dùng `npx skills add BHHLabs/bhh-skills --skill bhh-image-creator` với agent hỗ trợ.
- Codex/Claude Code: tải thư mục skill hoặc giải nén ZIP, giữ đầy đủ script và references, đặt vào thư mục skills tương ứng. Nếu chỉ đọc SKILL.md thì vẫn cần source script khi muốn xuất file.
- Tạo ảnh cần công cụ render được phép và khả dụng; skill không cung cấp API hay model tạo ảnh. Mặc định không mất phí nếu dùng công cụ đã được xác nhận 0đ.
- Cài Python 3 và Pillow: `python -m pip install -r requirements.txt`.

```bash
python scripts/inspect_image.py picture.png
python scripts/prepare_animation_assets.py asset-manifest.json output-pack
python scripts/export_sprites.py sheet.png sprite-manifest.json output.zip
```

Đọc [quy trình game đa thể loại](references/game-art.md) và [quy trình hình ảnh hoạt hình](references/animation-art.md). Gói riêng gồm manifest ánh xạ ảnh và metadata nguồn, không giả định đã tạo ảnh hoặc nhập game engine.
