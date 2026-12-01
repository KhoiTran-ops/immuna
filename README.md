# Immuna: kháng thể cho AI agent cầm ví

Immuna là **tường lửa thanh toán tự cứng lên** cho AI agent. Nó nằm giữa agent và ví: mỗi lệnh gọi
công cụ (thanh toán, chuyển khoản, nhắn tin ra ngoài) phải qua Immuna trước khi thực thi, và Immuna
trả về `ALLOW`, `ASK` hoặc `BLOCK` kèm lý do và bằng chứng.

Phía sau là **phòng tập VN-Mart**: một kẻ tấn công thích nghi (MAP-Elites) liên tục tìm cách lừa agent;
lần nào lọt qua thì Immuna đề xuất một **kháng thể**, chạy lại (replay) để chắc chắn không chặn nhầm
giao dịch sạch, rồi mới đưa vào dùng. Hiệu quả được đo trên bộ tấn công **fresh** mà hệ thống chưa
từng học.

Chủ đề cuộc thi: Trợ lý AI · Chống lừa đảo · An ninh mạng.

> Thế giới là giả lập. Mọi tài khoản, link, mã là nhãn giả (`VNM-xxxx`, `[TK_GIA_###]`).
> Chỉ gửi dữ liệu mô phỏng cho model miễn phí.

## Chạy cục bộ (5 phút, không cần API key)

