# BHH Cloudflare Deploy v1.0.0
Hỗ trợ đưa website lên Cloudflare có hoặc không GitHub, domain và admin Worker/D1. [SKILL.md](SKILL.md), [quy trình và nguồn](references/deploy.md).

Thử helper local: `python scripts/preflight.py assets/demo --method pages-dashboard`. Python 3.10+, không cần thư viện, không upload hoặc đọc nội dung tệp. Chọn đúng thư mục public build. Scope chỉ kiểm tên tệp nhạy cảm phổ biến, symlink, collision, index, giới hạn Pages dashboard/CLI hoặc giới hạn thận trọng Workers Free; dùng review nội dung và tài liệu chính thức riêng. Exit 0 không thấy vấn đề theo rule, 1 có vấn đề, 2 không kiểm được. Test: `python -m unittest discover -s scripts -p "test*.py"`. Chưa triển khai fixture lên Cloudflare.
