---
name: bhh-minecraft-pack-bridge
description: "Nhận link ZIP HTTPS trực tiếp hoặc tệp pack Java PC, tải có quyền, audit và chuyển tài nguyên sang Bedrock/PE cho Geyser, kiểm pack ItemsAdder, Nexo, Oraxen, tạo .mcpack và Geyser custom_mappings cho icon 2D đã xác minh, hướng dẫn Rainbow cho model 3D/khối/âm thanh; phân tích lỗi PC thấy nhưng PE không thấy. Java-to-Bedrock resource pack bridge and diagnostics."
metadata:
  version: "1.1.0"
  scope: "minecraft-java-bedrock-pack-conversion"
---

# BHH Minecraft Pack Bridge

Dành cho chủ server Minecraft Java dùng Geyser để người chơi Bedrock/PE kết nối. Không thay đổi plugin hoặc server gốc chỉ vì cần đổi giao diện trên PE.

## Bắt đầu: hỏi nguồn pack
Nếu chưa có tệp, hỏi: **"Anh gửi link HTTPS tải trực tiếp ZIP resource pack Java đã merge, hoặc đính kèm ZIP cho em nhé; anh có quyền tải và chuyển pack này không?"** Không đòi URL có token riêng, cookie, mật khẩu; nếu link Drive riêng hoặc Library, dùng connector được cấp quyền hoặc người dùng tải ZIP bằng ứng dụng chính thức và đính kèm. Không vượt đăng nhập/CAPTCHA/TeraBox, không tự theo redirect, không fetch nguồn khác. Không tự tải nhạc bảo hộ từ bên ngoài; chỉ cần texture/icon có quyền, không xuất âm thanh.

Khi người dùng cho phép tải direct HTTPS, chạy `process --url-stdin --authorized-download --out output-new` (nhập URL ở stdin; tránh lộ query trong lịch sử shell/log). Tự audit ngay khi có ZIP hợp lệ. Nếu có `--spec spec.json` với mapping thật do người dùng cung cấp hoặc xác minh, tự build và verify .mcpack + JSON. Nếu chưa đủ, ghi bản nháp mapping từ các model phẳng trực tiếp có bằng chứng, không bịa base item/CMD hoặc Bedrock ID, hỏi đúng mục còn thiếu. Không dựng spec tự xác nhận từ JSON do pack mang theo. Đây là pipeline tự động có điều kiện, không phải converter toàn bộ pack.

## Chế độ và điều kiện
- **Audit:** kiểm ZIP hoặc thư mục pack đã xuất. Xác định pack.mcmeta, assets, namespace, texture, model, item definitions, blockstate, font, âm thanh; phân biệt pack Java, pack Bedrock và thư mục plugin/config. Ghi loại bằng chứng, không đoán plugin từ tên file tùy ý.
- **2D có mapping đã xác minh:** khi có PNG phẳng và giá trị Java base item + item_model hoặc custom_model_data thật, dùng script cục bộ xuất pack .mcpack và mapping Geyser v2. Không tự suy ra base item/CMD từ tên PNG. 
- **3D, khối, giáp, âm thanh, nội thất:** hướng dẫn Rainbow hoặc quy trình phù hợp phiên bản, kiểm tài liệu. Chỉ dùng Thunder cho pack sửa tài nguyên vanilla đơn giản. Không tự tuyên bố có converter mọi model hoặc UI.
- **Chẩn đoán:** PE chỉ thấy item vanilla, texture hồng/đen, lỗi pack tải, trùng UUID/identifier, model đặt xuống mất, animation/sound sai. Kiểm dữ kiện trước, đề xuất một thử nghiệm nhỏ.
- **Triển khai:** cung cấp file và runbook cho server thử nghiệm; không tự restart production, xóa pack cũ hoặc thay dữ liệu plugin nếu chưa cho phép.

