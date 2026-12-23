# C03 · AI Verification: Investigation Agent và Simulation Tool

## Mục đích

Trả lời câu hỏi của kế toán: "Vì sao đơn này lệch, chứng từ nào cho thấy điều đó, còn thiếu gì?". Investigation Agent là một trong hai Agent của Finora. Agent đọc chứng từ, nêu giả thuyết và phản chứng. Số tiền và mức chắc chắn vẫn do C02 quyết định.

Mã nguồn: [`src/backend/investigation/`](../../src/backend/investigation/), lời nhắc [`investigation.v12.md`](../../src/backend/agents/prompts/investigation.v12.md), mô hình `cx/gpt-6.1-terra`.

## Quyết định gì, không quyết định gì

| Agent được làm | Agent không được làm |
|---|---|
| Chọn chứng từ cần đọc và phép thử cần chạy | Đổi số tiền, ngày, mã nguyên nhân hay mức chắc chắn |
| Nêu nhận định có dẫn chứng, phản chứng, phần thiếu | Dùng kết quả phép thử làm bằng chứng |
| Soạn câu hỏi cho người xác minh | Chọn hành động, duyệt hay gửi |
| Đề xuất tiền nào thuộc đơn nào khi chữ trong chứng từ chỉ ra | Ghi nhận việc ghép. Kế toán quyết định |

## Đầu vào và đầu ra

- `run_investigation(store, ctx, release, case_key, llm, as_of, mode=...) -> InvestigationReport`, lưu ở Z4a.
- `get_report` trả `None` khi bản chốt, trạng thái phản đối hoặc xác minh của người, hoặc điều khoản đã đổi. Báo cáo cũ không được dùng lại. Xác nhận lại cùng dữ kiện thì báo cáo vẫn còn hiệu lực.
- Mỗi báo cáo ghi `source` (`ai` hoặc `fallback`), số lần gọi công cụ và `trace.stop_reason`.
- API: `GET .../investigation`, `POST .../investigation/run`.

**Chín công cụ chỉ đọc:** `read_trace`, `read_records`, `search_link_candidates`, `read_contract`, `read_playbook`, `search_knowledge`, `find_similar_cases`, `list_alerts`, `simulate_allocation`.

**Ba lớp thông tin nạp sẵn, Agent không phải tự đi tìm:**

| Lớp | Nội dung | Vị trí |
|---|---|---|
| Hồ sơ nghề | Bài học kế toán đã xác nhận, điều khoản của đơn, cách điều tra loại chênh lệch | Cuối system prompt, [`briefing.py`](../../src/backend/investigation/briefing.py) |
| Hồ sơ đơn | Chứng từ của đơn, khoản báo có chưa phân bổ, các đơn cùng chờ tiền, phiếu hỗ trợ, kèm nguyên văn đã thay tên. Tối đa 32 bản ghi và 14.000 byte. Chứng từ không có ở đây chưa chắc là không tồn tại, Agent có thể đọc thêm bằng công cụ | [`case_file.py`](../../src/backend/investigation/case_file.py) |
| Đường đi của tiền | Từng chặng, số kỳ vọng và số thực | `read_trace` |

## Quy tắc

