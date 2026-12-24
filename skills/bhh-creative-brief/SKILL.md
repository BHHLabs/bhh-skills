---
name: bhh-creative-brief
description: "Create production-ready bilingual creative briefs, shot timelines, rights checks and captions for images and videos. Use for short-form content and marketing production planning. / Lap brief sang tao, phan canh, thoi luong va kiem tra quyen su dung."
---
# Creative Brief / Brief sáng tạo

## English
- Confirm audience, goal, channel, language, format, duration and call to action. Do not invent product claims. Separate supplied brand facts from creative choices.
- Create a shot list with visual action, framing, on-screen copy and voiceover. Use `assets/example.json` for a timeline in integer milliseconds. Run `python scripts/check.py assets/example.json` to detect gaps, overlaps, duration mismatch and missing rights status. This checks metadata only, not real licensing or media quality.
- Keep characters and brand elements consistent. For each source asset record license/consent status; do not publish unresolved rights. Use actual generation tools when requested and available; distinguish prompt, storyboard and rendered output. Do not imply a video exists if only a brief was produced.
- Deliver EN/VI variants when requested, shot timings, captions, asset list and verification notes. Check rendered spelling, crop, audio and final duration if media exists. Obtain permission before publishing.

## Tiếng Việt
- Chốt đối tượng, mục tiêu, kênh, ngôn ngữ, định dạng, thời lượng và lời kêu gọi. Không bịa công dụng sản phẩm. Tách dữ kiện thương hiệu khỏi lựa chọn sáng tạo.
- Lập phân cảnh gồm hành động, góc máy, chữ trên màn hình và lời đọc. Dùng `assets/example.json` theo mili giây nguyên. Chạy `python scripts/check.py assets/example.json` để phát hiện khoảng trống, chồng lấn, lệch thời lượng và thiếu trạng thái quyền sử dụng. Chỉ kiểm tra metadata, không xác minh giấy phép hoặc chất lượng media.
- Giữ nhất quán nhân vật, thương hiệu; ghi trạng thái quyền/đồng ý cho từng tài nguyên, không đăng khi chưa rõ quyền. Dùng công cụ tạo ảnh/video thực khi được yêu cầu và có sẵn. Phân biệt prompt, storyboard và sản phẩm đã render.
- Bàn giao bản Anh/Việt khi yêu cầu, thời lượng, caption, danh sách tài nguyên và ghi chú kiểm tra. Nếu có media, kiểm chính tả, khung cắt, âm thanh, thời lượng cuối. Chỉ đăng khi được phép.

## Rights review / Rà quyền sử dụng
A failed preflight due to unresolved rights is a request for a real source or permission, not permission to relabel the asset “original”. Separate draft timings from final rendered timing and keep unresolved assets out of publication. / Không tự đổi nhãn quyền để vượt kiểm tra.

Python 3.10+; standard library only. Use `python3` if needed. / Bộ kiểm tra chạy offline.
