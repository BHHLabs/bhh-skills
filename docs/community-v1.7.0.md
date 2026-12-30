# Community v1.7.0

Nâng [BHH Minecraft Pack Bridge v1.1.0](../skills/bhh-minecraft-pack-bridge/SKILL.md), [ZIP tải riêng](../downloads/bhh-minecraft-pack-bridge-v1.1.0.zip). Giữ 27 skill Community, các gói giáo dục và kho Pro không đổi.

- Pipeline nhận link ZIP HTTPS trực tiếp có quyền hoặc file local, tự audit. Tải giới hạn 128 MiB / 60 giây, TLS + IP public đã kiểm, không redirect/proxy/login/TeraBox.
- Với spec exact đã xác minh, tự xuất pack.mcpack và mapping Geyser v2, kiểm static. Nếu thiếu, lập bản nháp có nguồn definition/model/PNG và trường base/ID null, không bịa.
- Không chuyển 3D, furniture, audio, UI, behavior tự động; chưa nghiệm thu trong Minecraft thật. Mở Prompt Studio để tạo yêu cầu có link public hoặc tệp đính kèm; không đưa token/query bí mật vào prompt.
