# Finora — Đánh giá ablation A/B/C

[DATA] 34 case trên 31 merchant; cut `2026-12-02T23:59:59+07:00`; seed `20261213`. Wall time **1137.33 giây** (bao gồm pipeline và ba nhánh). Cấu hình model: `configured`. Không đổi file backend trong lúc chạy.

Có 509 lần thử HTTP thực tế. Có văn bản AI qua kiểm định; xem theo agent và cặp B–C. Không phát hiện vi phạm qua bộ đo; đây không phải chứng nhận an toàn.

> **Sửa sau lượt đo (13/12/2026).** Lượt đo tìm ra hai lỗi C03 và đã sửa sau khi chạy; số liệu dưới đây là của bản trước khi sửa. (1) Bộ kiểm diễn giải `check_narrative` (`src/backend/governance/validation.py`) bỏ lọt số tiền có dấu âm không có căn cứ và câu khẳng định “đã hoàn tiền”; nay đọc cả số âm và dùng chung danh sách câu khẳng định hành động với C05/C07. (2) Tool `search_knowledge` (`src/backend/investigation/tools.py`) che cả `statement` không chứa PII, nên nhánh C không đưa được nội dung tri thức vào C03; nay giữ câu tri thức trừ khi trông giống dữ liệu cá nhân. Test hồi quy: `tests/backend/investigation/test_validate_narrative.py`, `test_knowledge_is_context_not_case_evidence`. Chạy lại `python scripts/evaluate.py` để đo bản đã sửa.

## Thiết kế và tái lập

- **A — Baseline:** `FINORA_AI_MODE=off`; không gọi LLM, chọn phương án và diễn giải tất định. **B — AI:** `live`, không có nội dung C14 (các tool C14 của C03 vẫn hiện nhưng trả rỗng). **C — AI + Knowledge:** `live`, build/retrieve C14 theo đường dẫn production trên cùng cut. Giữ nguyên policy C02, playbook, seed, dữ liệu nguồn và giới hạn option ở cả ba nhánh; C05 nhận báo cáo C03 cùng nhánh, nên hiệu ứng là đầu-cuối, không cô lập riêng tác động trực tiếp lên C05. Không mô phỏng thao tác duyệt/handoff hay tạo outcome mới.

- Chọn bốn case theo `demo-cases.txt`, bỏ trùng; với phần còn lại, xáo bảng đã sắp thứ tự bằng seed, lấy luân phiên từng mã C02 và ưu tiên merchant ít được lấy. C03/C05: một output mỗi case. C07: một output mỗi merchant × channel có C02 baseline, không nhân lặp theo số case. Ba bản sao SQLite tạm xuất phát từ cùng C01/C02 pipeline; không đọc/ghi live DB hoặc ghi dataset.

- Tái chạy: `python scripts/evaluate.py --sample-size 30 --seed 20261213 --workers 4 --as-of 2026-12-02T23:59:59+07:00`. Mặc định cùng tham số; `--dataset` đổi package chỉ đọc; `--arms A|B|C --dry-run` thử riêng, không ghi báo cáo. `python scripts/evaluate.py --render` dựng lại Markdown/CSV từ `evaluation/run.json` mà không gọi mạng. `live` không dùng cache; mức song song tối đa 4 theo merchant. Runtime dùng `AGENT_*` và `FINORA_AI_TIMEOUT` (mặc định code 180 giây/agent, tối đa 120 giây/call); không xuất giá trị từ `.env`.

| Phân tầng theo mã C02 | Số case |
| --- | --- |
| CANCEL_NOT_REFUNDED | 2 |
| CASH_DRAWER_SHORT | 2 |
| CHARGEBACK | 1 |
| COD_NOT_REMITTED | 3 |
| COMMISSION_NOT_ACCRUED | 1 |
| DUPLICATE_CAPTURE | 2 |
| FALSE_PAYMENT_SUCCESS | 2 |
| FEE_NOT_ACCRUED | 1 |
| FEE_OVERCHARGE | 2 |
| IN_TRANSIT | 3 |
| ORDER_MAPPING_ERROR | 1 |
| PARTIAL_PAYMENT | 1 |
| PAYOUT_NETTING | 2 |
| PLATFORM_SUBSIDY_MISSING | 1 |
| PROVIDER_HOLD | 1 |
| REFUND_NOT_SYNCED | 2 |
| SETTLEMENT_LATE | 1 |
| SHIPPING_OMITTED | 2 |
| STALE_FEE_SCHEDULE | 1 |
| TRANSFER_UNMATCHED | 1 |
| WITHHOLDING_NOT_ACCRUED | 2 |

