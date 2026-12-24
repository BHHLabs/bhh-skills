# Multi-agent installation / Cài đặt đa AI Agent

BHH Skills Community gồm 22 kỹ năng miễn phí theo giấy phép MIT. Chọn cách cài tương ứng với ứng dụng AI của bạn; thư viện không yêu cầu đăng ký dịch vụ trả phí. / BHH Skills Community includes 22 free MIT-licensed skills. Choose the installation instructions for your AI application. No paid service subscription is required by the library.

## Antigravity (App, CLI, IDE)

From a terminal with the current Antigravity CLI installed / Từ terminal có Antigravity CLI:

```sh
agy plugin install https://github.com/BHHLabs/bhh-skills
agy plugin list
```

For local inspection first / Kiểm tra bản local trước:

```sh
git clone https://github.com/BHHLabs/bhh-skills.git
agy plugin validate --strict ./bhh-skills
agy plugin install ./bhh-skills
```

The App and IDE also discover local plugin folders in a workspace's `.agents/plugins/` or `~/.gemini/config/plugins/`. In the App check Customizations → Installed; in CLI use /skills. / App và IDE cũng hỗ trợ thư mục plugin local ở các vị trí trên; kiểm tra Customizations → Installed hoặc /skills. [Official docs](https://antigravity.google/docs/plugins/).

## Claude Code

In an interactive Claude Code session / Trong phiên Claude Code:

```text
/plugin marketplace add BHHLabs/bhh-skills
/plugin install bhh-skills-community@bhh-labs
```

Restart or reload plugins as prompted. Check /plugin and /skills where available. To refresh use /plugin marketplace update bhh-labs, then the plugin's update command. / Khởi động lại hoặc nạp lại plugin theo hướng dẫn; kiểm tra plugin và skill. [Official docs](https://code.claude.com/docs/en/plugin-marketplaces).

## Codex / ChatGPT desktop

In a terminal with a recent Codex CLI / Terminal có Codex CLI phiên bản hỗ trợ plugin:

```sh
codex plugin marketplace add BHHLabs/bhh-skills
codex plugin marketplace list
```

Open the Plugins Directory in the ChatGPT desktop app, select the BHH Labs source and install BHH Skills Community. Restart if needed. / Mở Plugins Directory trên ứng dụng ChatGPT desktop, chọn nguồn BHH Labs và cài BHH Skills Community. Khởi động lại nếu cần. [Official docs](https://developers.openai.com/plugins/build/plugins).

## Other AI agents / AI Agent khác

If your agent supports the Agent Skills standard, use the skills CLI with Node.js/npm installed:

```sh
npx skills add BHHLabs/bhh-skills
```

Review the listed skills, select the intended agent(s) and approve installation. This third-party CLI requires network access; review its source before running. You can also clone the repo and copy complete skill folders to the host's documented project-level skill location. Avoid duplicate installs. / Chọn skill và AI Agent cần cài, xem nguồn trước khi chạy CLI bên thứ ba; hoặc clone và sao chép thư mục skill đầy đủ theo tài liệu nền tảng. [Skills CLI](https://skills.sh/docs).

For agents without native skills, provide the relevant SKILL.md and allowed supporting files as instructions, not a native plugin. / Với AI không hỗ trợ skill, cung cấp SKILL.md và tài liệu được phép như hướng dẫn, không gọi đó là cài plugin.

## Windows / Linux / macOS

Commands above use the same syntax in PowerShell and Unix shells when the host CLI is installed. Python tools require Python 3.10+; check dependencies in each skill. Some media tools require FFmpeg or other packages. No automatic installation of external dependencies or credentials is performed by these manifests. / Lệnh dùng chung trên ba hệ điều hành nếu CLI tương ứng đã cài; kiểm tra Python và phụ thuộc từng skill. Không tự cấp quyền hoặc cài phụ thuộc ngoài.

## Verification / Xác minh

The repository checks manifest identity, JSON syntax, marketplace source and catalog coverage. This is static validation, not an actual install in Antigravity, Claude Code, Codex, Cursor or another host. Native installs must be tested by users on their environment. Custom repository marketplaces are not official curated public directory listings. / Kiểm tra tĩnh manifest, nguồn và danh mục; chưa chứng nhận cài đặt thật trên các AI Agent. Marketplace từ GitHub không phải listing chính thức đã được xét duyệt.
