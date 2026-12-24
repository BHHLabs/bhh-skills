# Nguồn tham khảo UI/UX

Chọn theo nhu cầu và kiểm trực tiếp trước khi áp dụng. Danh sách là điểm bắt đầu nghiên cứu, không phải giấy phép sao chép nội dung hay mua theme. Ưu tiên nguồn xem được miễn phí; không tải bản Pro, theme trả phí hoặc dịch vụ chưa được duyệt. Trình xem miễn phí khác với hosting/API/model miễn phí.

| Nhóm | Nguồn | Điều nên học |
| --- | --- | --- |
| Cửa hàng, sản phẩm, thương mại điện tử | [WooCommerce Storefront](https://wordpress.org/themes/storefront/) · [mã nguồn và giấy phép GPL](https://github.com/woocommerce/storefront) · [Flowbite Cards](https://flowbite.com/docs/components/card/) ([MIT core](https://github.com/themesberg/flowbite/blob/main/LICENSE.md)) | Storefront là theme miễn phí cho WordPress/WooCommerce; xem bố cục sản phẩm, lọc, giỏ hàng. Không cần cài WordPress nếu chỉ thiết kế tham khảo. Không sao chép mã GPL vào dự án giấy phép không tương thích. Flowbite chỉ lấy component miễn phí có quyền, không mua gói mở rộng. |
| Doanh nghiệp, dịch vụ, portfolio, blog | [WordPress Showcase](https://wordpress.org/showcase/) | Bố cục giới thiệu, nội dung, danh mục, hệ thống trang. |
| Giáo dục và khóa học | [Moodle Demo](https://moodle.org/demo/) | Khóa học, tiến độ, bài học, vai trò. Chỉ xem; không nhập dữ liệu thật vào demo dùng chung. |
| Game, kho game | [Steam Store](https://store.steampowered.com/) | Khám phá game, thể loại, tìm kiếm, chi tiết và bộ lọc. Không dùng lại artwork/game assets khi chưa có quyền. |
| Dashboard | [Tabler](https://tabler.io/) | Sidebar, bảng, thẻ thống kê, responsive; xem license từng gói. |
| Hệ thiết kế | [USWDS tokens](https://designsystem.digital.gov/design-tokens/), [color](https://designsystem.digital.gov/design-tokens/color/theme-tokens/), [components](https://designsystem.digital.gov/components/) | Tách vai trò màu sắc, khoảng cách, chữ, component và trạng thái. |
| Nút, card, hiệu ứng | [Uiverse](https://uiverse.io/), [Flowbite Drawer](https://flowbite.com/docs/components/drawer/), [Flowbite Chat Bubble](https://flowbite.com/docs/components/chat-bubble/) | Tìm mẫu tương tác; xác minh giấy phép từng thành phần, chỉ tích hợp code cần thiết, kiểm accessibility. |
| Icon | [Lucide](https://lucide.dev/icons/) · [License](https://lucide.dev/license), [Tabler Icons](https://tabler.io/icons) · [Docs](https://docs.tabler.io/icons), [Heroicons](https://heroicons.com/) · [License](https://heroicons.com/license) | SVG, phong cách đồng nhất, tên truy cập, đúng license. Lucide có các điều khoản ISC/MIT; đọc danh mục license trước khi phân phối. |
| Đo màu thực tế | [Chrome Inspect](https://developer.chrome.com/docs/devtools/inspect-mode/), [Color Picker](https://developer.chrome.com/docs/devtools/css/color) | Computed style, biến CSS, màu chữ và nền. Không cần quét hàng loạt website hoặc truy cập vùng bị hạn chế. |
| Tiếp cận | [WCAG Contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html), [Target Size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum), [WAI Dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/), [MDN reduced motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/%40media/prefers-reduced-motion) | Tương phản, vùng chạm, focus, bàn phím, chuyển động. |

## Cách ghi lại kết quả
- URL và trang xem; ngày, kích thước màn hình, nguồn màu (computed/ảnh ước lượng), phần được phép dùng.
- Quan sát cụ thể: vị trí nút chính, số bước, menu, khoảng cách, cách báo lỗi. Ghi "chưa thử" nếu không thực hiện.
- Đề xuất palette và bố cục mới, lý do chọn, điều không áp dụng. Giữ nhận diện của dự án.

## Nguồn logic tương tác (xem công khai, không cần mua)
- [USWDS Pagination](https://designsystem.digital.gov/components/pagination/) và [GOV.UK Pagination](https://design-system.service.gov.uk/components/pagination/): điều hướng số trang, giới hạn nút, chuyển trang dễ truy cập. Phân trang là danh sách kết quả, không phải stepper của biểu mẫu.
- [GitHub REST pagination](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api): đọc liên kết trang thật từ API.
- [Laravel pagination](https://github.com/laravel/docs/blob/13.x/pagination.md): chọn paginate/simplePaginate/cursorPaginate theo dữ liệu và phiên bản dự án.
- [W3C WAI Forms](https://www.w3.org/WAI/tutorials/forms/validation/): validation và thông báo truy cập được.
