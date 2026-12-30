# Chuyển pack Java → Bedrock/PE thực tế

## 1. Tách vai trò
- ItemsAdder/Nexo/Oraxen vẫn tạo vật phẩm và gameplay phía Java server. Người dùng cần **pack resource Java đã build/merge**, không chỉ file ZIP config plugin.
- Geyser chuyển kết nối/protocol và ánh xạ item; không tự chuyển tài nguyên. Java pack có pack.mcmeta, assets/<namespace>/..., Bedrock pack có manifest.json, textures/...
- Tên icon/model không đủ xác minh item: phải biết base item (ví dụ minecraft:paper), Java item_model (1.21.4+) hoặc custom_model_data cũ từ item đã tạo/config thực.
- Thư mục config plugin và các JAR không thuộc phạm vi chuyển tài nguyên; không thực thi chúng. Không xuất tài sản của người mua pack lên GitHub.

## 2. Bảng quyết định
| Nội dung | Hướng xử lý | Kiểm sau chuyển |
|---|---|---|
| PNG item phẳng | build-2d với spec exact hoặc Rainbow | icon inventory và cầm tay |
| item 3D | Rainbow tương thích, kiểm report | GUI, tay trái/phải, người thứ nhất/ba |
| block dùng state override | Rainbow /rainbow auto blocks, thử map block | đặt/đập block trong test world |
| furniture ItemDisplay | Geyser còn giới hạn; kiểm extension hỗ trợ hợp pháp | đặt trong world, xoay, va chạm, tháo |
| giáp/elytra | Rainbow nếu loại được hỗ trợ | item inventory và lúc mặc; không hứa behavior |
| glyph/font/custom GUI | cần chuyển riêng và kiểm thực tế | icon chữ/menu, không đảm bảo giống Java |
| sound | công cụ tương thích, map và thử khi có quyền | âm thanh đúng sự kiện |
| vanilla texture | Thunder nếu hỗ trợ | đối chiếu pack Bedrock |

## 3. Rainbow workflow (client Java, không phải plugin server)
Cài Fabric + Rainbow đúng phiên bản theo nguồn. Vào server test hoặc world có pack Java đã nạp; xác nhận item PC hiển thị đúng. Tạo phiên chuyển:
```
/rainbow create bhh-demo
/rainbow auto blocks
/rainbow auto inventory
```
Mở menu item của plugin, hoặc chest test có các item custom; dừng quét bằng `/rainbow auto stop`. Với một item đang cầm dùng `/rainbow map item`, với inventory dùng `/rainbow mapinventory`. Xem các lệnh theo bản Rainbow đang dùng; chỉ kiểm phần cần thiết. Kết thúc `/rainbow finish`. Tại .minecraft/rainbow/<tên>, xem report.txt; pack.zip là pack Bedrock, custom_mappings là JSON, lang (nếu có) là locale overrides. Có thể giữ pack.zip hoặc đổi đuôi sang .mcpack **chỉ sau khi xác nhận là Bedrock pack**. Không cần giải nén pack Bedrock để Geyser gửi.
 
## 4. Công cụ BHH cho PNG 2D
- Chỉ đưa vào spec các texture đơn PNG tĩnh đã xác minh là icon phẳng. Không tự dùng layer0 từ model phức tạp hoặc animation. Script kiểm PNG structure/CRC và không decode/render.
- Với definition: khai model identifier chính xác; với legacy: khai CMD số nguyên của item thực. Geyser v2 dùng type definition hoặc legacy. bedrock_identifier phải riêng, không namespace minecraft. Đừng dùng UUID của pack khác.
- Tạo UUID pack riêng (Python: `python -c "import uuid; print(uuid.uuid4())"`). Module UUID sinh ổn định từ pack UUID; khi cập nhật giữ UUID và tăng version. min_engine_version phải phù hợp bản Bedrock target và quy định nguồn. Không giữ UUID mẫu cho pack sản xuất.
- output-new là thư mục chưa tồn tại. Pack và JSON mapping nằm riêng. Kiểm báo cáo file trước khi cài.

## 5. Đưa lên Geyser
1. Sao lưu pack/mapping hiện tại, chọn server thử. Xác định Geyser chạy trên Paper/Spigot hay proxy Velocity/Bungee, standalone hoặc modded. Dùng config folder của **chính Geyser đang tiếp nhận PE**, không đoán thư mục.
2. Geyser plugin: `plugins/Geyser-<platform>/packs/` và `custom_mappings/`; modded thường `config/Geyser-<platform>/...`; standalone ở gốc. Đưa .mcpack hoặc pack.zip vào packs, JSON vào custom_mappings. Nếu Rainbow có lang, dùng locales/overrides.
3. Kiểm `gameplay.enable-custom-content: true` theo tài liệu bản đang chạy; nếu schema cũ khác, đối chiếu config thật. Không ghi đè pack/mapping cùng identifier.
4. Khởi động lại Geyser/server test, xem log không lỗi pack hoặc mapping. Kết nối PE, chấp nhận resource pack; kiểm 1–2 item dễ nhận biết trước, rồi kiểm bộ đầy đủ. Không xóa cache/pack của người khác. Nếu cần giải quyết cache, dùng pack UUID ổn định, version tăng, reconnect sau update; kiểm log.
5. Chỉ sau khi QA Java/PE đạt và người dùng duyệt mới triển khai production. Hoàn nguyên bằng file sao lưu và restart theo lịch đã chốt.

## 6. Chẩn đoán nhanh
- Java thấy đẹp nhưng PE thấy item vanilla: thiếu mapping hoặc enable-custom-content sai/không tương thích.
- Có item custom nhưng icon hồng/đen/trống: kiểm atlas icon key, filename chữ hoa/thường, PNG, manifest, tải đúng pack.
- Không tải pack: kiểm log, UUID module/header, kích thước, ZIP root manifest, trùng UUID/version và network.
- Item hiển thị trong inventory nhưng mất khi đặt: kiểm ItemDisplay/behavior/geometry, không sửa mapping mò.
- Không tự xóa plugin config gốc để thử; ghi lại item ID, SHA, log, ảnh Java/PE cùng điều kiện.

Báo cáo: nguồn pack, version, số item có spec, số tạo được, lỗi/thiếu, file/hash, kết quả kiểm tĩnh và kết quả Minecraft thực (chưa thử nếu không có client).
