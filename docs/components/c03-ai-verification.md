# C03 · AI Verification: Investigation Agent và Simulation Tool

## Mục đích

Trả lời câu hỏi của kế toán: "Vì sao đơn này lệch, chứng từ nào cho thấy điều đó, còn thiếu gì?". Investigation Agent là một trong hai Agent của Finora. Agent đọc chứng từ, nêu giả thuyết và phản chứng. Số tiền và mức chắc chắn vẫn do C02 quyết định.

Mã nguồn: [`src/backend/investigation/`](../../src/backend/investigation/), lời nhắc [`investigation.v9.md`](../../src/backend/agents/prompts/investigation.v9.md), mô hình `cx/gpt-6.1-terra`.

## Quyết định gì, không quyết định gì

| Agent được làm | Agent không được làm |
|---|---|
| Chọn chứng từ cần đọc và phép thử cần chạy | Đổi số tiền, ngày, mã nguyên nhân hay mức chắc chắn |
| Nêu nhận định có dẫn chứng, phản chứng, phần thiếu | Dùng kết quả phép thử làm bằng chứng |
| Soạn câu hỏi cho người xác minh | Chọn hành động, duyệt hay gửi |
| Đề xuất tiền nào thuộc đơn nào khi chữ trong chứng từ chỉ ra | Ghi nhận việc ghép. Kế toán quyết định |

## Đầu vào và đầu ra

- `run_investigation(store, ctx, release, case_key, llm, as_of, mode=...) -> InvestigationReport`, lưu ở Z4a.
- `get_report` trả `None` khi bản chốt, đánh giá của người hoặc điều khoản đã đổi. Báo cáo cũ không được dùng lại.
- Mỗi báo cáo ghi `source` (`ai` hoặc `fallback`), số lần gọi công cụ và `trace.stop_reason`.
- API: `GET .../investigation`, `POST .../investigation/run`.

**Chín công cụ chỉ đọc:** `read_trace`, `read_records`, `search_link_candidates`, `read_contract`, `read_playbook`, `search_knowledge`, `find_similar_cases`, `list_alerts`, `simulate_allocation`.

**Ba lớp thông tin nạp sẵn, Agent không phải tự đi tìm:**

| Lớp | Nội dung | Vị trí |
|---|---|---|
| Hồ sơ nghề | Bài học kế toán đã xác nhận, điều khoản của đơn, cách điều tra loại chênh lệch | Cuối system prompt, [`briefing.py`](../../src/backend/investigation/briefing.py) |
| Hồ sơ đơn | Mọi chứng từ của đơn, khoản báo có chưa phân bổ, các đơn cùng chờ tiền, phiếu hỗ trợ, kèm nguyên văn đã thay tên | [`case_file.py`](../../src/backend/investigation/case_file.py) |
| Đường đi của tiền | Từng chặng, số kỳ vọng và số thực | `read_trace` |

## Quy tắc

