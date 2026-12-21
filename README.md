# Finora | Đối soát doanh thu cho SME bán lẻ đa kênh

Một đơn 931.000 đ bị thu hai lần. Lô quyết toán khớp sao kê đến từng đồng, nhưng cửa hàng vẫn nợ khách 931.000 đ. Finora giúp kế toán lần từ khoản ghi có về từng lần thu, xác định ai cần xử lý và trình đúng người duyệt. Chủ doanh nghiệp xem dòng tiền và cân nhắc thay đổi cách thu theo kênh.

**Hack4Biz S1 · Vòng 2 · Chủ đề 2** · Đã tích hợp Policy Agent v2 và kho dữ liệu theo cửa hàng.

Chủ cửa hàng mở **Cải tiến vận hành** để xem nguyên nhân lặp lại, số tiền bị ảnh hưởng và cách cải thiện. Thẻ ghi **Đề xuất AI** khi giải pháp đã qua kiểm tra cho đúng nguyên nhân. **Xem phân tích** có cách đo kết quả và [so sánh phí riêng với VPBank](docs/quality/vpbank-fee-comparison.md). Xem thêm [thời gian chuẩn bị đề xuất](docs/quality/prevention-latency.md) và [thử nghiệm đọc chứng từ](docs/quality/ai-time-study.md).

