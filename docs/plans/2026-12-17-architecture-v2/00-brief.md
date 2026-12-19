# Finora kiến trúc v2 · Brief thiết kế

**17/12/2026 · Trạng thái: đề xuất, chờ chủ dự án chốt các mục ở §6.** Brief này là đầu vào cho tài liệu đầy đủ `docs/architecture/finora-architecture-v2.md`. Nó thay cách tổ chức 14 component C01–C14 bằng 6 trụ giá trị + lớp nền, gộp những phần cùng bản chất, và tối ưu cho production. Dataset BTC chỉ là bộ kiểm thử.

Nguồn đã gộp: [bản kiến trúc cuối 16/12](../../architecture/finora-final-architecture.md) (đọc trước), [Overview 1.4](../../finora-system-overview.md), [bốn Agent](../../architecture/agent-architecture.md), [góp ý cuối](../../architecture/final-recommendations.md), [bản đồ triển khai](../../architecture/implementation-map.md), [review API và số đo DB](../../architecture/financial-intelligence-knowledge-api-review.md).

**Cập nhật 19/12, chưa phê duyệt.** Bản thi giữ ba dịch vụ HTTP. Bốn bước trên [sơ đồ nộp bài](../../architecture/judges.md) là hành trình người dùng. Xem [đề xuất F2](../../components-v2/f2-policy-grounding.md) để phân biệt chính sách nội bộ, hợp đồng riêng và nguồn tra được công khai.

## 1. Nguyên tắc v2

1. **Trụ là giá trị, module là ranh giới sở hữu dữ liệu.** Một module sở hữu một aggregate và một schema. Gộp khi hai component cùng sở hữu một vòng đời dữ liệu hoặc luôn phải ghi cùng nhau.
2. **Không gộp qua ranh giới tin cậy.** Phần tất định tính tiền (Detection), phần kiểm quyền (Trust) và phần phân giải chính sách theo thẩm quyền và phạm vi (Policy) đứng riêng.
3. **Một kho, nhiều schema.** Lưu trữ đồng bộ trong một cụm PostgreSQL, schema theo chủ sở hữu, ghi trạng thái và sự kiện trong cùng transaction.
4. **Production trước, dataset sau.** Dữ liệu thật vào qua adapter. Dataset BTC và các bộ bổ sung là fixture kiểm thử có manifest và kết quả mong đợi, không có nhánh code riêng.
5. **Giữ nguyên các bất biến cũ.** Code xác lập tiền. AI đề xuất, engine kiểm. Người duyệt và thực hiện ngoài Finora. Tri thức là ngữ cảnh, không là bằng chứng.

## 2. Quyết định gộp: 14 component → 10 module

