# Nguồn và phiên bản

Đối chiếu ngày 31/12/2026, ưu tiên tài liệu chính thức của các dự án.
- [Geyser: pack Bedrock](https://geysermc.org/wiki/geyser/packs/).
- [Custom items v2, legacy, bedrock options, texture atlas](https://geysermc.org/wiki/geyser/custom-items/). Schema v1 đã deprecated ở Geyser API 2.9.3 build 1062+, cần xác minh bản server thật.
- [Custom content và enable-custom-content](https://geysermc.org/wiki/geyser/custom-content/).
- [Rainbow](https://geysermc.org/wiki/other/rainbow/): bản hiện trong tài liệu dùng Java client 26.2 + Fabric; luôn đối chiếu bản tải và tương thích server trước khi dùng.
- [Thunder](https://geysermc.org/wiki/other/thunder/), [PackConverter](https://github.com/GeyserMC/PackConverter): chỉ dùng cho phạm vi hỗ trợ; PackConverter không tạo mapping custom tự động.
- [Minecraft Java 1.21.4: item model definitions](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4) · definition trong assets/namespace/items/path.json xác định item_model, không tự cho biết base item vật phẩm thực. Mapping Geyser phải có cả hai.
- [Python HTTPSConnection](https://docs.python.org/3/library/http.client.html#http.client.HTTPSConnection), [ipaddress](https://docs.python.org/3/library/ipaddress.html) – tải local có TLS/giới hạn và địa chỉ public, không theo redirect.
- [Minecraft Creator: resource pack manifest](https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack), [pack contents](https://learn.microsoft.com/en-us/minecraft/creator/documents/comprehensivepackcontents).

Công cụ BHH tự viết, không sao chép mã của upstream hay tài nguyên Minecraft/plugin có bản quyền. Không tuyên bố đại diện hoặc được Geyser/Mojang chứng nhận. Hỗ trợ cục bộ không cần khóa API; công cụ ngoài và bản game có điều kiện riêng.
