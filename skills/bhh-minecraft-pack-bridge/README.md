# BHH Minecraft Pack Bridge v1.0.0

Công cụ và quy trình miễn phí cho Minecraft Java server có người chơi PE/Bedrock qua Geyser.

- Kiểm tĩnh ZIP/thư mục Java hoặc Bedrock, không chạy nội dung.
- Tạo .mcpack thật và Geyser v2 mappings từ PNG phẳng + base item/model/CMD đã xác minh.
- Kiểm manifest, atlas, mapping và đường dẫn; hướng dẫn Rainbow cho model/khối phức tạp.
- Không phải converter hoàn chỉnh cho furniture, 3D, giáp, UI; không tự cài hoặc restart server.

**Bắt đầu:** [SKILL.md](SKILL.md) · [Quy trình](references/QUY-TRINH.md) · [Nguồn](references/NGUON.md) · [Spec mẫu](assets/spec.example.json).

Ví dụ với pack Java đã được phép sử dụng: `python scripts/pack_bridge.py audit input.zip`. Chỉnh spec từ dữ liệu item thật, dùng UUID riêng. `python scripts/pack_bridge.py build-2d input.zip spec.json --out output-new`. Kiểm: `python scripts/pack_bridge.py verify output-new/pack.mcpack output-new/custom_mappings/bhh_items.json`. Đây là kiểm tĩnh, còn phải thử PE thật.
