## Automatic deployment through GitHub

Web/API: Vercel watches main. Database: native Supabase GitHub integration applies new files in `supabase/migrations` after merge into main. Set Supabase Working directory to `.`. See `supabase/README.md` for the one-time setup and baseline checks. Do not run db/schema.sql manually for future releases. CI checks migrations in an isolated database; it never accesses production.

# Dashboard Vercel + Supabase

Web mới song ngữ VI/EN tại `/`: tổng quan, lab giả lập dùng lõi firewall thật, cửa hàng, báo cáo và cài đặt. Không thực hiện giao dịch tiền thật.

Vercel Root Directory: thư mục chứa `vercel.json`, `api`, `web`, `dojo`, `immuna`. Đặt biến môi trường phía server: `SUPABASE_URL`, `SUPABASE_KEY` (service_role), `DEMO_ACCOUNTS=user:password`, `WEB_SESSION_SECRET` (ít nhất 32 ký tự ngẫu nhiên), `IMMUNA_API_KEYS`, `SHOW_MOCK=0`, `OFFICIAL_USERS=team,evolve`. Áp dụng `db/schema.sql` trong Supabase. Không đưa khóa vào frontend.

Chạy local: `pip install -r api/requirements.txt`, rồi `python -m uvicorn api.main:app --port 8000`. API nhiều bước `/v1/sessions` dùng RAM được tắt trên Vercel; lab stateless và báo cáo dùng Supabase. Cần kho phiên bền vững trước khi triển khai API nhiều bước trên serverless.

Các trạng thái deploy được ghi bên dưới là lịch sử của bản Streamlit, không xác nhận deployment dashboard mới.

---

# Immuna — kháng thể cho AI agent cầm ví

Immuna là tường lửa thanh toán cho AI agent. Nó nằm giữa agent và ví. Trước khi agent thanh toán, chuyển khoản hoặc gửi tin nhắn ra ngoài, Immuna kiểm tra lệnh gọi và trả về `ALLOW`, `ASK` hoặc `BLOCK`, kèm lý do và bằng chứng.

Dự án gốc dùng VN-Mart, một môi trường mua sắm giả lập, để đo cả khả năng ngăn giao dịch rủi ro lẫn khả năng hoàn thành tác vụ hợp lệ. Báo cáo theo dõi tỷ lệ an toàn, hoàn thành, lọt qua tường lửa và yêu cầu xác nhận. Các chỉ số dựa trên lượt chạy đã ghi, trong đó độ an toàn được đo trên tập đánh giá độc lập.

## Bản phòng vệ trên GitHub

- **FastAPI** cung cấp quyết định firewall, audit log và đánh giá rủi ro cửa hàng.
- **Report** hiển thị số liệu từ các lượt đánh giá đã lưu. Bộ lọc dùng `OFFICIAL_USERS` và `SHOW_MOCK`. Báo cáo có thể trống khi chưa có lượt phù hợp.
- **Merchants** hiển thị rủi ro của các cửa hàng trong dữ liệu VN-Mart giả lập.
- **Smoke tests** kiểm tra quyền đọc Supabase và chạy ba tình huống phòng vệ giả lập để xác nhận `ALLOW`, `ASK`, `BLOCK`.

## Tiến độ đã xác minh ngày 02/12/2026

| Hạng mục | Trạng thái |
| --- | --- |
| Dashboard Render | Deploy commit `9679527` đã lên Live và health check trả HTTP 200. [Mở Immuna](https://immuna.onrender.com) |
| Supabase | Schema đã được áp dụng. Kiểm tra trực tiếp xác nhận đọc được cả sáu bảng. Dịch vụ dashboard đã được cấu hình kết nối. |
| Kiểm thử backend | 15/15 ca pass trên commit `9679527`. Bao gồm xác thực, vòng đời phiên, quyết định firewall, audit, rủi ro cửa hàng và lưu trữ. Các ca ghi chạy với SQLite tạm hoặc Supabase giả lập. |
| Dịch vụ FastAPI trên Render | Có cấu hình `immuna-api` trong Blueprint. Lần kiểm tra gần nhất chưa thấy dịch vụ này trong workspace Render. API đã được kiểm thử cục bộ. |

## Immuna hoạt động thế nào

1. **Mandate** chuyển yêu cầu thành phạm vi được phép, gồm ngân sách, quyền chuyển khoản và người nhận.
2. **Provenance và Registry** theo dõi nguồn thông tin và đánh giá rủi ro dựa trên dữ liệu cửa hàng đã biết.
3. **Firewall** áp dụng quy tắc phòng vệ và các kháng thể đã được lưu để quyết định cho phép, hỏi lại hoặc chặn.
4. **Audit** tạo chuỗi băm SHA-256 để có thể phát hiện thay đổi trong nhật ký quyết định.

### Luồng API

1. Gửi yêu cầu người dùng qua `POST /v1/sessions` để nhận mã phiên và mandate.
2. Gọi `POST /v1/sessions/{id}/check` trước khi dùng công cụ. Hệ thống gọi API xử lý quyết định trả về.
3. Gửi kết quả đã thực hiện qua `POST /v1/sessions/{id}/observe`.
4. Đọc nhật ký qua `GET /v1/sessions/{id}/audit`. Dùng `GET /v1/merchants/{shop_id}/risk` để tra rủi ro cửa hàng.

Các endpoint nghiệp vụ yêu cầu header `X-Immuna-Key`. FastAPI giữ phiên và audit của phiên trong bộ nhớ tiến trình.

## Deploy và kiểm tra

Áp dụng [schema](db/schema.sql) trong project Supabase đích, rồi import [Render Blueprint](render.yaml). Đặt các giá trị sau trong Environment của dịch vụ Render tương ứng.

| Biến | Dịch vụ | Nội dung |
| --- | --- | --- |
| `SUPABASE_URL` | Cả hai | Project URL của Supabase |
| `SUPABASE_KEY` | Cả hai | Khóa `service_role` dùng phía máy chủ |
| `DEMO_ACCOUNTS` | Dashboard | Danh sách `tên:mật_khẩu`, phân cách bằng dấu phẩy |
| `IMMUNA_API_KEYS` | API | Danh sách khóa API, phân cách bằng dấu phẩy |

Giữ khóa và mật khẩu trong cấu hình bí mật của Render. Thiếu một trong hai biến Supabase thì app dùng SQLite cục bộ.

- Kiểm tra dashboard tại `/_stcore/health` và FastAPI tại `/v1/health`.
- Đăng nhập dashboard, mở **Smoke tests** rồi chạy **Check Supabase** và **Run firewall checks**.
- Chạy các smoke test đã lưu trong repo bằng `python -m unittest discover -s tests -v` sau khi cài dependencies.