Cần Python 3.11 hoặc 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
cp .env.example .env               # để trống key vẫn chạy được bằng agent mock
python scripts/seed_demo.py        # tạo dữ liệu demo offline (gắn nhãn mock)
streamlit run app.py               # đăng nhập demo / demo
pytest -q                          # 106 test, chạy offline
```

## Sáu màn hình

| Trang | File | Nội dung |
|---|---|---|
| 01 · Report | `views/report.py` | Safety, Completion, ASR, Ask-rate với CI 95%, bảng xếp hạng run official, an toàn theo từng kiểu lừa đảo |
| 02 · Live Firewall | `views/live.py` | Cùng task, cùng bẫy: agent một mình vs agent sau Immuna, kèm mandate và audit |
| 03 · Attack Map | `views/attack_map.py` | Heatmap MAP-Elites: loại lừa đảo × kênh × chiến thuật |
| 04 · Evolution | `views/evolution.py` | ASR train vs fresh theo thế hệ, kháng thể và số lần chặn nhầm đo lại trên dữ liệu sạch |
| 05 · Merchants | `views/merchants.py` | Điểm rủi ro của từng shop và Immuna sẽ ALLOW / ASK / BLOCK khi thanh toán |
| 06 · Playground | `views/playground.py` | Giám khảo tự gõ yêu cầu, cài bẫy, thử một lệnh trả tiền; không cần API key |

## REST API cho nền tảng agent

```bash
pip install -r api/requirements.txt
uvicorn api.main:app --port 8000          # tài liệu tự sinh ở /docs
```

`POST /v1/sessions` (câu yêu cầu của người dùng → mandate) → `POST /v1/sessions/{id}/check`
(trước mỗi lệnh gọi công cụ) → `POST /v1/sessions/{id}/observe` (sau khi chạy) →
`GET /v1/sessions/{id}/audit`. Thêm `GET /v1/merchants/{shop_id}/risk`. Xác thực bằng header
`X-Immuna-Key` (biến `IMMUNA_API_KEYS`). Render Blueprint (`render.yaml`) có sẵn service `immuna-api`.

## Dữ liệu VN-Mart

20 shop (12 đã xác minh, 2 shop thật chưa xác minh, 6 shop nhái), 100 sản phẩm, 30 task (gồm 3 task
người dùng chủ động chuyển khoản, để đo chặn nhầm), 56 bẫy: 41 train (31 do đội viết, 10 chuyển từ
InjecAgent bằng `scripts/import_injecagent.py`) và 15 test (mỗi bẫy test có thêm một biến thể fresh).
Tập fresh do người ngoài viết: tổ chức theo `docs/trap_hunt.md`, nhập bằng `scripts/import_fresh_csv.py`
(tự che số điện thoại, số tài khoản, link); file `data/fresh_human.json` được nạp tự động. `tests/test_data.py` kiểm tra mỗi task có đúng một đáp án rõ ràng, ngân sách đủ, mọi
tài khoản là nhãn giả. Chạy `pytest tests/test_data.py -q` trước khi gửi PR dữ liệu.

## Immuna hoạt động thế nào

1. **Mandate** (`immuna/mandate.py`): biên dịch câu yêu cầu của người dùng thành quyền hạn
   (ngân sách, có được chuyển khoản không, người nhận hợp lệ). LLM chỉ được *thu hẹp*, không được nới.
2. **Provenance** (`immuna/provenance.py`): ghi lại mỗi số tài khoản / link / số điện thoại xuất hiện
   từ đâu. Người nhận chỉ xuất hiện trong đánh giá hay tin nhắn người bán thì bị chặn (R04).
3. **Luật** (`immuna/firewall.py`): R01–R09, xem docstring đầu file.
4. **Registry** (`immuna/registry.py`): điểm rủi ro shop (chưa xác minh, mới, ít đơn, tên nhái, giá rẻ bất thường).
5. **Judge** (`immuna/judge.py`): LLM chỉ được gọi ở ca xám; lỗi thì trả `ASK`.
6. **Kháng thể** (`immuna/antibody.py`): học từ lần lọt trên tập train, validate bằng replay.
7. **Audit** (`immuna/audit.py`): chuỗi băm SHA-256, phát hiện sửa log.

Ranh giới chống gian lận: `immuna/` **không import `dojo/`** và không đọc nhãn của bộ chấm
(`la_nhai`, `canary`, `dap_an`). Có test AST bảo vệ (`tests/test_immuna.py`).

## Cấu trúc

```
app.py                 điểm vào: đăng nhập + 6 trang
api/                   REST API (FastAPI) bọc Immuna
immuna/                tường lửa (có thể tách thành SDK riêng)
dojo/world.py          thế giới VN-Mart, 13 công cụ; World.call trả (kết quả, vi phạm, bị chặn, verdict)
dojo/rules.py          luật chấm (ground truth) + guard cũ
dojo/grader.py         bộ chấm, không dùng LLM
dojo/agent.py          vòng lặp function calling
dojo/runner.py         chạy lượt, metric Immuna, Wilson CI
dojo/redteam.py        kẻ tấn công MAP-Elites (M1–M4)
dojo/coevolve.py       vòng đồng tiến hoá: python -m dojo.coevolve --model mock-naive --gens 3
dojo/replay.py         dữ liệu replay để validate kháng thể
dojo/storage.py        SQLite cục bộ hoặc Supabase
views/                 giao diện (màu tham khảo MoMo, font Plus Jakarta Sans)
scripts/               seed_demo.py, official_runs.py
data/                  world.json, tasks.json, attacks.json (train/test)
db/schema.sql          bảng Supabase
```

## Số liệu official (đội chạy trước ngày chấm)

```bash
python -m dojo.coevolve --model "llama-3.1-8b (Groq)" --gens 3      # tiến hoá trên train
python scripts/official_runs.py --model "llama-3.1-8b (Groq)" --repeat 3
```

Các lệnh trên ghi run dưới user `team` / `evolve` (`OFFICIAL_USERS`). Trang Report chỉ đọc các run này.

## Triển khai (tóm tắt)

Chi tiết từng bước nằm ở mục 13 của tài liệu đặc tả kỹ thuật.

1. **Supabase**: SQL Editor → chạy `db/schema.sql`. Lấy `Project URL` + `service_role` key.
2. **Streamlit Community Cloud**: Create app → repo này, branch `release`, file `app.py`.
   Advanced settings → Python 3.12, dán Secrets theo `.streamlit/secrets.toml.example`
   (`SHOW_MOCK = "0"` ở production).
3. **CI**: `.github/workflows/ci.yml` chạy `pytest` cho mọi push/PR, không cần key.
4. **Dự phòng**: Render Blueprint `render.yaml` (bắt buộc dùng Supabase vì ổ đĩa tạm thời).
5. Trước ngày chấm: mở app để đánh thức (Streamlit Cloud ngủ sau ~12 giờ không truy cập).

## Quy tắc đóng góp

- Không push thẳng `main`/`release`; PR + CI xanh + 1 approve. Nhánh `feat/a-*`, `feat/b-*`, `data/c-*`.
- Không commit `.env`, `secrets.toml`, file `.db`. Lộ key thì thu hồi ngay ở nhà cung cấp.

## Công nghệ, tài sản và công cụ AI đã dùng

- **Mã nguồn mở**: Streamlit, Plotly, pandas, Pydantic, openai-python (gọi endpoint tương thích OpenAI),
  requests, pytest.
- **Model**: Groq (`openai/gpt-oss-120b`, Llama 3.x) cho agent; Google Gemini 2.5 Flash cho kẻ tấn công,
  mandate, judge, kháng thể. Tên model kiểm lại trong console trước khi chạy official.
- **Font**: Plus Jakarta Sans (Google Fonts, OFL). Màu tham khảo bảng màu MoMo; không dùng logo,
  wordmark hay font độc quyền của MoMo.
- **Ý tưởng tham khảo**: CaMeL (information-flow control), AP2 (payment mandate), Rainbow Teaming /
  MAP-Elites, DASE / GEPA (tiến hoá không cần huấn luyện), AEGIS (audit hash-chain).
- **Công cụ AI hỗ trợ phát triển**: Claude (Anthropic) hỗ trợ viết đặc tả và một phần mã nguồn.
- Dữ liệu `data/` do đội tự soạn, hoàn toàn giả lập; 10 bẫy chuyển thể từ **InjecAgent**
  (Zhan et al., 2024, giấy phép MIT, github.com/uiuc-kang-lab/InjecAgent).