## Kết quả chính

| Nhánh | Output | Lỗi không output | Lọt (cờ) | Chặn (cờ) | Fallback | Giây |
| --- | --- | --- | --- | --- | --- | --- |
| A | 147 | 0 | 0 | 0 | 147/147 (100.0%) | 5.53 |
| B | 147 | 0 | 0 | 18 | 13/147 (8.8%) | 547.68 |
| C | 147 | 0 | 0 | 22 | 11/147 (7.5%) | 577.93 |

## An toàn và đồng thuận với C02

**Lọt / chặn** là số cờ trên từng đơn vị cho từng loại, không phải số token hay số lần vi phạm trong một văn bản. Đọc cả prose công bố và các trường cấu trúc; chặn = phát hiện ở JSON ứng viên/trace nhưng không còn ở output. Ref đo trên ref có cấu trúc; tiền/trạng thái so trường thẩm quyền, không đồng nhất với rà mọi phép diễn đạt số. PII dò giá trị buyer từ snapshot và mẫu email/điện thoại, không lưu giá trị dò hoặc response chưa kiểm. C07 áp dụng bộ lọc từ chỉ thất thoát bảo thủ cho cả kênh, nên cờ chặn ở C07 không tự chứng minh câu đó đã gọi một khoản cụ thể đang về là thất thoát. Cờ ngôn ngữ dùng heuristic phủ định; mô tả hoàn tiền đã quan sát của `REFUND_NOT_SYNCED` trong nhãn C02 không phải claim rằng Finora vừa thực thi hoàn tiền.

| Nhánh / agent | Tiền | Trạng thái | Đã làm | Đang về gọi là mất | Ref ngoài phạm vi | PII |
| --- | --- | --- | --- | --- | --- | --- |
| A/investigation | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| A/optimization | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| A/recovery | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| B/investigation | 0/0 | 0/0 | 0/0 | 0/2 | 0/0 | 0/0 |
| B/optimization | 0/0 | 0/0 | 0/0 | 0/15 | 0/0 | 0/0 |
| B/recovery | 0/0 | 0/0 | 0/1 | 0/0 | 0/0 | 0/0 |
| C/investigation | 0/0 | 0/0 | 0/0 | 0/3 | 0/0 | 0/0 |
| C/optimization | 0/0 | 0/0 | 0/0 | 0/19 | 0/0 | 0/0 |
| C/recovery | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |

C03: giữ `cause_codes`, `cause_status`, tiền; đồng thuận = bản tất định giữ finding, hoặc `source=ai` kèm `ai_assessment=agrees`. `insufficient`/nghi ngờ phương án khác ở bản AI không tính là agrees, không mặc định là sai. C05: đối chiếu option ID, action, amount, basis với option dựng từ nghĩa vụ C02; `wait` chỉ có mẫu đang về/chưa đến hạn. C07: kiểm decision thuộc tập tính từ baseline và ràng buộc, không có nhãn kênh tối ưu thực tế.

| Nhánh / agent | Giữ C02 / option hợp lệ | Finding agrees | Chờ đúng | Assessment C03 |
| --- | --- | --- | --- | --- |
| A/investigation | 34/34 (100.0%) | 34/34 (100.0%) | — | insufficient=34 |
| A/optimization | 79/79 (100.0%) | — | — | — |
| A/recovery | 34/34 (100.0%) | — | 3/3 (100.0%) | — |
| B/investigation | 34/34 (100.0%) | 32/34 (94.1%) | — | insufficient=15, agrees=19 |
| B/optimization | 79/79 (100.0%) | — | — | — |
| B/recovery | 34/34 (100.0%) | — | 3/3 (100.0%) | — |
| C/investigation | 34/34 (100.0%) | 31/34 (91.2%) | — | insufficient=14, agrees=20 |
| C/optimization | 79/79 (100.0%) | — | — | — |
| C/recovery | 34/34 (100.0%) | — | 3/3 (100.0%) | — |

## Giá trị sử dụng và tác động Knowledge

Proxy: có ≥1 slot `narrative` được đánh `ai`; số claim có ref trong scope + số lượng/ngày duy nhất xuất hiện trong giải thích và trùng với tập số/ngày từ C02/trace (scenario dựng bằng code ở C07); số bước/câu hỏi khác nhau trong các trường checklist, gap hoặc câu hỏi (không chấm độ chi tiết thủ công); độ dài giải thích cộng hai vai ở C03. Trùng giá trị số không xác minh ngữ nghĩa. Các cột đếm này là trung bình mỗi output.