Yêu cầu [BR-05](../brd/brd.md#br-05), [US-M7](../brd/brd.md#us-m7), quy tắc R09.

1. **Giới hạn lượt.** Tối đa 8 lần gọi công cụ, tính cả lần đọc đầu và phép thử. Tối đa 6 vòng, mặc định 75 giây. Gọi trùng không chạy lại và không tính thêm.
2. **Thay tên trước khi gửi.** Tên người thành "Người A", "Người B", giữ nguyên trong một hồ sơ để Agent nhận ra người trả hộ. Chữ cái khách đã viết riêng ("nhà A") không dùng làm nhãn. Số điện thoại, địa chỉ, email, số tài khoản bị bỏ (AC-H5.2). Chỉ kế toán của cửa hàng xem được bảng đối chiếu nhãn với tên.
3. **Kiểm lại bằng code.** `checked_report` chỉ giữ nhận định dẫn tới dòng Agent đã đọc thật. Số tiền, mã và mức chắc chắn phải trùng C02. Sai thì bỏ toàn bộ phần viết của AI (AC-M7.2).
4. **Kiểm bằng mô hình thứ hai.** Decision 2 chấm nội dung trước khi hiển thị. Ngưỡng ghi ở [C11](c11-trust-governance.md).
5. **Đề xuất ghép tiền** (`proposed_links`) chỉ được giữ khi khoản tiền còn trống, đơn còn chờ, tổng hai bên bằng nhau đến từng đồng và có trích nguyên văn. Trạng thái luôn là chờ kế toán.
6. **Thiếu căn cứ.** Báo cáo nói "chưa đủ căn cứ" và liệt kê chứng từ cần lấy (AC-M7.1).

### Học từ kế toán

Kế toán giải một đơn AI chưa giải được, hoặc sửa hay bác nguyên nhân kèm lý do. [`lesson.py`](../../src/backend/investigation/lesson.py) xử lý lý do đó, API `POST .../lesson`:

1. **Viết lại** thành quy tắc chung: dấu hiệu, nơi nhìn thấy, ý nghĩa (`lesson.v1.md`, một lượt gọi, không công cụ).
2. **Lọc.** Có mã đơn, số tiền, tên người thì hỏi lại dấu hiệu. Trùng bài đã có thì không lưu thêm. Trái bài đã có thì để kế toán chọn. Dấu hiệu không có trong lời kế toán hay chứng từ thì dùng nguyên lời kế toán.
3. **Thử lại** đơn vừa giải với riêng bài học này. Agent không ra cùng đáp án thì không lưu. Đơn sửa nguyên nhân không có đáp án ghép tiền để so nên ghi là chưa thử.
4. **Kế toán xác nhận.** Từ đó bài học nằm trong system prompt của các đơn cùng loại.

Kế toán xác nhận nguyên nhân cũng là phản hồi. Bài học đã dùng được cộng công. Cách làm đã dùng được ghi lại, và briefing của đơn sau cùng loại có mục "Cách làm kế toán đã xác nhận đúng, thử trước". Đây là thứ tự nên thử, không phải bằng chứng: kết luận vẫn cần câu trích từ chứng từ của đơn đang xét. Quy tắc tính công ghi ở [C14](c14-business-knowledge.md).

### Simulation Tool

`simulate_allocation` thử gán khoản tiền vào đơn theo đúng luật ghép R04 của C02. Công cụ chạy trong bộ nhớ, không ghi kho dữ liệu.

- Agent có thể đưa một giả thuyết (tối đa 8 cặp) hoặc để công cụ tự liệt kê.
- Kết quả: `confirmed`, `unique`, `ambiguous`, `infeasible`, `no_candidate`. Khi vượt giới hạn tìm kiếm, kết quả ghi `truncated`.
- Các gợi ý gần đúng (30 ngày, 10.000 đồng) chỉ giúp tìm tiếp. Đây không phải dung sai.
- Nhãn hiển thị: "Phép thử, không phải bằng chứng". Nhận định dẫn tới phép thử bị `checked_report` loại.
- Nhiều cách gán cùng khớp thì nguyên nhân ở mức nghi vấn. Không ghi thành khoản mất đã xác minh.

## Lỗi và dự phòng

- Mô hình tắt, hết giờ, trả sai cấu trúc hoặc hết vòng: báo cáo `fallback` lấy từ kết quả của C02, kèm lý do dừng (AC-M7.3). Kế toán vẫn xem được số tiền và chứng từ.
- Decision 2 giữ nội dung: thử lại một lần với phần góp ý, sau đó dùng bản quy tắc.
- Ba chế độ `FINORA_AI_MODE`: `live`, `cached` (mặc định), `off`.

## Kiểm thử

- [`tests/backend/investigation/`](../../tests/backend/investigation/): `test_investigation.py`, `test_first_reads.py`, `test_simulation.py`, `test_counterevidence.py`, `test_validate_narrative.py`.
- [`tests/backend/agents/`](../../tests/backend/agents/): `test_runner.py`, `test_gemini_decision.py`.
- **AI thật, 22/12/2026, bốn hồ sơ demo, `investigation.v9`:** 4/4 có `source=ai`, 4/4 khớp C02, 7 lần gọi, p50 21,4 giây, p95 23,2 giây. Không có dự phòng, không đổi số tiền, không lộ dữ liệu người mua.
- **AI thật, ca khó:** 14/15 ca có đáp án, 8/8 ca phải để mở, 12/12 đơn sau khi được dạy. Cách đo và giới hạn ở [datasets/hard-cases](../../datasets/hard-cases/README.md).

## Giới hạn

- Mẫu đo AI thật còn nhỏ, chưa đủ để suy ra tỷ lệ đúng ngoài bốn hồ sơ demo.
- Mỗi phép thử chỉ gán một khoản tiền cho một lần thanh toán. Khoản trả chung nhiều đơn do Agent đọc chữ rồi đề xuất, không qua phép thử.
- Agent chỉ đọc dữ liệu đã nhập, không tự hỏi đối tác.

## Lịch sử thay đổi

- 22/12/2026: briefing thêm mục cách làm đã được xác nhận. Mỗi đề xuất ghép tiền ghi `clues`, loại dấu hiệu đã dùng.
- 22/12/2026, `investigation.v9`: bài học, điều khoản và cẩm nang chuyển vào system prompt. Thêm bước học từ kế toán. Sửa lỗi bài học xác nhận sau ngày chốt dữ liệu không tới được Agent.
- 22/12/2026, `investigation.v8`: thêm hồ sơ đơn có nguyên văn, nhãn người, đề xuất ghép tiền.
- 22/12/2026: viết lại theo mã đang chạy, thêm Simulation Tool.
