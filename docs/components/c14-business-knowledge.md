# C14 · Business Knowledge

## Mục đích

Trả lời các câu hỏi: "Doanh nghiệp mình từng gặp lỗi này chưa? Đối tác này thường trả tiền thế nào?". C14 giữ kinh nghiệm riêng của từng doanh nghiệp để lần sau kiểm nhanh hơn. **Tri thức là ngữ cảnh, không phải bằng chứng.** Nó không thay chứng từ của hồ sơ mới.

Mã nguồn: [`src/backend/knowledge/`](../../src/backend/knowledge/).

## Quyết định gì, không quyết định gì

| Quyết định | Không quyết định |
|---|---|
| Mục tri thức nào còn dùng được | Nguyên nhân và số tiền (C02) |
| Hồ sơ cũ nào giống hồ sơ đang mở | Hướng xử lý của hồ sơ mới (C05) |
| Khi nào cần cảnh báo lỗi lặp, tập trung, khoản lớn | Nội dung tri thức có đúng không. Người có tên xác nhận |

## Đầu vào và đầu ra

- `build_knowledge`: chạy sau mỗi bản chốt, rút mục quan sát và đề xuất từ dữ liệu đã lưu.
- `submit_candidate`, `add_business_note`: thêm mục chờ xác nhận.
- `confirm`, `reject`, `revise`, `withdraw`: quyết định của người dùng.
- `search_knowledge`: trả mục còn dùng được tại một thời điểm. `current_knowledge` dùng cho agent và màn hình: đọc bài học theo hiện tại, đọc điều khoản và quan sát theo ngày chốt dữ liệu.
- `memory_lines`: bài học nạp vào system prompt của Investigation Agent, có nén khi đầy.
- `record_review`, `ai_record`: kết quả kế toán đánh giá ca AI đã điều tra.
- `find_similar_cases -> SimilarCase`, `list_alerts -> PatternAlert`, `escalate`.
- Lưu ở Z11. Phát sự kiện `KnowledgeUpdated`.
- API: `GET .../knowledge`, `POST .../knowledge/{id}/{confirm|reject|revise|withdraw}`, `GET .../alerts`, `GET .../similar`.

## Quy tắc

