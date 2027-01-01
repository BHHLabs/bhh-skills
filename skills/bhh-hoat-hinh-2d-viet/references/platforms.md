# Dùng hai skill trên nhiều nền tảng AI

Hai skill sử dụng định dạng Agent Skills mở: mỗi thư mục riêng có SKILL.md, references, scripts và assets. Skill là hướng dẫn và công cụ cục bộ, không tự cấp quyền đọc Internet hoặc thực thi. Nền tảng có hỗ trợ agent skills vẫn cần môi trường thực sự có Python, FFmpeg, font, công cụ ảnh và TTS tùy chọn.

## Chọn cách sử dụng

| Nền tảng | Cách dùng | Kiểm tra |
| --- | --- | --- |
| Codex CLI/App | Giải nén hai thư mục vào .agents/skills/ của dự án, hoặc dùng bộ cài Universal. | Gọi `$bhh-hoat-hinh-2d-viet` và yêu cầu dùng Image Creator; đọc SKILL.md. |
| Claude Code | Đặt hai thư mục vào .claude/skills/ của dự án. | Gọi /bhh-hoat-hinh-2d-viet; kiểm công cụ thực thi và quyền. |
| Gemini CLI | Đặt vào .gemini/skills/ hoặc .agents/skills/ (alias tương thích). | /skills list; chấp thuận kích hoạt, kiểm lệnh shell thật. |
| Claude web/Cowork | Nếu có tính năng custom skill, tải **từng ZIP riêng**; không tải ZIP Universal như một skill. | Bật quyền tạo tệp/code nếu được cấp; không mặc định model đã có. |
| ChatGPT/AI web khác | Nếu hỗ trợ upload skill, sử dụng ZIP riêng theo giao diện thực tế; nếu không, tải TXT gộp hai skill và đính kèm ZIP/các file khi có môi trường chạy. | Phân biệt đã đọc hướng dẫn, đã cài skill, đã chạy script và đã render. |
| Gemini Apps/Gem | Tạo Gem trên web, thêm TXT gộp làm hướng dẫn/tệp kiến thức. Khi gửi yêu cầu đính kèm asset, ZIP nếu môi trường có thể giải nén và chạy. | Gem không tự có Python, FFmpeg hay TTS offline; không hứa chạy mã nếu chưa kiểm. |

## Gemini trên web/điện thoại: thiết lập bằng TXT trong chat mới

1. Mở Gemini, tạo **cuộc trò chuyện mới**.
2. Đính kèm file `BHH-Hai-Skill.txt` (trên website tên `bhh-animation-skills.txt`).
3. Gửi cùng câu lệnh sau:

> Hãy đọc toàn bộ file TXT đính kèm và tạo/thiết lập hai skill bhh-hoat-hinh-2d-viet và bhh-image-creator làm quy trình cho cuộc trò chuyện này. Xác nhận tên, phiên bản, các quy tắc đã đọc và những phần có thể thực hiện. Nếu chỉ có TXT, không nói đã cài hoặc chạy mã renderer; báo rõ script/ZIP còn thiếu. Chờ tôi gửi chủ đề.

4. Khi Gemini xác nhận cả hai quy trình, gửi prompt clip khoa học bên dưới và thay chủ đề. Dùng cùng cuộc trò chuyện để giữ ngữ cảnh. Muốn dùng lại ở chat khác, đính kèm TXT lại hoặc tạo Gem riêng nếu giao diện hỗ trợ.
5. TXT là hướng dẫn, không phải cài đặt skill thực thi trên hệ thống. Muốn tạo MP4 hoặc tách sprite thực tế, cung cấp ZIP và kiểm tra môi trường có thể chạy mã.

## Preflight không tải mạng

Trong thư mục skill hoạt hình, chạy `python scripts/preflight.py` (Windows: `py -3`). Script chỉ kiểm tra phiên bản Python, các package đã cài, FFmpeg/FFprobe và font có sẵn; không tải model, không gọi API. Nếu có quyền chạy, kiểm tra `python scripts/render.py assets/mau-art.json --validate`, rồi render mẫu. Cài thêm requirements theo README chỉ khi cần và được phép. Không tự thay engine bởi dịch vụ trả phí.

## Chuẩn báo cáo khi bị giới hạn

- Đọc đủ nguồn và chạy đúng script: ghi tên/version, lệnh thực, file và kiểm thử.
- Chỉ đọc TXT: nói dùng quy trình BHH, **không** nói đã cài hay chạy renderer của BHH. Nếu tự triển khai pipeline khác, nêu rõ.
- Không đọc được link: yêu cầu TXT và hai ZIP. Không bắt người dùng dán lại mọi thứ khi đã nhận tệp.
- Không có môi trường render: giao kế hoạch/asset có thực, nêu blocker. Không bịa MP4, không hứa mọi AI hỗ trợ tạo ảnh hoặc âm thanh.
- Nếu người dùng muốn không mất phí, không gọi dịch vụ ngoài chưa xác nhận giá; TTS cục bộ cần cache model lần đầu được phép.

## Tài liệu chính thức

- [Agent Skills](https://agentskills.io/home)
- [Codex kỹ năng và kiểm thử](https://developers.openai.com/blog/eval-skills)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude custom skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- [Gemini CLI Agent Skills](https://geminicli.com/docs/cli/skills/)
- [Gemini Gems](https://support.google.com/gemini/answer/15146780?co=GENIE.Platform%3DDesktop&hl=en)

Đây là đường dẫn/cách cài theo tài liệu nền tảng, không phải kết quả nghiệm thu cài trên mọi tài khoản hay thiết bị.

## Mẫu prompt Gemini sau khi cài skill

Dùng phối hợp bhh-image-creator và bhh-hoat-hinh-2d-viet để làm clip khoa học dọc 9:16 (30-45 giây, 24fps, 720x1280).
Chủ đề: [ĐIỀN CHỦ ĐỀ KHOA HỌC, vd: Tại sao bầu trời có màu xanh / Hiệu ứng Doppler / Cách pin hoạt động].
Chế độ: Kịch bản + bộ prompt ảnh đồng nhất + JSON timeline (có dialogue cho TTS tiếng Việt offline và cues <= 150 ký tự).
Nhân vật: 1-2 nhân vật hoạt hình 2D/2.5D nhất quán (khóa màu áo/tóc/da, có sprite idle/talk).
Bối cảnh: Ưu tiên không gian đời sống Việt Nam hoặc lớp học/bàn thí nghiệm gần gũi, dễ hiểu từ giây đầu.
Hiển thị bắt buộc: Không số cảnh (01/06, Bước 1...), không huy hiệu góc màn hình, không thanh tiến trình; chỉ tiêu đề mở đầu 2-3 giây đầu và phụ đề tiếng Việt sạch ở dưới.
Lưu ý: Không tạo video người thật, không clone giọng, không tự tải nhạc bản quyền. Nếu thiếu bộ script/ZIP thì ghi rõ phần đã hoàn tất.
