# Chọn cách triển khai Cloudflare

## Tĩnh, không cần GitHub
- Với dự án mới, đọc [Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/) và Direct Upload hiện hành; nếu chỉ cần kéo thả tệp build vào Pages hiện có, theo [Pages Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/). Pages dashboard nhận thư mục hoặc ZIP; CLI Pages nhận thư mục. Kiểm chính xác provider và giới hạn trước khi thao tác.
- Kiểm index.html ở đúng root nếu trang chủ cần file đó, asset relative đúng base URL, đường dẫn sạch, 404. Chỉ upload build output, tuyệt đối không đưa .env, private key, .git, node_modules, DB thật hoặc token vào publish folder.
- Nếu Pages đã kết nối Git, không dùng drag-and-drop để cập nhật dự án đó; dùng luồng build Git hoặc CLI được phép. Pages Direct Upload không đổi sang Git integration tại chỗ; nếu cần hãy lên kế hoạch dự án mới và chuyển domain có kiểm soát. 
- Với Wrangler đã cài và dự án Pages hiện có: kiểm `wrangler --version`, tài khoản, project name, production branch. Preview: `wrangler pages deploy <build-dir> --project-name <project> --branch <preview-branch>` (xác nhận nhánh không phải production); chỉ bỏ preview khi được phép phát hành. Workers Static Assets: xác định config hiện có và đọc lệnh deploy/preview theo CLI đang cài; không tự chuyển từ Wrangler sang cf. Không chạy lệnh có placeholder nguyên văn.
- Preview trước production. Kiểm origin, custom domain, SSL active và redirect theo mục đích. DNS chỉ sửa bản ghi cần thiết; Cloudflare Access nếu thực sự muốn riêng tư, bảo vệ mọi hostname (preview, workers.dev/pages.dev, custom domain) có thể truy cập. Repo private không có nghĩa website private.

## Worker + D1/KV + Admin
Vẽ luồng: browser → HTTPS Worker API → binding DB. Chỉ cho public GET dữ liệu được phép. Server xác thực mọi thao tác quản trị; từ chối 401/403 khi thiếu quyền. Worker secrets và Access config tách khỏi front-end. CORS hạn chế origin thực; CORS không phải xác thực. Nếu admin dùng cookie, chống CSRF và đặt cookie phù hợp. Không log nội dung token/hồ sơ.
- Kiểm CLI đang dùng (cf mới, Wrangler cũ đang có trong repo), đọc schema và version thực; không tự migrate công cụ. Với D1, chạy migration local trước, preview riêng và backup/đối soát trước remote. Không chạy lệnh production bằng dữ liệu thật chỉ để thử.
- Khi có lỗi, xác định deployment đúng version, binding thiếu, route, CORS, auth, DNS/SSL và cache. Đối chiếu response và log đã xóa secret.

## Nguồn (kiểm 31/12/2026)
- [Cloudflare skills, Apache-2.0](https://github.com/cloudflare/skills): tham khảo cách chọn hướng dẫn theo nền tảng; không tích hợp MCP hay sao chép code.
- [Cloudflare Pages Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) và [limits](https://developers.cloudflare.com/pages/platform/limits/): dashboard Pages 1.000 file, Wrangler 20.000 file Free và tối đa 25 MiB/file; kiểm lại trước deploy, không dùng con số cho môi trường khác.
- [Workers best practices](https://developers.cloudflare.com/workers/best-practices/), [D1 commands](https://developers.cloudflare.com/workers/wrangler/commands/d1/), [Workers CLI migration reference](https://developers.cloudflare.com/cf/wrangler/reference/).
- [Hướng dẫn cộng đồng BHH Web Deploy](https://bhhlabs.github.io/bhh-web-deploy-guide/): ví dụ Pages và Worker giúp thực hành, kiểm giao diện hiện hành nếu khác.
Skill và helper tự viết, không lấy mã nguồn upstream. Không hứa hạn mức miễn phí vĩnh viễn.