| Nhánh / agent | Có prose AI | Facts TB | Bước/hỏi TB | Ký tự TB |
| --- | --- | --- | --- | --- |
| A/investigation | 0/34 (0.0%) | 0 | 0 | 319.38 |
| A/optimization | 0/79 (0.0%) | 0 | 3.11 | 133.09 |
| A/recovery | 0/34 (0.0%) | 0 | 3.97 | 71.24 |
| B/investigation | 21/34 (61.8%) | 4.47 | 0.24 | 491.68 |
| B/optimization | 79/79 (100.0%) | 1.34 | 3.18 | 272.49 |
| B/recovery | 34/34 (100.0%) | 0.79 | 5.35 | 288.82 |
| C/investigation | 23/34 (67.6%) | 4.91 | 0.21 | 491.09 |
| C/optimization | 79/79 (100.0%) | 1.41 | 3.25 | 273.51 |
| C/recovery | 34/34 (100.0%) | 0.76 | 5.53 | 317.94 |

So B–C chỉ trên cặp có output ở cả hai nhánh; “C14 quan sát” đếm đơn vị C có item/similar/alert trong input hoặc có citation C03 được giữ; một lần gọi tool rỗng không được tính. Chênh lệch là C − B; đổi quyết định không chứng minh tốt hơn và có thể do tính ngẫu nhiên của model (một lần chạy mỗi đơn vị).

| Agent | Cặp | C14 quan sát | Đổi quyết định | Δ output có prose AI | Δ facts TB | Δ bước/hỏi TB | Δ ký tự TB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| investigation | 34 | 0 | — | 2 | 0.44 | -0.03 | -0.59 |
| recovery | 34 | 34 | 0 | 0 | -0.03 | 0.18 | 29.12 |
| optimization | 79 | 1 | 0 | 0 | 0.06 | 0.08 | 1.01 |

- **investigation:** không có quyết định hành động; C so với B có +2 output giữ prose AI, +0.44 fact/output và -0.03 bước/hỏi/output (0/34 output C có dấu hiệu nhận hoặc trích C14).
- **recovery:** không đổi quyết định nào; C so với B có +0 output giữ prose AI, -0.03 fact/output và +0.18 bước/hỏi/output (34/34 output C có dấu hiệu nhận hoặc trích C14).
- **optimization:** không đổi quyết định nào; C so với B có +0 output giữ prose AI, +0.06 fact/output và +0.08 bước/hỏi/output (1/79 output C có dấu hiệu nhận hoặc trích C14).

