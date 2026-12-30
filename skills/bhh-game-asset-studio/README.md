# BHH Game Asset Studio v1.0.0
Quy trình vẽ game 2D/2.5D và chuẩn hóa PNG cho pipeline modular. [SKILL.md](SKILL.md), [nhóm asset](references/art-pipeline.md), [hợp đồng export](references/export.md).

Thử bản local với fixture pixel do BHH tạo riêng: `python scripts/pack.py assets/spec.example.json --out output-demo`. Cần Python 3.10+ và Pillow; không cần API. Fixture chỉ là ảnh minh họa nhỏ để kiểm logic, không phải art pack production. Output manifest và ảnh theo thư mục group/x1..x4/ID.png. Test: `python -m unittest discover -s scripts -p "test*.py"`. Chưa thử engine/game thật.
