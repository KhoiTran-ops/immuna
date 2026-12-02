# Ngữ cảnh dự án Immuna

Đọc [README](README.md) để xem cách deploy, các biến môi trường và trạng thái đã xác minh của bản public. File này ghi lại bối cảnh bản gốc và ranh giới giữa hai bản để tiếp tục công việc.

## Mục tiêu của bản gốc

Immuna là tường lửa thanh toán cho AI agent. Với mỗi yêu cầu, hệ thống xác định phạm vi người dùng cho phép, kiểm tra lệnh gọi công cụ và trả về `ALLOW`, `ASK` hoặc `BLOCK` kèm lý do. Nền tảng gọi API chịu trách nhiệm thực thi công cụ và gửi lại kết quả. Lõi Immuna ghi nhật ký quyết định dưới dạng chuỗi băm SHA-256.

Bản gốc còn có VN-Mart, môi trường mua sắm và ví giả lập. README gốc ghi nhận 20 cửa hàng, 100 sản phẩm, 30 tác vụ và các bộ dữ liệu đánh giá. Mục tiêu là đo đồng thời khả năng ngăn giao dịch rủi ro và khả năng hoàn tất tác vụ hợp lệ. Báo cáo theo dõi Safety, Completion, ASR, Ask-rate và khoảng tin cậy Wilson. Chỉ số Safety dùng tập đánh giá độc lập với dữ liệu đã dùng để điều chỉnh phòng vệ.

## Nhận diện bản đang làm việc

- **Bản đầy đủ** bắt nguồn từ commit `b0397d89`. Bản này chứa mô phỏng VN-Mart, bộ chấm, dữ liệu đánh giá, báo cáo, các script tạo lượt chạy và bộ test gốc. Khi workspace có bản đầy đủ được cấp quyền, đọc README của bản đó để lấy thêm bối cảnh.
- **Bản public** là `KhoiTran-ops/immuna` trên nhánh `main`. Bản này giữ lõi phòng vệ, FastAPI, báo cáo đã lưu, trang Merchants và trang Smoke tests. Dữ liệu cửa hàng và sản phẩm được giữ ở dạng giả lập. Khi xử lý ticket, xác định trước yêu cầu thuộc bản đầy đủ hay bản public.

## Điểm vào của bản public

| Thành phần | Nơi đọc |
| --- | --- |
| Quyết định firewall | [Lõi Immuna](immuna/firewall.py), cùng mandate, provenance, registry và audit trong thư mục `immuna` |
| Phiên, xác thực, API nghiệp vụ | [FastAPI](api/main.py). Luồng là tạo session → check → observe → audit |
| Đọc ghi dữ liệu | [Storage](dojo/storage.py) chọn Supabase khi có đủ biến kết nối, hoặc SQLite khi phát triển cục bộ |
| Báo cáo và kiểm tra | [Metrics](dojo/metrics.py), [dashboard](app.py) và [Smoke tests](views/smoke.py) |
| Triển khai | [Schema Supabase](db/schema.sql) và [Render Blueprint](render.yaml) |

## Điểm bàn giao đã xác minh ngày 02/12/2026

- Dashboard `immuna` chạy trên Render từ commit `9679527`. Health check trả HTTP 200.
- Project Supabase đã có sáu bảng theo schema. Kiểm tra trực tiếp xác nhận đọc được cả sáu bảng. Dịch vụ dashboard có hai biến kết nối Supabase.
- Trên commit `9679527`, 15 ca backend đã pass với dữ liệu giả lập. Ba smoke test trong repo chạy bằng `python -m unittest discover -s tests -v`. Các ca bổ sung chạy bằng bộ kiểm thử tạm và phần ghi Supabase được mô phỏng.
- Blueprint có khai báo `immuna-api`. Lần kiểm tra workspace Render gần nhất chỉ thấy dịch vụ dashboard. Khi có yêu cầu triển khai API riêng, xác minh lại dịch vụ và kiểm tra `/v1/health` cùng xác thực bằng `X-Immuna-Key`.

Để xác minh kết nối từ chính dashboard, vào **Smoke tests → Check Supabase**. Trang này đọc thử `runs` và `antibodies`. Health check chỉ kiểm tra máy chủ HTTP. Báo cáo trống có thể do project chưa có lượt chạy hoặc dữ liệu bị lọc bởi `OFFICIAL_USERS` và `SHOW_MOCK`. Giữ khóa Supabase, khóa API và mật khẩu trong cấu hình bí mật của dịch vụ.