| Module v2 | Gộp từ | Trụ / lớp | Lý do |
|---|---|---|---|
| **M1 Reconciliation** (`reconciliation`) | C02 | Detection | Lõi tất định tính tiền, sinh Obligation. Giữ riêng vì là nguồn sự thật tài chính duy nhất, không AI |
| **M2 Investigation** (`investigation`) | C03 + C04 | Investigation | AI và người là hai kênh bằng chứng cho cùng một cuộc điều tra. Đã chung package. Một aggregate `Investigation` gồm giả thuyết, bằng chứng đề xuất, câu hỏi, xác nhận |
| **M3 Case Resolution** (`cases`) | C05 + C06 | Resolution + Tracking | Cùng một vòng đời `Case`: phương án, nháp, duyệt, bàn giao, theo dõi, kết quả. Gộp xóa lỗi hai lần ghi Z5 → Z6 + outbox. Recovery Agent là một skill bên trong module |
| **M4 Improvement** (`improvement`) | C07 + C08 | Prevention & Improvement | Đề xuất và mô phỏng là một vòng: cơ hội → kịch bản → chọn → áp dụng → đo. Đã chung package `prevention` |
| **M5 Business Knowledge** (`knowledge`) | C14 + Merchant Context Z8 + hồ sơ doanh nghiệp + tùy chọn người dùng (trước đây C13 author) | Business Memory | **Mọi hiểu biết về doanh nghiệp ở một chỗ**: hồ sơ, mục tiêu và ràng buộc của chủ, quy ước, tiền lệ, phản ví dụ, tài liệu bàn giao, tùy chọn hiển thị. Đây là cách hiểu đúng của đề nghị "gộp Experience với Business Memory" |
| **F1 Data Platform** (`data`) | C01 + C09 | Nền Data | Adapter nguồn, kho tệp gốc, kho trạng thái có phiên bản, outbox, audit storage. Cùng là hạ tầng dữ liệu, không ra quyết định nghiệp vụ |
| **F2 Policy & Grounding** (`policy`) | C12 | Nền Grounding | Quy trình nội bộ, hợp đồng riêng và nguồn công khai, mỗi loại có phạm vi và thẩm quyền phát hành. Không gộp vào M5 dù cùng là "tri thức" |
| **F3 Trust** (`trust`) | C11 | Nền Trust | Danh tính, quyền, phê duyệt, consent, kiểm đầu ra AI. Độc lập để không module nào tự cấp quyền |
| **F4 Agent & Workflow Runtime** (`runtime`) | C10 + `agents/` runner + AI gateway | Nền Orchestration | Điều phối sự kiện, hàng việc, lịch, AgentTask/SkillSpec, ngân sách, cổng mô hình, registry prompt. Gom mọi thứ "chạy việc" vào một chỗ |
| **E1 Experience** (`experience` + `src/frontend`) | C13 phần trình bày | Nền Experience (biên) | BFF + hai UI. **Không giữ trạng thái nghiệp vụ.** Đọc read model, gửi lệnh. Lệnh sửa bối cảnh, tùy chọn, ghi chú đi vào M5 |

**Vì sao không gộp nguyên C13 vào M5.** C13 là lớp trình bày: không trạng thái, scale theo lượng người dùng, triển khai ở biên. Agent phải đọc tri thức mà không qua UI. Phần "kiến thức về doanh nghiệp" từng nằm ở C13/Z8 được chuyển hẳn sang M5, nên mục tiêu "kinh nghiệm cũng là kiến thức doanh nghiệp, lưu một chỗ" vẫn đạt.

**Kho tri thức thống nhất về kỹ thuật.** M5 và F2 dùng chung một thư viện `versioned_knowledge`: envelope `item_id@version`, `scope`, `valid_from`/`valid_to` (thời gian nghiệp vụ), `recorded_at` (thời gian hệ thống), `source_refs`, `status` (observed / candidate / confirmed / suspended / retired), `confirmed_by`, `supersedes`. Khác nhau ở chủ sở hữu và phạm vi: F2 chỉ chia sẻ tài liệu công khai đã thẩm định. Hợp đồng và quy trình riêng có phạm vi bắt buộc. M5 riêng từng tenant có người xác nhận. Chỉ biên nhận phát hành F2 mới cho dùng một điều khoản làm căn cứ.

## 3. Lưu trữ production

| Thành phần | Thiết kế |
|---|---|
| CSDL | Một cụm PostgreSQL. Schema theo module: `data`, `reconciliation`, `investigation`, `cases`, `improvement`, `knowledge`, `policy`, `trust`, `runtime`, `read`. Role DB riêng mỗi module, chỉ ghi schema của mình |
| Đa tenant | Dữ liệu riêng có phạm vi tổ chức, doanh nghiệp và cửa hàng theo quyền. Bật Row-Level Security ngay từ đầu. Tách riêng bảng tài liệu công khai. |
| Thời gian | Bitemporal: `valid_from/valid_to` và `recorded_at`. Tái hiện quyết định cũ bằng `as_of` của cả hai trục |
| Sự kiện | Outbox của từng module trong cùng giao dịch với thay đổi trạng thái. Relay đẩy sang hàng việc |
| Tệp gốc | Object storage (S3-compatible), địa chỉ theo sha256, mã hóa, DB lưu metadata và quyền |
| Read model | Schema `read` gồm projection theo màn hình (workspace, queue, dossier, owner dashboard), cập nhật từ sự kiện. Một màn = một truy vấn |
| Tìm kiếm | Postgres full-text + chỉ mục thuộc tính. pgvector chỉ thêm sau khi có tập nhãn chứng minh cần |
| Audit | Bảng append-only, tùy chọn chuỗi hash |
| Dev/test | Cùng repository interface, chạy Postgres trong container. SQLite chỉ cho unit test nhanh nếu cần |

