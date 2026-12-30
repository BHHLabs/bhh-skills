# Community v1.6.0

## Thêm 3 skill độc lập
- [BHH Game Asset Studio](../skills/bhh-game-asset-studio/SKILL.md): vẽ asset 2D/2.5D, modular part, khớp/pivot, sprite frame, tileset, UI và VFX. Có helper xuất PNG x1–x4 theo nhóm/ID, thử fixture pixel tự tạo. Không tạo model 3D, không tự tách pose, không hứa engine import.
- [BHH Web QA](../skills/bhh-web-qa/SKILL.md): kiểm browser/PWA, ca tái hiện, responsive. Helper smoke local có screenshot từng viewport; không tương tác với form hay production. Unit test cấu hình chạy được; trình duyệt Chromium ở máy kiểm hiện tại thiếu binary và download trả 403. Thêm CI browser riêng để kiểm thực tế trên fixture tốt/xấu.
- [BHH Cloudflare Deploy](../skills/bhh-cloudflare-deploy/SKILL.md): Pages/Workers Static Assets, không GitHub, preview/domain/API/D1/admin, secret và rollback. Helper preflight đọc metadata tệp; chưa thực hiện deploy thử.

Nguồn tham khảo Agent Skills, Anthropic webapp-testing, Cloudflare skills, SummerEngine sprite-sheet, Scenario game-assets, img2game2d và Agent Skill Pixel Art. Mỗi skill ghi nguồn/giấy phép và phạm vi; BHH tự viết hướng dẫn, helper và fixture, không sao chép tài nguyên/mã nguồn bên ngoài.

## Cải tiến các skill hiện có
Web Studio 1.3.3 phân tuyến rõ hơn sang kiểm web thật và deploy, Image Creator 0.1.0-alpha.2 phân biệt tạo ảnh với bộ asset game/nhận diện. Sửa mục lục README và số phiên bản cũ trang chủ; đồng bộ Community 27 skill, 10 ZIP riêng, Prompt Studio, trang cài đặt và kiểm ZIP. Không sửa giáo dục hoặc kho Pro.

## Rà soát
Trước cập nhật: kiểm cấu trúc 24 Community + 45 phiên bản giáo dục + 2 bổ trợ; 176 unit tests đạt, 5.453 kiểm prompt/config, 48 ca prompt. Skill Doctor không báo lỗi; 8 cảnh báo gồm 7 tệp ngoài bộ loại quét (license, PNG, SVG, mcmeta) và một biểu thức phát hiện lệnh tải/chạy trong chính scanner. Không coi chúng là chứng nhận bảo mật; không tắt quy tắc để có kết quả xanh. Sau cập nhật: 190/190 unit tests, 5.453 kiểm prompt/config và 54 ca prompt, đồng bộ phiên bản card/danh sách cài. Rà 74 SKILL.md, không lỗi tĩnh; 14 cảnh báo do 6 file ngoài bộ loại quét mới và các cảnh báo cũ. Xem toàn bộ check và xem [CI](https://github.com/BHHLabs/bhh-skills/actions/workflows/plugin-metadata.yml). Ca test mô hình AI, thiết bị thật và engine game không được suy ra từ test script.
