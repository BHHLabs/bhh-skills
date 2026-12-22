# BHH Giáo dục v0.1.1

Không cần lập trình hay khóa API để dùng nội dung mẫu. Gói do BHH chuẩn bị, không phải tài liệu do Bộ GD&ĐT phát hành. Phần Luyện nghề là bản Free, không đòi mua công cụ; hạn mức và quyền truy cập ứng dụng AI vẫn do ứng dụng quyết định.

## Tải và mở
1. Tải đúng ZIP theo vai trò của bạn. Trên Windows: chuột phải → Extract All/Giải nén tất cả. Trên điện thoại: dùng ứng dụng Tệp để giải nén.
2. Mở HUONG-DAN.md bằng trình soạn thảo nếu thiết bị không hiện Markdown. Mở CA-THU.txt để lấy câu thử; mở thư mục CHAT để lấy hướng dẫn dạng văn bản. Không cần chạy tệp lệnh nào.

## Cách 1: ChatGPT, Claude hoặc Gemini không cần cài
1. Mở chat mới. Chọn đúng một tệp .txt trong thư mục CHAT và mở nó.
2. Sao chép toàn bộ nội dung tệp đó vào ô chat, thêm yêu cầu ở cuối và gửi. Ví dụ xem CA-THU.txt. Không tải ZIP làm hướng dẫn chat.
3. Kiểm đúng dấu hiệu đầu ra: giáo viên ra đề nhận phần đề và đáp án tách nhau; học sinh học tương tác chỉ nhận một câu mỗi lượt. Điều chỉnh phạm vi nếu kết quả không đúng.
4. Muốn dùng nhiều lần: ChatGPT → tạo Project → Project settings → Project instructions; dán một tệp .txt vào hướng dẫn. Gemini web → Gems → New Gem → đặt tên, dán vào Instructions → Save. Nếu không thấy mục tương ứng, dùng chat thường. Chỉ đưa vào dự án tài liệu đã được phép chia sẻ.
Nguồn: https://help.openai.com/en/articles/10169521-projects-in-chatgpt và https://support.google.com/gemini/answer/15146780 .

## Cách 2: Claude web, cài theo từng skill
1. Mở Claude trên web; trong Settings → Capabilities bật Create and edit files, tên cũ là Code execution and file creation, nếu tài khoản cho phép.
2. Tìm mục Skills trong Plugins; ở giao diện cũ dùng Customize → Skills. Chọn tạo skill và Upload a skill. Chọn ZIP của **một skill** trong thư mục CLAUDE-WEB, không chọn ZIP của cả bộ.
3. Bật skill trong danh sách, mở chat mới và gọi tên skill kèm việc cần làm. Nếu trường/tổ chức khóa tính năng hoặc không thấy nút tải, dùng Cách 1; không đổi quyền tổ chức.
Nguồn: https://support.claude.com/en/articles/12512180-use-skills-in-claude .

## Cách 3: Claude Code, Codex hoặc Antigravity
1. Mở thư mục dự án đã có hoặc tạo một thư mục mới chỉ chứa tài liệu mẫu. Bật hiện phần mở rộng tên tệp trong File Explorer để không tạo nhầm SKILL.md.txt.
2. Chọn thư mục skill muốn cài bên trong skills/ của bộ đã giải nén, rồi chép **nguyên thư mục** vào:
   - Claude Code: thư mục dự án/.claude/skills/ .
   - Codex hoặc Antigravity App: thư mục dự án/.agents/skills/ .
   Ví dụ đường dẫn đúng: .claude/skills/bhh-ra-de/SKILL.md. Không chép nguyên cả bộ thành một thư mục con.
3. Mở lại công cụ tại thư mục dự án. Claude Code và Antigravity App: thử gõ /bhh-ra-de hoặc /bhh-gia-su theo bộ đã chọn. Codex: thử $bhh-ra-de hoặc $bhh-gia-su; cũng có thể yêu cầu dùng skill theo tên.
4. Nếu không thấy skill, kiểm tra dự án đang mở, tên thư mục và đuôi SKILL.md; mở lại phiên. Trong phiên chạy từ xa, đừng giả định ứng dụng nhìn thấy thư mục cục bộ.
Nguồn: https://code.claude.com/docs/en/skills ; https://developers.openai.com/codex/skills ; https://antigravity.google/docs/skills/ .

## Khi dùng cho lớp thật
- Nêu môn, lớp, chủ đề, phạm vi, thời lượng và tên/phiên bản sách đang dùng. Khi cần đối chiếu, cung cấp đúng đoạn nguồn được phép sử dụng; không yêu cầu chép lại nguyên sách hoặc nguyên bộ đề.
- Tham khảo văn bản chương trình 32/2018/TT-BGDĐT và các sửa đổi còn hiệu lực của đúng môn/lớp, trong đó có 17/2025/TT-BGDĐT; không dùng một văn bản cũ làm chứng cứ duy nhất. Khi dùng quy định đánh giá, kiểm văn bản theo cấp học và ngày áp dụng. Ví dụ 89/2026/TT-BGDĐT sửa quy định đánh giá của cả tiểu học lẫn trung học.
- Tham khảo ngân hàng đề theo dạng bài và mức độ, không sao chép câu hoặc ép mọi bài kiểm tra chạy theo mẫu thi tốt nghiệp. Không có dữ liệu những lần trước thì chỉ kiểm trùng trong bộ hiện tại.
- Đọc lại toàn bộ trước khi phát. Không đưa tên thật, điểm cá nhân hoặc tài liệu mật của lớp vào chat thử.
Nguồn chính thức: https://vanban.chinhphu.vn/?docid=215347&pageid=27160 ; https://vanban.chinhphu.vn/?classid=0&docid=220070&pageid=27160 ; https://vqa.moet.gov.vn/vi/news/tin-tuc-su-kien/de-thi-tham-khao-ky-thi-tot-nghiep-thpt-tu-nam-2025-159.html ; https://test.nxbgd.vn/bai-viet/nha-xuat-ban-giao-duc-viet-nam-thong-bao-ve-viec-su-dung-sach-giao-khoa-nam-hoc-2026-2027 .


## Ra đề mới mà không lặp đề cũ
1. Mở SO-CAU-MAU.csv trong Excel hoặc trình soạn thảo. Hai dòng chỉ là ví dụ, hãy thay bằng câu của mình. Chỉ giữ mô tả, không điền tên học sinh.
2. Gửi sổ cùng đề bài mới, hoặc dán những dòng đúng môn/lớp. Nhắn: “Dùng bhh-ra-de, tạo 4 câu theo chủ đề này. So với sổ cũ và xuất các dòng mới riêng. Không coi đổi từ ngữ là câu mới.”
3. Đọc phần đối chiếu, xem lại các câu bị đánh dấu, rồi ghép dòng mới vào sổ. Khi không gửi sổ, chỉ kiểm trùng trong đề đang tạo. Nếu cần luyện lại câu cũ, nói rõ đó là câu ôn có chủ đích.
