# BHH Minecraft Pack Bridge v1.1.0

Công cụ và quy trình miễn phí cho Minecraft Java server có người chơi PE/Bedrock qua Geyser.

**Gửi link → tải có quyền → audit → mapping draft hoặc chuyển PNG 2D thật → verify.**
- Skill hỏi link ZIP HTTPS trực tiếp hoặc tệp ZIP/thư mục đã xuất, cùng quyền tải và chuyển.
- Link public trực tiếp đã được cho phép: tải giới hạn 128 MiB / 60 giây, TLS xác minh hostname, kết nối IP public đã kiểm tra; không redirect, proxy, cookie, login hay vượt TeraBox/CAPTCHA.
- Với Drive/Library riêng hoặc link trang chia sẻ/redirect, dùng kết nối được cấp quyền hay tải bằng ứng dụng chính thức rồi chuyển file local. Không tự xuất dữ liệu sang dịch vụ khác.
- Audit tĩnh ZIP/thư mục; bản nháp chỉ nhận các modern item definition đơn giản và model generated một layer, có PNG thật. Base item/Bedrock ID vẫn cần người dùng xác minh.
- Có spec xác minh: xuất .mcpack thật + Geyser mapping v2, kiểm manifest, atlas, PNG, SHA. Không spec thì báo cáo/draft, không bịa file chuyển.
- Không chuyển audio, furniture, 3D, giáp mặc, UI hay behavior tự động; hướng dẫn Rainbow theo phiên bản nếu phù hợp. Chưa kiểm client Minecraft thật.

**Bắt đầu:** [SKILL.md](SKILL.md) · [Quy trình](references/QUY-TRINH.md) · [Nguồn](references/NGUON.md) · [Spec mẫu](assets/spec.example.json).

Nhập link ở prompt ẩn (không paste link signed vào lệnh shell hoặc Prompt Studio công khai):
```bash
python scripts/pack_bridge.py process --url-stdin --authorized-download --out output-new
```
Khi đã có spec chính xác, thêm `--spec spec.json`; nếu link không phải ZIP direct, dùng:
```bash
python scripts/pack_bridge.py process input.zip --spec spec.json --out output-new
```
File đầu ra: `audit.json`, `mapping-draft.json`, `pipeline-report.json`; nếu đủ mapping thêm `pack.mcpack`, `custom_mappings/bhh_items.json`, `report.json`. Dùng một thư mục mới mỗi lần; không ghi đè. Thư mục tạm chứa download được xóa khi kết thúc. Các lệnh `audit`, `build-2d`, `verify` cũ vẫn hỗ trợ.

Kiểm thử mẫu cục bộ (chỉ mẫu hư cấu, không dùng pack sản xuất hoặc UUID mẫu):
```bash
python scripts/pack_bridge.py process assets/demo-java --spec assets/spec.example.json --out demo-output-new
python -m unittest discover -s scripts -p "test_*.py"
```
Đây là kiểm tĩnh và test downloader giả lập; chưa kiểm render/client PE thật.