**Mở nhanh** · [Hồ sơ 11 mục](docs/submission/index.html) · [Tải hợp đồng PDF và xem trích dẫn](docs/examples/policy/README.md) · [Bộ tệp Excel và CSV](docs/examples/merchant-import/README.md) · [Phạm vi kiến trúc v2 đã chạy](docs/architecture/implementation-map.md#policy-now)

Trong **Nguồn dữ liệu**, kế toán thả tệp vào **Hợp đồng** hoặc **Dữ liệu**. Hệ thống tự đọc PDF, giữ tệp gốc theo cửa hàng, nhận diện bảng tính và đối chiếu từng đơn. Để đọc trang quét tiếng Việt, chạy `python scripts/setup_policy_ocr.py --install --download` một lần. Dùng [PDF mẫu](docs/examples/policy/contract-mixed-demo.pdf) ở MCH-011. Sau khi tải, cuộn PDF cạnh bản điện tử. Bấm vào từng dòng hoặc ô bảng để sửa tại chỗ và so với vùng sáng trên ảnh gốc. Chọn **Cần rà** để đến từng số, ngày, điều kiện và vùng hai bộ đọc chưa thống nhất. Phải xác minh riêng từng vùng. Nháp tự lưu ở máy chủ. Chọn **Lịch sử** để đối chiếu hai phiên bản. Có thể tải TXT. Đánh dấu đã so và lưu toàn bộ một lần. Đổi sang chủ cửa hàng khác người nhập để xác nhận tại Nguồn dữ liệu → Hợp đồng. Thao tác không tự đổi số tiền hay thời hạn. [Xem ảnh giao diện và giới hạn đo OCR](docs/quality/role-gap-closure.md).

Để đối chiếu độc lập các vùng quét, chạy thêm `python -B scripts/setup_second_ocr.py --install --download` trước khi tải PDF. Thiếu lượt đọc thứ hai thì cần xác minh thủ công các vùng quét. Mặc định đọc ảnh cục bộ. Tùy chọn `FINORA_OCR_GEMMA=1` ở môi trường máy chủ cho phép gửi **ảnh vùng điều khoản** đến dịch vụ HTTPS cấu hình bằng `UIT_API_BASE_URL`, `UIT_API_MODEL=gemma-4-26b` và `UIT_API_KEY` khi mở đối chiếu OCR. Chỉ bật ở nơi được phép xử lý các ảnh đó. Nếu dịch vụ lỗi, tiếp tục đối chiếu bản gốc cục bộ. Không đổi model của các Agent.

Khi máy chủ có cấu hình Cloudflare, chọn một dòng quét rồi bấm **Đọc vùng qua Cloudflare** để gửi ảnh riêng của vùng đó cho Gemma 26B. Chỉ dùng khi được phép gửi ảnh ra ngoài. Đặt `FINORA_OCR_CLOUDFLARE=0` để tắt.
So gợi ý với PDF gốc trước khi sửa và xác nhận. [Xem cấu hình, ảnh giao diện và kết quả trên 16 ảnh giả lập](docs/quality/cloudflare-ocr.md).

[Đối chiếu 31 góc nhìn và tám bài thử bổ sung](docs/quality/role-feedback.md) · [Cách thử ẩn nhãn với kế toán](docs/quality/role-feedback.md#thử-với-kế-toán)

## Hồ sơ theo mục 8 của đề

| Mục | Tài liệu và vị trí kiểm chứng |
|---|---|
| 1 | [Tổng quan PowerPoint](docs/submission/finora-project-overview.pptx) · [Bản HTML](docs/submission/finora-deck.html) · [Mô hình tài chính](docs/submission/financial-model.xlsx) |
| 2 | [BRD Word](docs/submission/finora-brd.docx) · [Bản đọc trên GitHub](docs/brd/brd.md) |
| 3 | [Quy trình hiện tại](docs/submission/diagrams/business-flow-as-is.svg) · [Với Finora](docs/submission/diagrams/business-flow-to-be.svg) |
| 4 | [Use Cases & User Stories](docs/brd/brd.md#use-cases) · BRD §§13–14 |
| 5 | [Màn hình theo vai trò](docs/submission/ui/README.md) |
| 6 | [Điều tra](docs/submission/diagrams/sequence-investigation.svg) · [Duyệt và bàn giao](docs/submission/diagrams/sequence-recovery.svg) · [Chủ doanh nghiệp](docs/submission/diagrams/sequence-owner.svg) |
| 7 | [Đặc tả API](docs/submission/api-spec.md) · 97 thao tác HTTP khi bật demo, gồm 4 thao tác phiên |
| 8 | [Prompt, công cụ và kiểm soát](docs/submission/prompt-engineering.md) |
| 9 | [Mã nguồn](src/) · [Khởi chạy](scripts/run_services.py) |
| 10 | README này · [Testing](#testing) |
| 11 | Xem `finora-demo.mp4` và phụ đề `finora-demo.srt` trong bộ bàn giao. Đối chiếu mã Git trên phim với bản nộp. |

## Chạy đúng bản nộp

Lấy mã GitHub tại đúng commit ghi trong form và phim. Nếu dùng thẻ `round2-final`, kiểm tra thẻ trỏ tới cùng commit bằng `git rev-parse "round2-final^{commit}"`. Mở terminal tại thư mục gốc có `pyproject.toml`. Máy cần Python 3.11 trở lên, Node.js trên PATH và mạng lúc cài thư viện. Bản kiểm tra môi trường trước tích hợp dùng Python 3.13.12 với Node 24.15.0 trên Windows và Python 3.12.13 với Node 22.16.0 trên Ubuntu qua WSL. Không cần npm install hay khóa AI cho bài thử quy tắc.

**Dữ liệu đầu vào.** Dùng gói Topic 2 do BTC cấp. Giải nén nguyên trạng để có `H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/data/_manifest.json` ngay dưới gốc repo. Cùng cấp với `data/` phải có `reference/`, `docs/` và `practice_set/`. Không lưu lại CSV qua Excel. Khi đường dẫn gói khác, đặt `FINORA_DATASET` trỏ đến thư mục chứa `data/` để chạy web. Bộ kiểm thử và lệnh tạo tình huống bên dưới vẫn cần đường dẫn mặc định. Không tải dữ liệu thật của cửa hàng lên demo.

### Windows PowerShell

Trong terminal mới, chọn thư mục trống cho cơ sở dữ liệu. Không cần bật quyền chạy script kích hoạt môi trường.

```powershell
python --version
node --version
if (!(Test-Path -LiteralPath 'H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/data/_manifest.json')) { throw 'Thieu goi BTC' }
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install "openpyxl>=3.1,<4" "pypdf>=5,<8" "defusedxml>=0.7,<1" tzdata
$env:FINORA_DEMO = '1'
$env:FINORA_AI_MODE = 'off'
$env:FINORA_DECISION2_MODE = 'enforce'
$env:FINORA_DB_PORT = '59105'
$env:FINORA_API_PORT = '59005'
$env:FINORA_WEB_PORT = '59085'
$run = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("finora-" + [guid]::NewGuid()))
$env:FINORA_DB_PATH = Join-Path $run.FullName 'finora.sqlite'
& $py -B scripts/run_services.py
```

### Ubuntu hoặc Bash

Cần `venv` và `pip` của Python. Trên Ubuntu, nếu thiếu hãy cài gói `python3-venv` phù hợp với phiên bản Python trước. Nếu đã tạo venv trên Windows, dùng thư mục khác cho Linux.

```bash
python3 --version
node --version
test -f 'H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance/data/_manifest.json' || { echo 'Thieu goi BTC'; exit 1; }
python3 -m venv .venv
.venv/bin/python -m pip install 'openpyxl>=3.1,<4' 'pypdf>=5,<8' 'defusedxml>=0.7,<1' tzdata
export FINORA_DEMO=1 FINORA_AI_MODE=off FINORA_DECISION2_MODE=enforce
export FINORA_DB_PORT=59105 FINORA_API_PORT=59005 FINORA_WEB_PORT=59085
run=$(mktemp -d) || exit 1
export FINORA_DB_PATH="$run/finora.sqlite"
.venv/bin/python -B scripts/run_services.py
```

Khi thấy **Finora ready**, mở `http://127.0.0.1:59085/` và đăng nhập. Lần đầu chạy với cơ sở dữ liệu trống, Finora ưu tiên các cửa hàng demo rồi nạp phần còn lại và chuẩn bị đề xuất ở nền. Kiểm tra bằng cách mở hồ sơ ORD-00373 ở MCH-011 và ORD-00047 ở MCH-018. Chờ đề xuất của từng hồ sơ hoàn tất trước khi đối chiếu. Dừng cả ba dịch vụ bằng Ctrl+C ở terminal đã chạy. Nếu cổng bận, đổi ba biến và sửa URL tương ứng.

- Nếu không mở được hai hồ sơ, kiểm tra thư mục gói BTC, quyền đọc, dung lượng đĩa và thông báo `sync deferred` hoặc `catalogue incomplete` trong log. Sửa nguyên nhân và thử lại với DB mới. Không đưa log thô vào hồ sơ.
- Windows báo `ZoneInfoNotFoundError` thì kiểm `tzdata` trong đúng venv. Trên Linux dùng múi giờ hệ thống hoặc `tzdata`.
- Khi `off`, engine vẫn dự báo, đối chiếu và tạo phương án quy tắc. `source=fallback` là kết quả dự phòng. Decision 2 vẫn kiểm soát ký. Khi chưa kiểm tra được, màn hình giữ ký và bàn giao. Để kiểm AI thật cần cấu hình riêng `AGENT_API_URL`, `AGENT_API_KEY`, `AGENT_MODEL`, `GEMINI_API_KEY`, đặt `FINORA_AI_MODE=live`, giữ `FINORA_DECISION2_MODE=enforce` và dùng DB mới. Không dùng khóa thật trong Git. Chế độ `cached` vẫn có thể gọi mô hình nếu thiếu kết quả.

### Đăng nhập và đổi vai

Chọn **Nguyễn Thu Mai** (ACC-MAI) để mở hồ sơ kế toán. Đăng xuất rồi chọn **Lê Hà** (ACC-LEHA) để xem dòng tiền và hộp duyệt của chủ. **Phạm Minh Khoa** (ACC-KHOA) là kế toán thứ hai. Mỗi người chỉ thấy các cửa hàng mình được giao. Tài khoản demo không cần mật khẩu. Máy chủ cấp cookie phiên đã ký, có hiệu lực tối đa 8 giờ. Mã cửa hàng và đơn trên URL chỉ chọn màn hình. API nghiệp vụ trả 401 nếu phiên thiếu hoặc hết hạn và 403 nếu người dùng thiếu quyền. Giữ `FINORA_ALLOW_PRINCIPAL_HEADER` tắt khi chạy web.

Chỉ chạy thử trên máy cục bộ với dữ liệu giả lập. Dùng SSO/OIDC và kiểm định phân quyền trước khi xử lý dữ liệu thật. Xem [cấu hình mẫu](.env.example). Đặt biến trong môi trường tiến trình, không đưa khóa vào tệp theo dõi bằng Git.

## Kiểm tra bản bàn giao

Đối chiếu `git rev-parse HEAD` với SHA trên form, tag (nếu có) và khung đầu phim trước khi dùng làm bằng chứng. Phim cũ chỉ minh họa bản trước. Đặc biệt, ORD-00655 đang **xin căn cứ, được đòi 0 đ**. Trạng thái web sẵn sàng không đảm bảo từng hồ sơ đã qua kiểm duyệt. Xem tiến độ theo cửa hàng, sau đó kiểm tra đúng phiên trong hồ sơ. Khi chưa có kết quả kiểm độc lập hợp lệ, vẫn xem được chứng từ và chưa thể ký.

## Testing

**Phân quyền theo cửa hàng.** Lê Hà mở **Phân quyền**, chọn **Phạm Minh Khoa** rồi kiểm tra các cửa hàng đã giao. Chọn **Cấp quyền** tại MCH-025 và xác nhận. Khoa tải lại trang để thấy cửa hàng mới. Lê Hà có thể **Thu hồi** tại cùng dòng. Phiên Khoa cũ không còn đọc được cửa hàng này ở yêu cầu kế tiếp. Chỉ cấp vai trò kế toán hiện hành, bao gồm quyền tham gia duyệt khi đúng quy tắc. Không chuyển quyền chủ hoặc quyền đồng ý sử dụng dữ liệu. [Đặc tả](docs/submission/api-spec.md) và [bài thử trên DB demo riêng](tests/frontend/store-access-browser.py).

Gói BTC gồm 40 merchant, 2.400 đơn giả lập, chốt 23:59:59 ngày 02/12/2026 giờ Việt Nam. Trong DB demo mới với cấu hình mặc định, Lê Hà sở hữu năm cửa hàng đã đăng ký. Mai phụ trách năm cửa hàng. Khoa phụ trách MCH-018 và MCH-011. DB đã có tài khoản giữ phân công cũ. Phạm vi cửa hàng và quyền thao tác được kiểm theo từng tài khoản. Kiểm riêng mức bao phủ của dữ liệu bằng [bài kiểm tra nhập 40 cửa hàng](tests/backend/acceptance/test_btc_ingest.py) và [bài kiểm tra mỗi đơn chỉ có một trạng thái](tests/backend/financial_intelligence/test_full_dataset_invariants.py), cùng chạy trong bộ pytest bên dưới. Dữ liệu dùng cho nghiệm thu, không dùng để suy ra tỷ lệ lỗi thị trường.

### Bốn tình huống

Sau khi đăng nhập, mở các đường dẫn tương đối dưới đây trên cùng máy chủ web bằng vai kế toán Nguyễn Thu Mai. Trong từng hồ sơ, xem **Đối chiếu → Hành trình → Chứng từ → Cách xử lý**. Đối chiếu số thực nhận với tiền hợp đồng và ngày phải về. Phí lấy theo hợp đồng hiệu lực. COD bắt đầu từ thời điểm đặt hàng, áp cut-off và lịch làm việc, cộng 7 ngày làm việc rồi 1 ngày làm việc ân hạn. Chỉ coi là quá hạn khi ngày chốt muộn hơn ngày hết ân hạn.

| Tình huống | Chứng từ và phép kiểm | Kết quả đúng và việc tiếp theo |
|---|---|---|
| MCH-011 · ORD-00373 · `/?shop=MCH-011&case=ORD-00373#workspace` · Ưu tiên tiền khách | Vào **Hồ sơ → Phát lại giao dịch** và bấm **Từng bước** hai lần. Ngày 14/09, PAY-000368 lúc 11:12:56 thu đủ. PAY-000369 lúc 11:15:56 có mã giao dịch khác. Đơn 931.000 đ, đã thu 1.862.000 đ, chưa thấy hoàn. STL-00203 và BNK-000512 cùng ghi 1.845.614 đ sau phí. Khớp lô vẫn có thể thu trùng. | `DUPLICATE_CAPTURE` → `refund_customer` **931.000 đ** theo tiền trả thừa. Bộ phận thanh toán kiểm giao dịch gốc và yêu cầu đang treo tại VNPAY trước khi đề nghị hoàn. Mai và Lê Hà duyệt độc lập vì ảnh hưởng sổ, kể cả dưới 1 triệu. |
| MCH-018 · ORD-00047 · `/?shop=MCH-018&case=ORD-00047#workspace` · COD quá hạn | PAY-000045 và SHP-000003 xác nhận J&T thu 436.000 đ. Trừ 17.540 đ còn 418.460 đ. Hẹn 14/09, hết ân hạn 15/09, chưa có chứng từ chuyển trả và sao kê phân bổ. | `COD_NOT_REMITTED` → `claim_cod` **418.460 đ**. Kế toán hỏi chứng từ chuyển tiền, một người có tên duyệt tra soát. Chưa ghi thu hồi. |
| MCH-018 · ORD-02186 · `/?shop=MCH-018&case=ORD-02186#workspace` · Chờ | PAY-002183 và SHP-000136, GHTK thu 134.000 đ trừ 13.010 đ. Đặt thứ Bảy 21/11 lúc 18:58, qua giờ chốt 17:00. Dời sang thứ Hai 23/11, cộng 7 ngày làm việc đến 02/12, hết ân hạn 03/12. | `IN_TRANSIT` → `wait_and_recheck`. **120.990 đ đang về**. Kế toán kiểm lại 04/12, không tra soát, không ghi thất thoát, không cần chữ ký cho việc chờ. |
| MCH-011 · ORD-00655 · `/?shop=MCH-011&case=ORD-00655#workspace` · Căn cứ tính phạt | Mở **Hồ sơ** và đối chiếu **Dòng bảng kê STL-00513-006** với **Đơn bán hàng ORD-00655**. Theo hợp đồng 146.100 đ, sổ và BNK-000518 ghi 131.100 đ. Ngày 25/09, khách nhận lúc 10:31:44, sớm 20 phút so với hẹn 10:51:44. Chưa có giờ bàn giao cho hãng. | `PAYOUT_NETTING` → `request_evidence` (`request_data`). **15.000 đ cần xác minh, 0 đ yêu cầu thu hồi**. Xin Shopee xác nhận mốc tính phạt, mức phạt, ngoại lệ và hạn khiếu nại. Ngày 02/12 là mốc kiểm lại. Chưa xác lập quyền đòi tiền. |

**Phạm vi bản thi.** [Phát lại giao dịch](src/backend/financial_intelligence/capture_replay.py#L13) chỉ đọc chứng từ đã chốt, có nhãn **Dữ liệu mô phỏng**. Dữ liệu không truyền trực tiếp từ cổng thanh toán. Xem lại không thay đổi số dư hoặc hồ sơ. Với khoản phạt của sàn, [Policy](docs/architecture/judges.md) đặt hai giả thuyết, Điều tra đối chiếu hai mốc riêng và Thu hồi chỉ chọn trong tập phương án đủ căn cứ. PDF quét được đọc cục bộ. Chính sách công khai tra theo danh mục GHN và GHTK. Chỉ các trường hợp phí, hoa hồng có đủ chứng từ và hai lượt ký mới cho phép ghi bản điều chỉnh sổ trong DB demo.

### Hai cửa hàng của chủ Lê Hà

Chọn **Dòng tiền → 28 ngày qua**, sau đó **Cải tiến vận hành → Xem phân tích**. Các số dưới đây là mốc kiểm trên DB mới khi AI tắt, trước khi chọn chiến lược.

| Cửa hàng | Dòng tiền 05/11–02/12 | Kết quả và lựa chọn VPBank |
|---|---|---|
| MCH-011 · Denim Dust Studio · `/?shop=MCH-011#owner` | Doanh số 21.090.000 đ, đã về 16.239.675 đ, trong hạn 3.614.346 đ. Thẻ phải hoàn đến ngày chốt còn 1.854.000 đ trên hai đơn. | Website · MoMo dùng sai biểu phí ở 2/7 đơn thuộc hai lô, lệch chi phí 4.264 đ. Đề xuất tính theo ngày hiệu lực. Sự cố đơn lẻ ở Shopee và TikTok vẫn nằm ở phần tài chính. |
| MCH-018 · Organic Góc Bếp · `/?shop=MCH-018#owner` | Doanh số 3.326.000 đ, đã về 1.802.268 đ, trong hạn 1.511.869 đ. Bảy đơn còn thiếu cần kiểm tra đến ngày chốt, tổng 1.853.890 đ. | Website · `/?shop=MCH-018#owner-prevention/WEB/plan` có 2/8 đơn OnePay thiếu 70.000 đ ở hai lô. Đề xuất tách phí giao hàng trên bảng kê. Kịch bản riêng về phí thẻ cho thấy mức giảm 17.653 đ nếu cả tám giao dịch đều dùng ghi nợ Napas tại Việt Nam, trước thuế, phí định kỳ và chuyển đổi. |

Kỳ tổng hợp của kênh MCH-011 là 02/09–02/12, MCH-018 là 01/09–01/12. Chỉ so các nhóm tương đồng. `process_change` là đổi quy trình, có thể vẫn giữ kênh. Với cả hai website, chỉ cân nhắc EcomPay khi thử trên cùng nhóm khách cho thấy tổng phí sau tích hợp thấp hơn hoặc tiền về sớm hơn, vẫn khớp được từng đơn. Chưa có báo giá hay SLA VPBank. Không gán phí của nhà cung cấp hiện tại cho VPBank. Tiền mặt không phải dịch vụ xử lý thanh toán bên thứ ba.

### Thử lại và kiểm biên

Dùng terminal thứ hai từ gốc repo. Trên Windows gán `$py = '.\.venv\Scripts\python.exe'` rồi thay `python` đầu mỗi dòng bằng `& $py`. Trên Bash chạy `source .venv/bin/activate`. Giữ tắt các cờ opt-in kiểm thử AI thật.

```bash
python -m pip install "pytest>=8"
python -B -m scripts.merchant_scenarios.build
python -B -m pytest -q
node tests/frontend/run.mjs
```

Lệnh build tái tạo riêng 52 tình huống, 56 đơn tổng hợp. Không gộp chúng vào gói chứng minh bốn ca. Phân biệt ca tự động, kiểm bằng giao diện và ca cần cấu hình thật.

| Phép thử | Điều kiện đạt |
|---|---|
| So phạm vi thời gian | `/api/owner/dashboard?merchant_id=MCH-018&period=28d` với phiên chủ Lê Hà trả `totals.overdue_vnd=0`. Thẻ thiếu đến ngày chốt vẫn có thể chứa đơn tháng 9. Không cộng hai phạm vi. |
| Hai giao dịch và một khoản hoàn | Kiểm theo mã giao dịch, số đã hoàn và trạng thái đang chờ. Không hoàn lần hai nếu đã đủ. Dùng các mẫu `docs/examples/receipts/` trên DB thử riêng. |
| Quyền và phiên bản | Chỉ thử ký ORD-00373 khi đề xuất qua kiểm tra độc lập và có chứng từ xác minh chưa yêu cầu hoàn. Mai mở **Hồ sơ → Đã xác minh chưa yêu cầu hoàn → Xem đề nghị hoàn**, chọn đúng từng giao dịch gốc, nhập **Mã phiếu tra soát** rồi bấm **Ký và gửi chủ duyệt**. API trả 403 `duplicate_signer` khi cùng tài khoản ký lại ở bước hai và 409 `approval_required` nếu bàn giao khi mới có một chữ ký. Trong **Hộp duyệt**, chủ kiểm tra đúng phiên bản và chọn **Duyệt và bàn giao** để xác nhận mô phỏng. Kiểm người ký và chứng từ theo từng phiên bản bằng `GET /api/merchants/MCH-011/cases/ORD-00373/audit?version=1` cho bản đầu. Trên 1.000.000 đ hoặc bất kỳ thay đổi sổ nào đều cần hai người khác nhau. |
| Cách ly và đồng ý | Dùng DB thử. Chủ mở **Quyền dữ liệu** → **Xem và cấp quyền** cho một mục đích → **Xem phạm vi dữ liệu** → **Thu hồi quyền**. Chỉ xem tên trường dự kiến và ngày chốt, không gửi doanh thu ra ngoài. Nút xem phạm vi biến mất sau khi rút. [Kiểm thử API](tests/backend/api/test_trust.py) xác nhận mã 403 → 200 → 403 khi chưa cấp, đã cấp và đã rút quyền, chặn mục đích khác và tách danh mục khi gán hai tài khoản cho hai cửa hàng khác nhau. |
| AI không khả dụng | Khi chạy `off` với DB mới, mở **Hồ sơ** của ORD-00373 để kiểm tra nguồn quy tắc, rồi xem **Cách xử lý** và trạng thái **Tạm dừng ký**. Không dùng `off` để chứng minh AI đã trả lời hay hồ sơ đã duyệt. |
| Mô phỏng | Bàn giao, trạng thái đối tác báo đã trả và tiền thực nhận là ba việc khác nhau. Chỉ ghi kết quả có chứng từ. Người dùng chọn danh tính demo, chưa phải cơ chế đăng nhập sản xuất. Finora không tự gửi yêu cầu, chuyển tiền, sửa sổ hoặc mở dịch vụ. |


Kênh WEB của MCH-018 có 23/30 đơn nhận đủ đúng hạn, MCH-011 có 22/24. Mẫu số gồm mọi đơn đủ điều kiện đã đến ngày phải nhận, kể cả chưa nhận hoặc còn thiếu. Tuổi nợ tính 0–5, 6–20 và trên 20 ngày làm việc sau ân hạn. Đơn đang về trong hạn không tính vào tuổi nợ. Xem [cách kiểm AI và kết quả đối chứng](docs/submission/evaluation.md).

## Kiến trúc và giới hạn

[Luồng đang chạy](docs/architecture/runtime.svg) · [Sơ đồ và căn cứ đo](docs/architecture/judges.md) · [Lộ trình sản xuất](docs/architecture/production.svg)

1. **Phát hiện** (Detect). [Engine](src/backend/financial_intelligence/) tính net, ngày và nghĩa vụ theo hợp đồng rồi ghép ghi có với từng đơn.
2. **Điều tra** (Investigate). [Điều tra](src/backend/investigation/) đối chiếu phản chứng, nêu điều chưa rõ và nguồn cần bổ sung.
3. **Thu hồi** (Recover). [Đề xuất](src/backend/recovery/) và [theo dõi](src/backend/resolution/) tách rõ hoàn khách, tra soát, sửa sổ và chờ. Người có quyền duyệt đúng bản. Bàn giao chỉ mô phỏng.
4. **Phòng ngừa & cải thiện** (Prevent & Improve). [Khuyến nghị](src/backend/prevention/) giúp chủ chọn biện pháp và kỳ đo. Khi so sánh VPBank, dùng chức năng trong snapshot BTC ngày 07/12/2026. Chưa biết phí hay cam kết thời gian.

Hai lớp nền dùng chung gồm [Policy](src/backend/policy_catalog/) & [Quản trị](src/backend/governance/) (quyền, đồng ý theo mục đích, kiểm tra, nhật ký) và [Dữ liệu](src/backend/data_integration/) & Engine (bản chốt, chứng từ, phép tính). [Web Node](src/frontend/) gọi [API Python](src/backend/api/) qua proxy. Chỉ [dịch vụ dữ liệu](src/database/) sở hữu SQLite. Ba tiến trình chạy trên một máy. Chưa đo tải cấp ngân hàng. Không có kết nối thực thi giao dịch hay chia sẻ doanh thu cho bên cấp vốn.
