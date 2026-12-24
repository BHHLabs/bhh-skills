# Cài và thử bộ skill BHH Giáo dục

Mở ZIP đúng cấp học và vai trò, giải nén một lần, rồi chọn **một skill**. Các phiên bản cùng tên dùng cho từng cấp học; không cài nhiều bản trùng tên cùng một lúc. Nếu đã cài bản cũ, sao lưu rồi thay bằng thư mục phù hợp. Bài này dùng `bhh-cham-va-phan-hoi` làm ví dụ. Nếu dùng bộ Học sinh/Sinh viên, thay bằng `bhh-gia-su`. Bài thử chấm điểm chỉ dành cho bộ Giáo viên/Giảng viên; bộ người học thử một câu cùng môn/lớp, yêu cầu gợi ý trước khi giải. Không dùng tên, ảnh, điểm hay bài thật của học sinh khi thử. Không đưa cả ZIP của một bộ vào nơi chỉ nhận một skill.

| Anh/chị đang dùng | Chọn cách này |
| --- | --- |
| Chỉ muốn thử một lần | Mở chat mới, dán một tệp trong thư mục CHAT và giao việc. Không lưu thành skill. |
| Gemini có mục Skills | Tạo và lưu từ chat hoặc nhập tệp trên web. |
| ChatGPT có mục Skills | Cài một skill rồi chọn qua @ nếu ô chat có hỗ trợ. |
| Claude web | Tạo trong chat rồi lưu nếu có bước đó, hoặc tải ZIP của một skill. |
| Claude Code, Codex, Antigravity | Chép nguyên thư mục của một skill vào dự án thử. |