Yêu cầu [BR-05](../brd/brd.md#br-05), [US-M7](../brd/brd.md#us-m7), quy tắc R09.

1. **Giới hạn lượt.** Tối đa 8 lần gọi công cụ, tính cả lần đọc đầu và phép thử. Tối đa 6 vòng, mặc định 75 giây. Đây là hạn của một lượt chạy, lượt nghĩ lại có hạn riêng. Gọi trùng không chạy lại và không tính thêm.
2. **Thay tên trước khi gửi.** Tên người thành "Người A", "Người B", giữ nguyên trong một hồ sơ để Agent nhận ra người trả hộ. Chữ cái khách đã viết riêng ("nhà A") không dùng làm nhãn. Số điện thoại, địa chỉ, email, số tài khoản bị bỏ (AC-H5.2). Chỉ kế toán của cửa hàng xem được bảng đối chiếu nhãn với tên.
3. **Kiểm lại bằng code.** `checked_report` chỉ giữ nhận định dẫn tới dòng Agent đã đọc thật. Số tiền, mã và mức chắc chắn phải trùng C02. Sai thì bỏ toàn bộ phần viết của AI (AC-M7.2).
4. **Kiểm bằng mô hình thứ hai.** Decision 2 chấm nội dung trước khi hiển thị. Nó nhận nhận định, câu trích, tối đa 12 cách ghép và bài học của cửa hàng. Nhận định có vẻ chứa thông tin cá nhân thì không gửi. Vì sao cần: [output-check](../quality/output-check.md). Ngưỡng ghi ở [C11](c11-trust-governance.md).
5. **Đề xuất ghép tiền** (`proposed_links`) chỉ được giữ khi khoản tiền còn trống, đơn còn chờ, tổng hai bên bằng nhau đến từng đồng, **đối soát lại không báo hỏng** (`fails`) và có trích nguyên văn hoặc giờ giao dịch. Trạng thái luôn là chờ kế toán. Cửa hàng chưa có điều khoản hợp đồng thì không đối soát lại được: kết quả là `not_possible` với lý do `no_contract_terms`, đề xuất vẫn được giữ và lý do đó hiện trên màn hình.
6. **Thiếu căn cứ.** Báo cáo nói "chưa đủ căn cứ" và liệt kê chứng từ cần lấy (AC-M7.1).

### Tiền từ hãng vận chuyển và sàn

Hãng và sàn trả sau khi trừ phí, gộp nhiều đơn, và trừ luôn tiền hoàn hoặc cước hàng trả của đơn khác. Khi chưa có bảng kê, [`scope.py`](../../src/backend/investigation/scope.py) cho Agent biết mỗi chứng từ góp bao nhiêu vào khoản sắp về:

| Chứng từ | Góp vào khoản tiền về | Trường Agent thấy |
|---|---|---|
| Đơn chờ chuyển khoản | Số tiền đơn | `amount_vnd` |
| Đơn hãng thu hộ hoặc sàn giữ tiền | Số thực nhận sau phí | `due_vnd` |
| Hoàn tiền đã xong của đơn khác | Trừ số đã hoàn | `taken_off_vnd` |
| Đơn COD bị trả về | Trừ cước của hãng | `taken_off_vnd` |

- Chỉ khoản ghi tên đúng đối tác đó mới trả được các đơn này. Sai thì đề xuất bị loại với lý do `payer_does_not_fit`.
- Agent phải đề xuất đủ cả đơn lẫn khoản bị trừ. Còn chênh một đồng không có chứng từ thì để ngỏ và xin bảng kê.
- Khoản hoàn đã nằm trong bảng kê trước không được trừ lần nữa.

### Chưa chọn được thì nói cần chứng từ nào

Khi còn để ngỏ, [`settle.py`](../../src/backend/investigation/settle.py) ghi thêm `trace.settling` vào báo cáo. Phần này chạy bằng code, không gọi mô hình và không chọn hộ.

| Trường | Nội dung |
|---|---|
| `ways` | Mỗi cách ghép đủ tiền: đơn được trả, khoản bị trừ, và mã sẽ thấy trên chứng từ nếu cách đó đúng (`tell`) |
| `gap` | Khi không cách nào đủ tiền: cách gần nhất và số còn thiếu chưa có chứng từ |
| `holder`, `ask` | Ai đang giữ chứng từ (người chuyển, hãng, sàn) và câu cần hỏi |

Ví dụ GHN chuyển 199.600 đ, có hai đơn cùng thực nhận 245.100 đ và hai đơn hoàn cùng cước 45.500 đ. Màn hình hiện bốn cách và câu "Xin GHN bảng kê của khoản 199.600 đ". Đây là điểm khác biệt của Finora, căn cứ ở [khoảng trống của sản phẩm hiện nay](../brd/research/investigation-gap.md).

### Kho kinh nghiệm của Agent

Mỗi cửa hàng có kho riêng, lưu ở [C14](c14-business-knowledge.md). Mô hình không nhớ gì giữa hai lần chạy, nên code nạp kho vào system prompt của từng đơn ([`briefing.py`](../../src/backend/investigation/briefing.py)).

| Lớp | Lấy từ đâu | Agent dùng thế nào |
|---|---|---|
| Bài học | Lời kế toán, có người xác nhận. Bài học về cách ghép tiền phải giải lại được ca gốc trước | Hiểu cách ghi riêng của cửa hàng. Kèm số hồ sơ bài đó đã giúp đúng |
| Cách làm đã đúng | Tự ghi khi kế toán đồng ý hoặc bác kết luận: loại chênh lệch, kiểu ghép, dấu hiệu đã dùng (mã đơn, tên hàng, ghi chú, phiếu, giờ) | Thử cách này trước. Chỉ nạp khi số lần đúng nhiều hơn số lần sai |
| Ca tương tự | Hồ sơ cũ cùng cửa hàng | Tra khi cần qua `find_similar_cases` |
| Điều khoản, cẩm nang | Hợp đồng chủ đã duyệt, danh mục nguyên nhân | Biết phí, hạn và chứng từ phải xin |

Kho chỉ chỉ chỗ cần nhìn. Kết luận vẫn cần chứng từ của chính đơn đang xét, và cách ghép vẫn phải đối soát lại. Kế toán bác kết luận thì bài học đã dùng tạm ngừng.

### Học từ kế toán

Kế toán giải một đơn AI chưa giải được, hoặc sửa hay bác nguyên nhân kèm lý do. [`lesson.py`](../../src/backend/investigation/lesson.py) xử lý lý do đó, API `POST .../lesson`:

1. **Viết lại** thành quy tắc chung: dấu hiệu, nơi nhìn thấy, ý nghĩa (`lesson.v3.md`, một lượt gọi, không công cụ). Nếu Agent đã làm đơn này trước đó, lập luận cũ được đặt cạnh lời kế toán để nêu Agent bỏ sót gì (`missed`).
2. **Lọc.** Có mã đơn, số tiền, tên người thì hỏi lại dấu hiệu. Trùng bài đã có thì không lưu thêm. Trái bài đã có thì để kế toán chọn. Dấu hiệu không có trong lời kế toán hay chứng từ thì dùng nguyên lời kế toán.
3. **Giải lại** đúng đơn đó với riêng bài học này, đáp án được giấu. Agent phải ra cùng cách ghép với kế toán. Ra khác hoặc vẫn để ngỏ thì không lưu (`not_helpful`). AI không trả lời thì báo chưa kiểm được và cũng không lưu (`not_tested`).
4. **Kế toán xác nhận.** Từ đó bài học nằm trong system prompt của các đơn cùng loại, và rút lại được.

Đơn sửa nguyên nhân không có đáp án ghép tiền để so, nên bài học đó được gửi xác nhận với `check: unchecked`.

**Không lưu luật đoán.** Lời như "lấy đơn cũ hơn" hay "ghép đại" không phải dấu hiệu. `lesson.v3` bỏ phần đó và thêm câu "Nếu hai đơn cùng có dấu hiệu này thì để ngỏ". Mô hình không được huấn luyện lại: thứ thay đổi là bài học.

**Vì sao không có bước luyện trên đơn giả lập.** Bản trước cho Agent luyện tám đơn tự tạo. Chạy đối chứng với lời kế toán ghi rõ dấu hiệu, có hay không có bước này đều đúng 12/12 đơn cùng kiểu và 6/6 đơn dễ nhầm. Bước đó không đổi kết quả nên đã bỏ.

Kế toán xác nhận nguyên nhân cũng là phản hồi. Bài học đã dùng được cộng công. Cách làm đã dùng được ghi lại, và briefing của đơn sau cùng loại có mục "Cách làm kế toán đã xác nhận đúng, thử trước". Đây là thứ tự nên thử, không phải bằng chứng: kết luận vẫn cần câu trích từ chứng từ của đơn đang xét. Quy tắc tính công ghi ở [C14](c14-business-knowledge.md).

### Simulation Tool: mỗi cách ghép là một giả thuyết

Cộng đủ tiền chưa phải là đúng. [`recheck.py`](../../src/backend/investigation/recheck.py) đặt cách ghép vào một bản sao sổ của cửa hàng rồi **chạy lại toàn bộ đối soát C02**. Khoản của hãng và sàn được dựng thành bảng kê theo hợp đồng để so phí. Một lần chạy mất khoảng 1 mili giây trên bộ ca khó.

| Kết quả `closes` khi | Lý do bác (`problems`) |
|---|---|
| Mỗi đơn nhận thêm đúng số dự kiến và trạng thái tiền xác định được | `order_still_open` |
| Tổng tiền hai bên bằng nhau từng đồng | `totals_differ` |
| Phí khớp hợp đồng của hãng, sàn | `payout_differs_from_contract` |
| Không đơn nào khác tăng phần tiền còn mở | `other_order_worse` |
| Các phép kiểm toàn vẹn sổ vẫn đạt | `books_do_not_balance` |

Thiếu điều khoản hợp đồng (`no_contract_terms`) cho kết quả `not_possible`: chưa kiểm được, không phải bị bác.

Kiểm ở bốn lúc:

1. **Trước khi suy luận.** Code tìm hết các cách ghép đủ tiền trong giới hạn bên dưới, đối soát từng cách (tối đa 300) rồi đưa cho Agent. Danh sách dài hơn 12 cách thì rút gọn và ghi rõ còn bao nhiêu cách (`also_possible`), để Agent không hiểu nhầm là đã hết.
2. **Khi Agent thử.** `simulate_allocation` nhận một giả thuyết tối đa 8 cặp và trả thêm mục `reconciliation`.
3. **Khi Agent đề xuất.** Cách ghép không khép được sổ bị loại với lý do `does_not_reconcile`. Mọi đề xuất bị loại thì Agent được nghĩ lại một lần, kèm lý do.
4. **Khi Agent bỏ ngỏ** và không có đề xuất nào bị loại. Code xét tối đa 300 cách. Nếu trong các cách khép sổ chỉ một cách trả đúng mọi đơn mà nội dung khoản tiền nêu mã, code hỏi lại một lần (`left_open`): ghép, hoặc trích lời chống lại. Code không tự ghép hộ. Agent vẫn được để ngỏ.

Mỗi cách trong danh sách kèm dấu hiệu do code đọc sẵn, để Agent so các cách với nhau: mã đơn được nêu mà cách này có trả (`named`), mã được nêu mà cách này không trả (`named_elsewhere`), và phiếu của từng đơn (`tickets`). Code chỉ nhận mã khi nội dung có trọn phần số của mã đơn, ít nhất ba chữ số. Mã viết tắt do Agent đọc. Lớp kiểm thứ hai nhận tối đa 12 cách cùng những dấu hiệu này, do code lập riêng cho nó.

Kết quả nằm ở `checks.recheck`: `status`, các đơn thay đổi, `others_tried`, `others_close` là số cách khác đã thử và số cách cũng khép được, `others_left` là số cách chưa thử. Màn hình hiện ở dòng "Đối soát lại".

**Đối soát lại bác được cách sai, không chọn được giữa hai cách cùng khép.** Trên bộ ca thử, mọi đáp án đúng đều khép được, và nhiều cách khác cũng vậy. Khi đó chữ trong chứng từ, người chuyển hoặc giờ giao dịch phải quyết định. Không có thì để ngỏ.

- Không có giả thuyết thì công cụ tự liệt kê trả gộp (một khoản, tối đa ba đơn), trả nhiều lần (tối đa ba khoản, một đơn) và khoản của hãng, sàn sau phí, có trừ tối đa hai khoản hoàn hoặc cước hàng trả. Mã ở [`ways.py`](../../src/backend/investigation/ways.py).
- Kết quả liệt kê: `confirmed`, `unique`, `ambiguous`, `infeasible`, `no_candidate`. Vượt giới hạn tìm kiếm thì ghi `truncated`.
- Các gợi ý gần đúng (30 ngày, 10.000 đồng) chỉ giúp tìm tiếp. Đây không phải dung sai.
- Phép thử chạy trong bộ nhớ, không ghi kho dữ liệu, không phát hành và không phải bằng chứng. Nhận định dẫn tới phép thử bị `checked_report` loại.

**Kế toán thấy cả các cách khác, không chỉ cách AI chọn.** Khung "Các cách ghép đủ tiền" hiện từng cách kèm kết quả đối soát lại, kể cả khi AI đã đề xuất. Chỉ có một cách và AI đã chọn cách đó thì không cần khung này. Mỗi cách khác có nút "Chọn cách này thay", và lý do kế toán ghi được đưa qua các bước học ở trên. Khung hiện sẵn 6 cách, bấm để xem thêm tới 30 cách, và ghi số cách chưa hiện. Khung chỉ dành cho một nhóm tiền của hồ sơ. Phép thử với 17 hóa đơn cùng số tiền kiểm rằng không cách nào biến mất.

### So giờ in bill với giờ nhận tiền

Khách tại quầy thường chỉ ghi "CK". Khi nhiều bill cùng số tiền, [`timing.py`](../../src/backend/investigation/timing.py) so giờ tạo bill (`initiated_at`) với giờ giao dịch trên sao kê (`transaction_at`):

| Quy tắc | Ý nghĩa |
|---|---|
| Bill in sau khi tiền đã về quá 2 phút | Loại, không ai trả bill chưa có |
| Bill chờ lâu hơn mọi khoản cửa hàng từng nhận cùng kênh | Tạm loại, chỉ khi đã có ít nhất 20 khoản để so. Còn lại đúng một bill thì Agent được đề xuất bill đó dù nội dung không ghi gì. Đây là dấu hiệu, không phải bằng chứng: khách vẫn có thể trả trễ bất thường, nên bill bị loại vẫn hiện và kế toán chọn được |
| Xét cả nhóm khoản tiền cùng số, khoản này chỉ còn đúng một bill | Đề xuất, kế toán xác nhận |
| Khoản này vẫn có thể thuộc từ hai bill | Để ngỏ, không chọn bill gần nhất |

Sao kê không có giờ thì phần này không chạy. Giờ và chữ trái nhau thì để ngỏ.

## Lỗi và dự phòng

- Mô hình tắt, hết giờ, trả sai cấu trúc hoặc hết vòng: báo cáo `fallback` lấy từ kết quả của C02, kèm lý do dừng (AC-M7.3). Kế toán vẫn xem được số tiền và chứng từ.
- Decision 2 cho điểm rủi ro từ 0,35 đến dưới 0,80 (`review`): Agent được làm lại một lần với phần góp ý, vẫn không đạt thì dùng bản quy tắc. Từ 0,80 trở lên thì chặn ngay, không làm lại.
- Ba chế độ `FINORA_AI_MODE`: `live`, `cached` (mặc định), `off`.

## Kiểm thử

- [`tests/backend/investigation/`](../../tests/backend/investigation/): `test_investigation.py`, `test_first_reads.py`, `test_simulation.py`, `test_counterevidence.py`, `test_validate_narrative.py`, `test_ways.py`, `test_lesson.py`, `test_recheck.py`, `test_timing.py`.
- [`tests/frontend/settle-browser.py`](../../tests/frontend/settle-browser.py): khung "Các cách ghép đủ tiền" trên màn hình, 1366 và 390 px.
- [`tests/backend/agents/`](../../tests/backend/agents/): `test_runner.py`, `test_gemini_decision.py`.
- **AI thật, 23/12/2026, bốn hồ sơ demo, `investigation.v12`:** nguồn AI 4/4, đồng thuận với bộ tính 4/4, Decision 2 cho đạt 4/4. Trung vị 13,9 giây, p95 17,3 giây.
- **AI thật, 80 ca khó, 23/12/2026, `investigation.v12`, một lượt:** 35/38 ca có đáp án, 42/42 ca phải để ngỏ, không ghép sai ca nào. Gồm [45 ca từ nguồn](../../datasets/sourced-cases/README.md) (15/17 và 28/28), [12 ca tại quầy](../../datasets/counter-cases/README.md) (6/6 và 6/6), [23 ca nhóm viết](../../datasets/hard-cases/README.md) (14/15 và 8/8).
- **Học từ kế toán:** 0/12 đơn cùng kiểu trước khi dạy, 12/12 sau khi kế toán giải thích một đơn, 6/6 đơn trông giống được để ngỏ. Chạy lại năm lượt: trước khi dạy 0/60 lượt, sau khi dạy 60/60 lượt, đơn trông giống để ngỏ đúng 30/30 lượt. Khi lời giải thích cẩu thả, kèm luật đoán như “lấy đơn cũ hơn cho nhanh”: 10/12, 6/6 để ngỏ, không ghép sai. Finora bỏ luật đoán khi viết lại, và không lưu bài học ghép tiền chưa giải lại được đơn gốc.

## Giới hạn

- Mẫu đo AI thật còn nhỏ, chưa đủ để suy ra tỷ lệ đúng ngoài bốn hồ sơ demo.
- Phép ghép cơ bản xét một khoản cho một lần thanh toán. Trả gộp, trả nhiều lần và khoản sau phí được đối soát lại khi Agent nêu giả thuyết nhiều cặp, hoặc khi công cụ tự liệt kê, tối đa ba đơn và hai khoản trừ.
- Đối soát lại không phân biệt được hai cách ghép cùng khép sổ.
- Khoản gộp trên ba đơn hoặc trừ trên hai khoản thì công cụ không liệt kê. Trường hợp đó cần bảng kê của đối tác.
- Agent chỉ đọc dữ liệu đã nhập, không tự hỏi đối tác.

## Lịch sử thay đổi

- 23/12/2026, `investigation.v12`, `recheck-v4`, `case-file-v2`: mục tiêu là cùng một hồ sơ thì lượt nào cũng ra cùng kết quả. Thêm dấu hiệu cạnh từng cách ghép, phiếu của mọi đơn đang tranh cùng khoản tiền, câu hỏi lại khi bỏ ngỏ thiếu lý do (`left_open`). Lời trích đúng nguyên văn vẫn được dùng làm căn cứ ghép khi chỉ phần lập luận quanh nó bị bác. Danh sách "Còn thiếu" trên màn hình ghi bên giữ bằng tiếng Việt.
- 23/12/2026, `briefing-v4`: playbook gửi cho Agent tách `evidence_on_file` (hồ sơ đã có, kèm ref, không kèm giá trị) khỏi `evidence_checklist` (còn phải xin). Trước đó Agent thấy checklist đòi `tracking_no` nhưng không được cấp trường này, nên ở ORD-00047 đã đề nghị J&T cung cấp mã vận đơn có sẵn. Bảng ánh xạ ở [C12](c12-policy-engine.md#playbook).
- 23/12/2026: lập luận gửi Decision 2 kèm phép so sánh (`relation`) bên cạnh giá trị. Trước đó câu "giao trước 10:51" chỉ gửi đi mốc 10:51, nên lớp kiểm hiểu là giờ giao sai và giữ nhầm báo cáo ORD-00655 đúng.
- 23/12/2026: `checks.payer` đổi tên thành `checks.name_check`. Tên cũ trùng quy tắc che thông tin người mua nên bị che trên đường ra, làm trang chứng từ không mở được khi có đề xuất ghép. Khoản bị trừ hiện ở dòng "Trừ của", tách khỏi "Trả cho".
- 23/12/2026, `investigation.v11`, `recheck-v3`, `settle-v2`, `timing-v1`, `lesson.v3`: mỗi cách ghép là giả thuyết, phải đối soát lại cả cửa hàng trên bản sao. Thêm so giờ bill với giờ nhận tiền. Bỏ ca luyện tập, `practice.v1` và `refine.v1`. Phản hồi của `POST .../lesson` bỏ `learned`, `practice`, thêm `not_tested`. Các dòng cũ hơn dưới đây nói về bản trước.
- 23/12/2026, `settle-v1`: khi chưa chọn được, báo cáo đặt mọi cách ghép đủ tiền cạnh nhau, nêu chứng từ phân định và người đang giữ (`trace.settling`). Bộ ca nguồn mở rộng lên 45 ca, chỉ giữ cửa hàng bán lẻ.
- 23/12/2026, `investigation.v10`, `ways-v2`: đề xuất được cả khoản COD và khoản sàn sau phí, trả gộp, trừ hoàn tiền và cước hàng trả của đơn khác. Decision 2 nhận thêm lập luận và câu hỏi `match`. Đã thử cho mô hình đọc lại lần hai mà không thấy đề xuất cũ: không bắt thêm lỗi nào, làm mất ca giải đúng, nên bỏ.
- 23/12/2026: thêm bước luyện tập trước khi lưu bài học (`practice.v1`, `refine.v1`), `lesson.v2` so với lập luận cũ. Phản hồi của `POST .../lesson` thêm `learned`, `practice`, `missed`. Sửa bộ lọc tên người hiểu nhầm "ghi chú Combo B" là tên người. Đo thêm ca dựng từ nguồn đã công bố.
- 22/12/2026: briefing thêm mục cách làm đã được xác nhận. Mỗi đề xuất ghép tiền ghi `clues`, loại dấu hiệu đã dùng.
- 22/12/2026, `investigation.v9`: bài học, điều khoản và cẩm nang chuyển vào system prompt. Thêm bước học từ kế toán. Sửa lỗi bài học xác nhận sau ngày chốt dữ liệu không tới được Agent.
- 22/12/2026, `investigation.v8`: thêm hồ sơ đơn có nguyên văn, nhãn người, đề xuất ghép tiền.
- 22/12/2026: viết lại theo mã đang chạy, thêm Simulation Tool.
