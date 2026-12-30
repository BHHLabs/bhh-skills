# Pipeline nhóm asset

| Nhóm | Cần chốt trước | Nghiệm thu |
|---|---|---|
| Nhân vật/NPC/quái/boss | Dáng, hướng, lớp áo/tóc/tay/chân hoặc nguyên người, vị trí pivot, bảng màu, palette skin | Một pose lắp thử, khớp đường viền và không lệch mắt/tay/chân; mẫu nam/nữ có cùng hợp đồng loader |
| Frame | Tư thế, thời gian từng frame, loop, frame event, mặt nhìn, điểm chân | Xem playback ở tốc độ thật, không giật do căn tâm; giữ canvas hoặc bù trim offset |
| Vũ khí/vật phẩm | ID, loại, độ hiếm, hướng cầm, icon và ảnh cầm riêng | Rõ ở kích thước nhỏ, cùng tay nắm; không ghép effect vĩnh viễn vào icon |
| VFX kỹ năng | Thứ tự charge, phát, di chuyển, va chạm, kết thúc; additive nếu engine phù hợp | Nền alpha, độ sáng, anchor và hướng; không hiệu ứng nối sang ô khác |
| Tileset/map | Grid/world scale, loại camera, mặt đất, cạnh/góc, vật cản, props | Lắp mẫu 3×3 để thấy seams; tách collision và decor; chỉ báo gameplay dễ đọc |
| Background | Lớp xa/trung/cận, tile lặp hay không, tốc độ parallax | Không khe khi scroll, tương phản đủ với nhân vật |
| UI HUD | Trạng thái normal/hover/pressed/disabled/selected, 9-slice nếu cần, font và vùng chạm | Text thật trong engine, không dính chữ vào ảnh nếu dùng đa ngôn ngữ, đọc rõ trên mobile |

## Khung nhân vật tách lớp cho game ngang
Ví dụ contract đề xuất: layer tóc sau → đầu → thân/áo → tay → tóc trước → trang bị/VFX; thứ tự thật phụ thuộc pose (tay sau và chân cần layer riêng). Giữ pivot theo khớp và offset tương đối, không buộc mọi game theo thứ tự này. Nếu dự án dùng 6×6 với 35 mảnh và ô cuối trống, xác nhận manifest từng ô, không cắt lưới theo suy đoán khi hình tràn ô.

## Tham khảo khi biên soạn (31/12/2026)
- [SummerEngine sprite-sheet (MIT)](https://github.com/SummerEngine/summer/blob/main/library/skills/sprite-sheet/SKILL.md): kiểm consistency và đăng ký frame.
- [Scenario game-assets (MIT)](https://github.com/scenario-labs/skills/blob/main/skills/scenario-game-assets/SKILL.md): phân nhóm sprite, prop, tiles và UI; hệ công cụ riêng không được tích hợp mặc định.
- [img2game2d (Apache-2.0)](https://github.com/MrFaraidun/img2game2d/blob/main/SKILL.md): phân biệt frame animation, rig, atlas và engine import.
- [Agent Skill Pixel Art (MIT)](https://github.com/ervareza/agent-skill-pixel-art/blob/v4.3.0/skills/pixel-art/SKILL.md): grid/palette và filtering.
BHH viết quy trình, code và fixture riêng; không lấy hình, mã hoặc model từ các repo trên. Kiểm license riêng của mọi asset sử dụng.