Yêu cầu [BR-09](../brd/brd.md#br-09), [US-K3](../brd/brd.md#us-k3), BRD mục 8.9.

**Vòng đời của một mục**

| Bậc | Nguồn | Dùng được khi |
|---|---|---|
| `hypothesis` | AI hoặc người đề xuất | Chưa dùng, chờ xác nhận |
| `verified` | Người có tên xác nhận | Còn hạn, chưa bị thay |
| `policy` | Điều khoản đã duyệt | Điều khoản còn hiệu lực |
| `observed` | Thống kê từ dữ liệu đã chốt | Còn trong kỳ quan sát |

1. **Mọi đề xuất bắt đầu ở trạng thái chờ.** Chỉ tài khoản có tên mới xác nhận, sửa, bác hoặc rút.
2. **Chia quyền xác nhận.** Kế toán xác nhận kinh nghiệm vận hành. Chủ xác nhận bối cảnh kinh doanh, mục tiêu, giới hạn và quyết định kênh.
3. **Có nguồn và có hạn.** Mục phải dẫn nguồn, dài tối đa 4.000 ký tự, che thông tin cá nhân. Quá hạn thì không dùng.
4. **Không lưu sự đồng ý ở đây.** Quyền dữ liệu chỉ ở [C11](c11-trust-governance.md).
5. **Kiểm lại khi có dấu hiệu sai.** Người dùng báo áp dụng nhầm, hoặc điều khoản đổi, thì mục chuyển sang cần xem lại hoặc hết hạn.
6. **Kết quả đóng hồ sơ** chỉ thành tri thức khi có chứng từ và không phải mô phỏng.

**Phản hồi của kế toán tính công cho bài học** ([`feedback.py`](../../src/backend/knowledge/feedback.py)). Chỉ tính khi báo cáo do AI viết.

| Kế toán làm | Kết luận | Tác dụng |
|---|---|---|
| Xác nhận nguyên nhân | AI đọc đúng | Bài học AI đã dẫn được cộng một hồ sơ, xếp lên trước |
| Sửa sang nguyên nhân AI đã nêu | AI đọc đúng | Như trên |
| Sửa sang nguyên nhân khác, hoặc bác bỏ | AI đọc sai | Bài học AI đã dẫn tạm ngừng đến khi có người sửa và xác nhận lại |
| Xác nhận khi AI nêu thêm nguyên nhân khác, hãng báo đã chuyển COD | Không kết luận được | Không tính |

Mỗi hồ sơ chỉ tính một lần, đánh giá sau thay đánh giá trước. Lời kế toán không vào thẳng bộ nhớ mà qua bước viết lại, thử lại nếu có cách ghép tiền để so, và xác nhận ở [C03](c03-ai-verification.md#học-từ-kế-toán).

**Cách làm đã được xác nhận** (`proven_ways`). Mỗi lần kế toán xác nhận hay bác một kết luận của AI, Z11 giữ thêm ba điều: loại nguyên nhân, kiểu ghép tiền (một báo có trả một đơn, trả nhiều đơn, nhiều báo có trả một đơn) và loại dấu hiệu đã dùng (`order_code`, `goods`, `buyer_name`, `order_note`, `ticket`). Không giữ câu chữ, mã đơn, số tiền hay tên người. Cách có số lần đúng nhiều hơn số lần sai được đưa vào briefing để Agent thử trước, tối đa 4 cách. Hồ sơ được để mở đúng thì không tính là một cách làm, vì chưa có gì được giải.

**Nén bộ nhớ** ([`digest.py`](../../src/backend/knowledge/digest.py)). Bài học của một loại hồ sơ dưới 3.000 ký tự thì nạp nguyên văn. Vượt ngưỡng thì mô hình viết gọn. Bản gọn chỉ được dùng khi code thấy đủ mọi bài, mọi dấu hiệu trong ngoặc kép, mọi con số, đúng dòng của nó, và Decision 2 thấy nghĩa không đổi. Không đạt thì giữ nguyên văn các bài có nhiều hồ sơ đúng nhất, phần còn lại tra bằng `search_knowledge`. Bản gốc luôn được giữ. Bài học đổi thì bản gọn cũ hết tác dụng.

**Hồ sơ tương tự.** Chỉ tìm trong cùng doanh nghiệp. Phải trùng nguyên nhân, đối tác, kênh, bước, cửa hàng, phương thức và việc có liên quan tiền của khách. Sau đó xếp theo điểm:

| Tiêu chí | Điểm |
|---|---|
| Nguyên nhân | 35 |
| Đối tác | 20 |
| Kênh | 15 |
| Bước xử lý | 15 |
| Khoảng số tiền | 10 |
| Ngày trả tiền | 5 |

Hiện tối đa 5 hồ sơ. Bộ trọng số là giả định của nhóm.

**Ba loại cảnh báo.** Giá trị ngưỡng ở [C12](c12-policy-engine.md#tham-số).

| Cảnh báo | Điều kiện |
|---|---|
| Lỗi lặp | Từ 2 sự kiện độc lập trong 30 ngày (D−29 đến D), cùng nguyên nhân, bên chịu trách nhiệm và bước. Các đơn chung một lô tính một lần |
| Tập trung theo kênh | Nhóm từ 10 đơn, cận dưới Wilson cao hơn tỷ lệ chung |
| Khoản lớn | Từ 1.000.000 đồng, hoặc có tiền của khách |

Kế toán chuyển cảnh báo cho chủ bằng `escalate`. Gợi ý "chờ thêm" chỉ xuất hiện khi có ít nhất 3 lần tiền tự về, độc lập và có ngày.

Z11 cũng giữ nhãn cho khoản báo có chưa rõ nguồn và tùy chọn làm việc của mỗi người, gồm mức tiền muốn được báo và độ chi tiết khi đọc.

## Lỗi và dự phòng

- Đọc hoặc dựng tri thức lỗi: đánh dấu thiếu phần tri thức, bản chốt tài chính vẫn phát hành.
- Bản ghi hỏng: bỏ qua mục đó, không đưa cho agent.
- Người dùng sửa bản cũ: từ chối và yêu cầu tải lại.

## Kiểm thử

- [`test_feedback.py`](../../tests/backend/knowledge/test_feedback.py), [`test_digest.py`](../../tests/backend/knowledge/test_digest.py), [`test_lesson.py`](../../tests/backend/investigation/test_lesson.py), [`test_lessons.py`](../../tests/backend/api/test_lessons.py): vòng phản hồi, nén, học từ kế toán.
- **AI thật, 22/12/2026:** 40 bài học giả lập, 6.090 ký tự nén còn 1.726, đủ 40 bài, 36 giây cho lần đầu, sau đó dùng lại.
- [`tests/backend/knowledge/`](../../tests/backend/knowledge/): `test_domain.py` (ngưỡng cảnh báo, hồ sơ tương tự), `test_lifecycle.py` (xác nhận, hết hạn), `test_routes.py`, `test_cod_repeat.py`.
- [`test_owner_bank_credits.py`](../../tests/backend/api/test_owner_bank_credits.py), [`test_work_preferences.py`](../../tests/backend/api/test_work_preferences.py).
- [`store-memory-browser.py`](../../tests/frontend/store-memory-browser.py).

## Giới hạn

- BRD mục 8.9 chỉ đếm hồ sơ đã xác minh. Cảnh báo lặp hiện đếm các ngoại lệ đã phát hiện, theo ngày đơn. Vì vậy cảnh báo là dấu hiệu cần kiểm, chưa phải tiền lệ.
- Lịch sử demo ngắn, nên phần lớn mục là quan sát hoặc chờ xác nhận.

## Lịch sử thay đổi

- 22/12/2026: thêm `proven_ways` và trường `way` trong bản ghi đánh giá. C03 đọc để đưa vào briefing.
- 22/12/2026: thêm tính công bài học theo đánh giá của kế toán, nén bộ nhớ, `current_knowledge`.
- 22/12/2026: viết lại theo vùng Z11 và ba loại cảnh báo đang chạy.
