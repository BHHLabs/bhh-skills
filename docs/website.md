# BHH Skills website / Website thư viện

Static HTML/CSS/JavaScript, no server or paid hosting. / Website tĩnh, không cần VPS hoặc hosting trả phí.

## Publish / Xuất bản

1. Open https://github.com/BHHLabs/bhh-skills/settings/pages
2. Build and deployment → Deploy from a branch.
3. Select main and /docs, then Save.
4. After deployment succeeds, open https://bhhlabs.github.io/bhh-skills/.

The owner must enable Pages if not enabled. / Chủ kho cần bật Pages nếu chưa bật.

## Maintenance / Bảo trì

The 22 public skill cards are a snapshot of skills-catalog.json; update both together. Search, language, theme and clipboard controls run locally in the browser. No Pro files, external analytics, payment processing or automatic installations. / Cập nhật danh mục và card đồng thời. Các chức năng chạy cục bộ trên trình duyệt; không chứa mã Pro, theo dõi, xử lý thanh toán hay tự cài.

Native AI Agent installs and rendered browser behavior require separate verification. / Chưa kiểm thử trực tiếp toàn bộ AI Agent hoặc giao diện trình duyệt.


## Multi-page navigation

The home page links to education.html, subject-guide.html, skills.html, install.html and support.html. Old home fragment links redirect to the corresponding page. Links with ?level=... preserve the chosen education stage. The home page does not load subject-guide.js; only the subject page loads it. The shared script checks whether each page's controls exist.
