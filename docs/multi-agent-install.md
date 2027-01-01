# Hướng dẫn cài BHH Skills · 31/12/2026

[Trang hướng dẫn tương tác](https://bhhlabs.github.io/bhh-skills/install.html) · [Kho 28 skill](https://bhhlabs.github.io/bhh-skills/skills.html) · [Prompt Studio](https://bhhlabs.github.io/bhh-skills/prompt-studio.html)

28 skill Community theo MIT. Gói giáo dục là gói riêng theo cấp học/vai trò. Không cần API của BHH hoặc mua dịch vụ để đọc hướng dẫn. Khả năng cài trực tiếp phụ thuộc phiên bản ứng dụng, tài khoản và quyền workspace.

## 1. Chuẩn bị một skill

- Chọn đúng tên trong kho. Tải ZIP riêng nếu có; nếu chưa có, tải [mã nguồn](https://github.com/BHHLabs/bhh-skills/archive/refs/heads/main.zip), giải nén, mở thư mục `skills/` và chọn thư mục của **một** skill. Đọc SKILL.md, scripts, references, assets trước khi cài.
- Với upload ZIP, nén thư mục skill đúng tên, kiểm bên trong có SKILL.md trực tiếp, không nén lồng hoặc dùng toàn repo làm một skill. Cài thư mục local thì giải nén trước.
- Ví dụ: thư mục `bhh-logo-design-community/SKILL.md` và các tài nguyên của nó.
- Với giáo dục, tải đúng cấp học/vai trò từ [trang giáo dục](https://bhhlabs.github.io/bhh-skills/education.html), không cài nhiều phiên bản cùng tên vào cùng vị trí.

## 2. ChatGPT (Web/desktop)

Chức năng Skills hiện dành cho tài khoản đủ điều kiện và workspace đã cấp quyền. Mở Plugins trong sidebar, vào Skills (một số giao diện có mục Skills riêng). Chọn Add → Upload from your computer, chọn ZIP một skill, đọc cảnh báo quét và xác nhận cài nếu phù hợp. Kiểm Installed, mở chat mới, gõ @ và chọn skill theo tên. Nếu không thấy Upload hoặc Skills, không tự nâng gói: kiểm quyền workspace hoặc dùng SKILL.md thủ công.

[OpenAI Help: Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## 3. Codex (CLI, desktop, IDE)

**Chỉ một skill:** kiểm Codex CLI đã cài (`codex --version`). Sao chép thư mục skill vào `<dự án>/.agents/skills/<tên-skill>/SKILL.md` (giữ tài nguyên); mở Codex lại trong dự án; `/skills` hoặc `$` rồi chọn tên.

**Cả plugin Community:** chạy trong terminal đã có Codex CLI, không dán vào chat:

```sh
codex plugin marketplace add BHHLabs/bhh-skills
codex plugin marketplace list
```

Mở Plugins Directory trong ứng dụng desktop/Codex hỗ trợ marketplace, chọn BHH Labs → BHH Skills Community và cài. Nếu không thấy, kiểm phiên bản và marketplace list, hoặc dùng thư mục local. Trong CLI gọi `$bhh-logo-design-community` nếu skill hiện. Không cài trùng bằng cả hai cách.

[Codex Skills](https://developers.openai.com/codex/skills) · [Plugin marketplace](https://developers.openai.com/plugins/build/plugins)

## 4. Claude Web/Desktop

Bật Create and edit files / Code execution and file creation trong Settings → Capabilities nếu hỗ trợ. Team/Enterprise có thể yêu cầu owner bật Skills. Mở Plugins → Add → Upload plugin, chọn ZIP một skill. Nếu vẫn có Customize, vào Customize → Skills → + Create skill → Upload a skill. Xem kết quả kiểm tra, bật skill; yêu cầu đúng tên trong chat mới. Nếu lỗi, kiểm tên thư mục, SKILL.md, dung lượng và quyền.

[Claude Help](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

## 5. Claude Code

Kiểm `claude --version`, mở CLI bằng `claude`. Trong phiên tương tác:

```text
/plugin marketplace add BHHLabs/bhh-skills
/plugin install bhh-skills-community@bhh-labs
```

Kiểm `/plugin` → Installed. Reload/restart khi được yêu cầu. Cập nhật danh mục bằng `/plugin marketplace update bhh-labs`, sau đó cập nhật plugin qua giao diện. Cài riêng: đặt cả thư mục tại `.claude/skills/<tên-skill>/SKILL.md` trong dự án hoặc `~/.claude/skills/` cho cá nhân. Gọi `/tên-skill` cho skill thư mục local; plugin dùng tên lệnh hiển thị theo namespace.

[Marketplace Claude Code](https://code.claude.com/docs/en/plugin-marketplaces) · [Skills](https://code.claude.com/docs/en/skills)

## 6. Gemini Apps

Gem là bộ hướng dẫn tùy chỉnh, **không phải plugin thực thi scripts**. Mở Gemini Web → Settings → Gems / Gem manager → tạo Gem; đặt tên, dán hướng dẫn SKILL.md và tài liệu được phép nếu có. Preview câu hỏi mẫu rồi Save. Không có Gems thì dán SKILL.md vào chat mới.

[Google Gemini Apps Help](https://support.google.com/gemini/answer/15146780)

## 7. Gemini CLI

Kiểm `gemini --version`. Tải và giải nén một thư mục skill. Tại thư mục dự án, dùng đường dẫn đúng (ví dụ khi kho clone nằm bên trong dự án):

```sh
gemini skills install ./bhh-skills/skills/bhh-logo-design-community --scope workspace
```

Hoặc đặt thư mục đầy đủ tại `.gemini/skills/<tên-skill>/SKILL.md`, hoặc alias `.agents/skills`. Trong phiên Gemini:

```text
/skills reload
/skills list
```

Yêu cầu dùng đúng tên và xem xác nhận kích hoạt. CLI cài skill theo user mặc định, chọn workspace nếu chỉ dùng cho dự án. Gỡ bản CLI-managed bằng `gemini skills uninstall <name>` sau khi xác định đúng phạm vi.

[Gemini CLI Agent Skills](https://geminicli.com/docs/cli/using-agent-skills/)

## 8. Antigravity (App, IDE, CLI)

Cài CLI chính thức, đăng nhập. Terminal:

```sh
agy --version
agy plugin install https://github.com/BHHLabs/bhh-skills
agy plugin list
```

Kiểm tra mã local trước nếu cần:

```sh
git clone https://github.com/BHHLabs/bhh-skills.git
agy plugin validate --strict ./bhh-skills
agy plugin install ./bhh-skills
```

Kiểm Customizations → Installed hoặc `/plugin` trong CLI tương tác, bật plugin đúng. Gọi command của skill theo danh sách hiển thị. Tắt/gỡ từ Installed. Đây là nguồn GitHub tùy chỉnh, không phải listing được Google duyệt.

[Antigravity Plugins](https://antigravity.google/docs/plugins/)

## 9. Agent Skills CLI / dùng thủ công

CLI mã nguồn mở bên thứ ba cần Node.js/npm và mạng. Kiểm `node --version`, `npm --version`, đọc mã CLI trước khi chạy.

```sh
npx skills add BHHLabs/bhh-skills --skill bhh-logo-design-community
```

Thay tên skill theo mục lựa chọn trên trang. Nếu flag không được hỗ trợ, dùng `npx skills add BHHLabs/bhh-skills` và tự chọn skill cùng agent đích; tránh cài trùng giáo dục. Không tự duyệt quyền. CLI có telemetry mặc định; tùy chọn tắt trên PowerShell `$env:DISABLE_TELEMETRY="1"`, Linux/macOS `export DISABLE_TELEMETRY=1`.

[Skills CLI docs](https://www.skills.sh/docs/cli)

Không hỗ trợ cài skill? Cung cấp SKILL.md và tài liệu được phép trong chat mới, sau đó gửi prompt từ Prompt Studio. Không tự nhận đã chạy scripts hoặc nhớ skill ở phiên khác.

## Dựng hoạt hình 2D bằng mã

[BHH Hoạt Hình 2D/2.5D Việt: cài và lệnh chạy thử Windows/Linux/macOS](../skills/bhh-hoat-hinh-2d-viet/README.md). Cần Python, Pillow và FFmpeg riêng; có thể cài VieNeu-TTS offline tùy chọn, không cần API trả phí.

## 10. Xác minh, cập nhật và lỗi

- Lệnh terminal khác lệnh gõ trong phiên AI; kiểm CLI, PATH, phiên bản và phiên đăng nhập.
- Không nhận ZIP: nén đúng folder, kiểm SKILL.md, tên metadata, size, quyền và quét an toàn; không lách Blocked.
- Kiểm danh sách skill và thử ca nhỏ, xác minh kết quả. Khi cập nhật, đọc changelog và thay đúng skill; tránh ghi đè dữ liệu dự án. Tắt/gỡ đúng plugin hoặc thư mục đã tự cài.
- Công cụ Python có thể yêu cầu Python 3.10+; các tác vụ media tùy renderer/phụ thuộc đã xem xét. Không tự đăng ký dịch vụ trả phí.
- Các hướng dẫn được kiểm qua tài liệu chính thức ngày 31/12/2026; metadata, file và link đã được kiểm. Chưa nghiệm thu cài native trên tất cả nền tảng/tài khoản. Các marketplace từ GitHub là nguồn tùy chỉnh, không phải listing công khai đã được xét duyệt.

## English summary

Use the interactive [installation guide](https://bhhlabs.github.io/bhh-skills/install.html) and switch to English. Choose a single skill ZIP for ChatGPT/Claude (where enabled), a project skill directory for Codex/Claude Code/Gemini CLI, or the documented Community marketplace for supported Codex/Claude Code/Antigravity clients. Gemini Gems and manual SKILL.md prompts store instructions only, not script execution. Always inspect files and permissions, avoid duplicate installations, verify with a small task, and keep Education packs separate.