Thay thế dịch vụ database HTTP :8100 trong production: backend gọi DB qua repository của từng module. Lý do: queue MCH-018 hiện cần 21 lượt HTTP tới DB (292–328 ms), refresh rỗng 1.932 lượt; hai lần ghi Z5/outbox không cùng transaction.

## 4. Triển khai production

| Deployable | Vai trò |
|---|---|
| `web` | UI tĩnh qua CDN/nginx. `server.mjs` chỉ dùng cho dev |
| `api` | Modular monolith, stateless, scale ngang. Gồm BFF của E1 và API lệnh của các module |
| `worker` | Cùng codebase, entrypoint khác: nhập dữ liệu, chạy đối soát, chạy Agent, S09/S10 theo lịch, nhắc việc, cập nhật read model. Gọi AI không bao giờ chặn request |
| PostgreSQL, object storage | Dịch vụ managed |
| Hàng việc | Bắt đầu bằng bảng job trong Postgres (`SKIP LOCKED`) cùng outbox. Chuyển sang queue managed khi đo thấy cần |
| AI gateway | Trong F4. Egress allowlist. S09 có mạng ra riêng chỉ tới nguồn chính thức |
| Quan sát | OpenTelemetry trace theo `task_id`, chi phí từng AgentTask, cảnh báo SLO |

**Mục tiêu SLO đề xuất** (cần đo lại): mở workspace p95 < 300 ms, mở hồ sơ p95 < 500 ms, đối soát một kỳ một merchant chạy nền, AI không vào đường request đồng bộ.

## 5. Dữ liệu và dataset

- Dữ liệu thật đi vào qua adapter F1: sao kê ngân hàng, cổng thanh toán, sàn, hãng vận chuyển, OMS/POS, sổ kế toán. Mỗi adapter khai báo ngữ nghĩa nguồn và độ phủ.
- Dataset BTC là `datasets/btc-topic2/` chạy qua adapter `csv_package` trong môi trường test. Không có mã đơn, tên merchant hay quy tắc riêng của BTC trong code production.
- Thêm bộ dữ liệu sau: `datasets/<name>/manifest.json` + tệp nguồn + `expected/*.csv`. Bộ kiểm acceptance tự phát hiện bộ mới. Có thể sinh biến thể (metamorphic) từ bộ có sẵn như `datasets/merchant-scenarios/`.

## 6. Cần chủ dự án chốt

1. Thay database HTTP :8100 bằng repository trực tiếp tới PostgreSQL trong production. Trái với quyết định "ba server gọi nhau qua HTTP" trong CLAUDE.md.
2. Gộp C05 + C06 thành M3 (đổi package `recovery` + `resolution` → `cases`) và chuyển Z8 vào M5.
3. Thời điểm chuyển code: trước hay sau vòng nộp bài.

## 7. Tài liệu đã viết và việc phiên sau

- Kiến trúc v2 đầy đủ: [finora-architecture-v2.md](../../architecture/finora-architecture-v2.md) (Claude viết 17/12).
- Phiên sau: mỗi trụ và lớp nền giao một subagent Astra 6.3 viết thiết kế chi tiết L2 v2 vào `docs/components-v2/`, Claude review. Cách giao, tiêu chí review và danh sách 8 việc: [00-subagent-guide.md](00-subagent-guide.md).