## Gemini: tạo từ chat và lưu
1. Mở chat mới, nhắn “Tạo một kỹ năng mới từ nội dung mình sắp gửi.”
2. Mở `skills/bhh-cham-va-phan-hoi/SKILL.md`, sao chép nguyên tệp từ dòng `---` đầu đến dòng cuối. Dán vào chat, yêu cầu lưu vào Skills và gửi.
3. Kiểm tra tên trong **Menu → Tùy chỉnh → Skills**. Mở chat khác, yêu cầu dùng skill đó. Nếu chưa thấy trong danh sách, đừng coi là đã lưu. Nếu tài khoản chưa có Skills thì dùng chat thường, và cần dán lại khi đổi chat.
[Google: tạo và quản lý Skills](https://support.google.com/gemini/answer/17094296) · 

## ChatGPT: tạo hoặc cài một skill, không cần Plugin Creator
1. Trên tài khoản có hỗ trợ, mở **Plugins → Skills → Add**. Có thể chọn **Create with chat** hoặc hỏi trực tiếp trong chat: “Tạo skill theo nội dung dưới đây.” Dán nguyên `SKILL.md`, xem bản tạo và chọn cài khi ChatGPT hỏi.
2. Mở chat mới, gõ `@` và chọn **skill đã cài** nếu danh sách có hiện. Hoặc nêu tên skill trong yêu cầu. Kiểm tra trong mục **Skills → Installed** trước nếu không thấy.
3. Nếu tài khoản không có Skills, dán một tệp `.txt` trong **CHAT** rồi giao việc; muốn dùng lâu dài trong một Project riêng, có thể dán nội dung vào **Project instructions**.
4. `@Plugin Creator` là cách làm **plugin**, thí dụ gom các skill Giáo viên thành một gói. Không cần gọi công cụ đó để dùng riêng một skill. Plugin chưa được tạo hay cài chỉ vì đã tải ZIP này về.
[OpenAI: Skills trong ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) · [Cách chọn skill với @](https://learn.chatgpt.com/docs/build-skills) · [Projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt).

## Claude web: tạo thử trong chat hoặc nhập ZIP
1. Bật **Settings → Capabilities → Create and edit files** (tên cũ: **Code execution and file creation**) nếu tài khoản cho phép.
2. Theo cách thử trong chat: mở chat mới, nhắn “Tạo một kỹ năng từ nội dung mình sắp gửi”, rồi dán nguyên `SKILL.md`. Nếu Claude đưa bước tạo/lưu, làm theo và kiểm tên trong **Skills**. Chỉ thấy Claude trả nội dung hoặc gửi một file chưa có nghĩa là skill đã được cài.
3. Nếu chưa thấy skill, dùng đường tải tệp trong tài liệu Anthropic: mở **Plugins** (giao diện cũ có thể là **Customize → Skills**), chọn tạo hoặc tải skill rồi chọn **CLAUDE-WEB/bhh-cham-va-phan-hoi.zip**. Bật skill, mở chat mới và gọi bằng tên.
4. Nếu mục Skills bị khóa bởi trường hoặc đơn vị, dùng nội dung trong thư mục **CHAT**, không cần đổi quyền tổ chức.
[Anthropic: bật, nhập và quản lý skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Dùng trên máy tính: Claude Code, Codex, Antigravity
Điều kiện: ứng dụng đã mở được và tài khoản còn quyền dùng. Anh/chị mới dùng Codex có thể bắt đầu bằng thư mục trống tên `Thu-Skill-BHH`; không cần tạo GitHub repo. Mở thư mục trên máy, tạo thư mục ẩn theo bảng, chép nguyên thư mục `bhh-cham-va-phan-hoi` từ `skills` của bộ đã giải nén vào đúng chỗ. Đừng chép riêng ZIP hoặc để tên nhầm thành `SKILL.md.txt`.

| Ứng dụng | Đường dẫn tính từ thư mục thử | Cách chọn |
| --- | --- | --- |
| Claude Code | `.claude/skills/bhh-cham-va-phan-hoi/SKILL.md` | Gõ `/bhh-cham-va-phan-hoi`. |
| Codex | `.agents/skills/bhh-cham-va-phan-hoi/SKILL.md` | Dùng `$bhh-cham-va-phan-hoi` trong CLI/IDE hoặc mở danh sách `/skills` nếu có. |
| Antigravity App | `.agents/skills/bhh-cham-va-phan-hoi/SKILL.md` | Gõ `/bhh-cham-va-phan-hoi`. |

Mở phiên tại đúng thư mục thử. Gửi: “Dùng skill bhh-cham-va-phan-hoi. Chấm thử ‘5% của 200 là 5’. Tiêu chí: 1 điểm cách tính, 1 điểm kết quả. Chỉ trả lời trong chat, không sửa tệp.” Dấu hiệu đúng: có lý do theo từng tiêu chí, tổng không vượt 2, và một bước sửa cụ thể. Nếu không nhận, kiểm đường dẫn rồi mở lại phiên. Để gỡ, chuyển **thư mục skill đã chép trong thư mục thử** ra ngoài thư mục skills rồi mở phiên mới. Phiên chạy từ xa không mặc nhiên thấy file trên máy cá nhân.
[Claude Code](https://code.claude.com/docs/en/skills) · [Codex](https://learn.chatgpt.com/docs/build-skills) · [Antigravity](https://antigravity.google/docs/skills/).

**Phạm vi kiểm chứng:** Các bước trên đối chiếu theo tài liệu chính thức; cách tạo Claude từ chat được ghi là đường thử, còn đường tải ZIP có tài liệu. Điều kiện tài khoản, tên mục và hạn mức có thể khác. Chưa cài và thử đủ cả sáu ứng dụng bằng một tài khoản thực tế.

## Mỗi lần sử dụng
Nêu cấp học/lớp hoặc ngành và học phần, môn/chủ đề, mục tiêu, đầu ra và nguồn nếu có. Nếu nền tảng không có Skills, chỉ dùng từng tệp CHAT; đừng gửi cả bộ. Không mặc định mọi AI đều lưu kỹ năng.