## Quy trình
1. Chốt Java/server (Paper/Spigot, Velocity, Bungee, Fabric, Standalone), phiên bản plugin, Geyser/API và Bedrock; hỏi ZIP resource pack đã merge hoàn chỉnh và config/mapping liên quan (không lấy token, mật khẩu hoặc dữ liệu người chơi). Tôn trọng quyền của pack, model và texture; không xuất tài nguyên ra ngoài.
2. Sao lưu, kiểm bằng công cụ đọc tĩnh, dùng [QUY-TRINH.md](references/QUY-TRINH.md). Lập bảng từng nhóm: 2D / 3D / block / furniture / glyph / armor / sound / UI; có nguồn bằng chứng, trạng thái hỗ trợ, thiếu gì.
3. Chọn phương pháp:
   - Icon 2D: dùng mẫu [spec.json](assets/spec.example.json), chỉ chuyển khi có dữ liệu exact được người dùng cung cấp/xác minh; đặt pack UUID riêng và min_engine_version đúng.
   - Pack custom phức tạp: chạy Rainbow trên client Java Fabric tương thích, nạp pack thật và map nội dung; thử từng item. Geyser không tự chuyển pack java.
   - Pack thay texture vanilla: cân nhắc Thunder; không dùng để tự tạo mapping custom.
4. Xuất riêng **resource pack Bedrock** và **custom_mappings JSON**. Mỗi identifier duy nhất, atlas icon và đường dẫn texture khớp, manifest UUID header/module khác nhau. Giữ pack UUID khi cập nhật, tăng version. Không đổi đuôi ZIP Java thành MCPACK.
5. Kiểm file thật: ZIP/manifest, giới hạn, texture, đối chiếu mapping. Không khẳng định test trong Minecraft nếu chỉ chạy Python; kiểm Java hiển thị gốc, Geyser log, PE tải pack, inventory/hand và khi đặt block nếu phù hợp. Những phần chưa chuyển ghi rõ.
6. Bàn giao file, danh sách item đã chuyển/không chuyển, lỗi và hướng dẫn sao lưu/cài đặt. Dùng đúng thư mục Geyser thực tế; custom content bật theo cấu hình phiên bản. Chỉ restart test khi được phép.

## Công cụ cục bộ
- `python scripts/pack_bridge.py process --url-stdin --authorized-download --out output-new` → nhập URL ZIP HTTPS đã được cho phép; tải vào thư mục tạm, nghiệm thu giới hạn (128 MiB, 60 giây; chỉ public IP được xác minh, TLS, không proxy/redirect/login), audit, mapping-draft.json, pipeline-report.json. Không lưu URL/query bí mật trong báo cáo. Link không phù hợp thì dùng file local.
- `python scripts/pack_bridge.py process input.zip --spec spec.json --out output-new` (hoặc thư mục pack local). Khi spec đủ dữ liệu xác minh, tự audit → build → verify → bàn giao .mcpack thật, custom_mappings JSON, báo cáo và hash. Với link, thêm `--spec spec.json` vào lệnh stdin trên. Không spec → audit + draft, không tạo .mcpack giả.
- `python scripts/pack_bridge.py audit input.zip` hoặc thư mục → JSON inventory đọc tĩnh, không giải nén ZIP, không chạy nội dung.
- `python scripts/pack_bridge.py build-2d input.zip spec.json --out output-new` → thật sự tạo `pack.mcpack`, `custom_mappings/bhh_items.json`, `report.json` trong thư mục mới. Chỉ chuyển PNG 2D với mapping xác minh, Geyser v2. Không convert 3D tự động, không ghi server.
- `python scripts/pack_bridge.py verify output-new/pack.mcpack output-new/custom_mappings/bhh_items.json` → kiểm tĩnh manifest, atlas và mapping v2 thuộc phạm vi hẹp. Không đánh giá render/client.
- `python -m unittest discover -s scripts -p 'test_*.py'` → kiểm thử cục bộ; không cần API, Minecraft hay tải dependency.
- Nếu chỉ có SKILL.md, vẫn dùng workflow, nói rõ không có script / chưa chạy.

## Chuyển hướng
Không làm game server mới, không bypass license/DRM, không chạy .jar/.exe/command lạ từ pack. Không thay plugin ItemsAdder/Nexo/Oraxen chỉ để hỗ trợ PE. Khi không biết version, không tự dùng schema v2 cho Geyser cũ; kiểm tài liệu tại [NGUON.md](references/NGUON.md).