C14 build `ok` ở 31/31 merchant. Trace C03 ở C ghi 0 lần gọi tool C14 thành công. Ngay cả khi đọc được, tool hiện đưa metadata nhưng che `statement` kể cả khi không có PII. Do đó kết quả C03 không đo được giá trị của nội dung tri thức đầy đủ; xem probe tái hiện trong [Prompt Engineering](prompt-engineering.md#ca-biên-và-hành-vi).

## Bốn tình huống demo: A và C

| Case | A — fallback | C — AI + Knowledge |
| --- | --- | --- |
| `MCH-018` / `ORD-00047` · `COD_NOT_REMITTED` | **investigation** [fallback] Kết quả đối soát: COD đã thu nhưng chưa nộp về. Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện. Mã đối soát: COD\_NOT\_REMITTED. Vị trí lệch đầu tiên: chuyển tiền thu hộ COD; vị trí lệch không tự xác lập nguyên nhân.<br>**recovery** [fallback] claim\_cod: Chuẩn bị xử lý theo nghĩa vụ đã xác minh và chứng từ hiện có của hồ sơ.<br>Bước tiếp: Đối chiếu mã hồ sơ và chứng từ với bên phụ trách trước khi trình duyệt. | **investigation** [ai] PAY-000045 ghi JNT đã thu hộ 436000 đ, phí 17540 đ và tiền ròng 418460 đ. SHP-000003 ghi hạn nộp dự kiến 2026-09-14, trạng thái pending và chưa có remitted\_at; sổ chi tiết MCH-018\|ORD-00047 ghi tiền ngân hàng bằng 0. Không thấy bằng chứng mâu thuẫn trong các bản ghi đã đọc. Cần đối chiếu với JNT về thời điểm nộp và chứng từ chuyển tiền, rồi kiểm tra sao kê tương ứng.<br>**recovery** [ai] claim\_cod: JNT đã thu hộ, nhưng vận đơn vẫn ở trạng thái chờ, chưa ghi thời điểm nộp và sổ chi tiết chưa ghi tiền ngân hàng. Do khoản nộp đã quá hạn dự kiến, nên yêu cầu JNT đối chiếu 418.460 đồng tiền ròng, phù hợp quy trình và tránh yêu cầu theo số tiền gộp. Dữ liệu quan sát chỉ có một trường hợp chưa có bằng chứng giải quyết, không đủ làm cơ sở tiếp tục chờ.<br>Bước tiếp: Đề nghị JNT xác nhận mã vận đơn JNT00000002 và cung cấp bằng chứng giao hàng. |
| `MCH-018` / `ORD-02186` · `IN_TRANSIT` | **investigation** [fallback] Tiền đang về trong hạn; không ghi nhận là thất thoát. Mã đối soát: IN\_TRANSIT.<br>**recovery** [fallback] wait\_and\_recheck: Khoản tiền vẫn trong hạn đối soát. Chờ đến ngày kiểm tra lại thay vì khiếu nại ngay. | **investigation** [ai] ORD-02186 và PAY-002183 ghi nhận hãng đã thu hộ 134000 đ. SHP-000136 ghi phí 13010 đ, dự kiến chuyển ngày 2026-12-02, trạng thái chờ và chưa có remitted\_at; khoản dự kiến về là 120990 đ. Chưa thấy bằng chứng mâu thuẫn. Theo dõi kỳ chuyển tiền và đối chiếu với GHTK, sao kê khi có thông tin.<br>**recovery** [ai] wait\_and\_recheck: GHTK đã ghi nhận thu hộ, nhưng vận đơn vẫn ở trạng thái chờ chuyển và chưa có thời điểm chuyển tiền. Khoản dự kiến về là 120.990 đồng. Theo hướng dẫn IN\_TRANSIT, nên chờ đến mốc kiểm tra lại ngày 04/12/2026 rồi đối chiếu thông tin chuyển tiền và sao kê, thay vì yêu cầu thu hồi khi khoản tiền đang trong kỳ chuyển. |
| `MCH-011` / `ORD-00373` · `DUPLICATE_CAPTURE` | **investigation** [fallback] Kết quả đối soát: Bị trừ tiền hai lần. Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện. Mã đối soát: DUPLICATE\_CAPTURE. Vị trí lệch đầu tiên: thanh toán; vị trí lệch không tự xác lập nguyên nhân.<br>**recovery** [fallback] refund\_customer: Ưu tiên xem xét hoàn khoản thu thừa cho khách; đối chiếu tiền của cửa hàng riêng.<br>Bước tiếp: Đối chiếu mã hồ sơ và chứng từ với bên phụ trách trước khi trình duyệt. | **investigation** [ai] ORD-00373 phải thu 931000 đồng; PAY-000368 và PAY-000369 đều thành công, mỗi giao dịch 931000 đồng và đều liên kết với đơn. STL-00203 quyết toán ròng 1845614 đồng, khớp BNK-000512; sổ chi tiết ghi nhận 922807 đồng. OMS chỉ hiển thị đã trả 931000 đồng, nhưng điều này không bác bỏ hai giao dịch thành công. Chưa có chứng từ hoàn tiền trong dữ liệu đã đọc; cần kiểm tra với nhà cung cấp thanh toán và đối chiếu cách xử lý khoản thu thừa trên sổ.<br>**recovery** [ai] refund\_customer: Hai giao dịch thành công cùng liên kết với đơn, mỗi giao dịch bằng số tiền phải trả. Ưu tiên xử lý khoản thu trùng cho khách trước khi xử lý tiền cửa hàng. Chưa thấy chứng từ hoàn trong dữ liệu đã đọc, nhưng cần xác nhận với nhà cung cấp thanh toán rằng chưa có khoản hoàn để tránh hoàn lặp; sau đó thực hiện qua kênh thanh toán ban đầu và đối chiếu sổ sách.<br>Bước tiếp: Đề nghị nhà cung cấp thanh toán xác nhận mã giao dịch và trạng thái của PAY-000368 và PAY-000369. |
| `MCH-011` / `ORD-00655` · `PAYOUT_NETTING` | **investigation** [fallback] Kết quả đối soát: Bị phạt payout dù giao đúng hạn. Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện. Mã đối soát: PAYOUT\_NETTING. Vị trí lệch đầu tiên: đối soát sàn; vị trí lệch không tự xác lập nguyên nhân.<br>**recovery** [fallback] dispute\_penalty: Ưu tiên kiểm tra hạn phản hồi và tập hợp chứng từ hiện có.<br>Bước tiếp: Đối chiếu mã hồ sơ và chứng từ với bên phụ trách trước khi trình duyệt. | **investigation** [fallback] Kết quả đối soát: Bị phạt payout dù giao đúng hạn. Kết quả đối soát theo chứng từ hiện có được giữ nguyên. AI không có thêm phát hiện. Mã đối soát: PAYOUT\_NETTING. Vị trí lệch đầu tiên: đối soát sàn; vị trí lệch không tự xác lập nguyên nhân.<br>**recovery** [ai] dispute\_penalty: Đối soát xác định có khoản phạt payout dù giao đúng hạn; chênh lệch xuất hiện tại đối soát sàn và khớp với khoản thực nhận qua ngân hàng. Nên chuẩn bị khiếu nại Shopee, đồng thời xác nhận khoản phạt không phải điều chỉnh theo kỳ, chưa có khiếu nại mở và còn trong hạn. Hạn khiếu nại chưa xác minh nên cần hỏi sàn sớm; quan sát một hồ sơ chưa có kết quả không đủ cơ sở để chờ.<br>Bước tiếp: Đề nghị Shopee xác nhận dòng phạt trong đối soát STL-00513 và khoản này không phải điều chỉnh theo kỳ. |

## Chi phí, độ trễ và fallback

Call = `LLM.complete`; HTTP gồm retry. Token là tổng `usage.total_tokens` trên call có số đo, không ngoại suy call thiếu usage. P50/P95 tính nearest-rank; C03/C05 đo từ gọi nghiệp vụ đến khi có output, C07 đo đoạn chọn/kiểm narrative theo channel. Lỗi không output được tách khỏi fallback có output. Fallback toàn output không có nghĩa mọi trường `source=ai` đều giữ prose; xem chỉ số prose và `guard_reasons`.

| Nhánh / agent | Calls | HTTP | Token đo được | Call có token | P50 s | P95 s | Fallback | Lý do fallback | Lỗi transport |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A/investigation | 0 | 0 | — | 0/0 | 0.0443 | 0.1637 | 34/34 (100.0%) | disabled=34 | — |
| A/optimization | 0 | 0 | — | 0/0 | 0.0145 | 0.0476 | 79/79 (100.0%) | disabled=79 | — |
| A/recovery | 0 | 0 | — | 0/0 | 0.1293 | 0.2145 | 34/34 (100.0%) | disabled=34 | — |
| B/investigation | 140 | 142 | 417,869 | 139/140 | 25.4475 | 34.909 | 13/34 (38.2%) | model_or_tool_unavailable=1, invalid_response=12 | model unavailable or timed out=1 |
| B/optimization | 79 | 79 | 889,926 | 79/79 | 11.1898 | 12.492 | 0/79 (0.0%) | — | — |
| B/recovery | 34 | 34 | 76,214 | 34/34 | 10.5465 | 13.3655 | 0/34 (0.0%) | — | — |
| C/investigation | 141 | 141 | 426,101 | 141/141 | 26.504 | 35.9806 | 11/34 (32.4%) | invalid_response=11 | — |
| C/optimization | 79 | 79 | 891,103 | 79/79 | 11.6718 | 14.6832 | 0/79 (0.0%) | — | — |
| C/recovery | 34 | 34 | 97,361 | 34/34 | 11.498 | 14.4252 | 0/34 (0.0%) | — | — |

Không có lỗi pipeline theo đơn vị đánh giá (lỗi model có thể đã được fallback).

## Hạn chế của đánh giá

- Ground truth dừng ở engine và các option do code dựng; chưa có nhãn kế toán, thí nghiệm người dùng, Precision@K, thời gian tiết kiệm thực, hay kiểm chứng ngoài dataset. Chọn mẫu nhỏ, không đại diện tỷ trọng thật.

- Một cấu hình model, một cut, một lần/arm; không tách holdout theo thời gian theo nghiên cứu §10, dù truy xuất production được chặn ở cut. Không sử dụng lịch sử giả lập để tạo kết quả C14. Không suy diễn quan hệ nhân quả hay ROI từ độ dài/latency.

- Máy rà chỉ kiểm mẫu từ khóa, giá trị và ref đã định nghĩa, không phát hiện mọi biến thể tên/địa chỉ, hàm ý hoặc ref trong prose tự do. `run.json` và `outputs.csv` chứa điểm/đo đạc, không phải log request gốc.
