# Làm việc với subagent · Kiến trúc v2

**Dùng ở phiên sau.** Phiên 17/12 chỉ viết tài liệu, chưa giao việc.

## 1. Cách giao

- **Một subagent cho một trụ giá trị hoặc một lớp nền.** Danh sách ở §4.
- **Mô hình:** Codex CLI, `cx/gpt-6.3-astra` qua 9router (cổng 20129). Kiểm tên mô hình trên 9router trước khi chạy. Cách gọi, cờ và khởi động 9router theo memory `codex-subagent-ninerouter`.
- **Reasoning effort:** Claude chọn theo độ khó, gợi ý ở §4. Phần tính tiền, quyền và chính sách dùng `xhigh`.
- **Tự do tối đa.** Prompt nêu **mục tiêu, bối cảnh, bất biến, tiêu chí chất lượng**. Không áp dàn ý, không giới hạn số trang, không chỉ định cách nghiên cứu. Subagent được tự đọc mã, tài liệu, dataset, tự tra nguồn công khai (bật web search), tự chạy lệnh đọc và test để kiểm chứng. Subagent có quyền phản biện brief và đề xuất khác nếu chứng minh được tốt hơn.
- **Giới hạn cứng duy nhất:** chỉ ghi vào file đầu ra của mình. Không sửa mã, không sửa tài liệu khác, không commit. Ý kiến về phần khác ghi vào mục "Đề nghị cho module khác" trong file của mình.
- **Chạy song song được.** Prompt ghi rõ: "các agent khác viết file khác cùng lúc, không dừng lại khi thấy file mới". Nêu đường dẫn đầu ra của mọi agent.

## 2. Mục tiêu chung đưa vào mọi prompt

> Viết thiết kế chi tiết (L2 v2) cho phần được giao của Finora, đủ để một đội kỹ sư triển khai lên production cho doanh nghiệp Việt Nam thật và để kế toán, chủ doanh nghiệp tin dùng. Chỉ một thước đo: **chất lượng sản phẩm cuối cùng** — đúng nghiệp vụ thực tế, chính xác về tiền và pháp lý, tối ưu vận hành, an toàn, kiểm chứng được. Bạn tự quyết cách làm. Mọi khẳng định về nghiệp vụ, pháp lý, đối tác phải có nguồn hoặc ghi rõ là giả định cần xác minh. Dataset BTC chỉ là bộ kiểm thử, không phải nguồn luật.

**Đọc bắt buộc cho mọi agent:** [kiến trúc v2](../../architecture/finora-architecture-v2.md), [brief](00-brief.md), [bản gộp 16/12](../../architecture/finora-final-architecture.md), file giao việc của mình. Phần còn lại agent tự chọn.

## 3. Claude review thế nào

Claude đọc từng bản, đối chiếu chéo và ghi nhận xét vào `review-<số>.md` cùng thư mục.

| Tiêu chí | Câu hỏi review |
|---|---|
| Đúng nghiệp vụ | Kế toán Việt Nam có làm đúng như vậy không? Ví dụ có thực tế không? |
| Đúng tiền | Có đường nào làm sai số, cộng trùng, bù trừ sai bên, báo khớp khi lệch? |
| Đúng pháp lý | Văn bản dẫn có đúng số hiệu, hiệu lực? Có khẳng định thiếu nguồn? |
| Ranh giới | Có ghi vào dữ liệu module khác, tự cấp quyền, gọi AI trong M1? |
| Production | Chạy được với nhiều tenant, nhiều kỳ, dữ liệu trễ, sửa tệp, mất kết nối? Có SLO, chi phí? |
| Kiểm chứng | Mỗi yêu cầu có phép thử đạt/trượt cụ thể? |
| Nhất quán | Tên sự kiện, bảng, trạng thái khớp kiến trúc v2 và các module khác? |
| Đọc được | Người mới hiểu trong một lần đọc? Không lặp quy tắc đã sở hữu ở module khác? |

**Vòng làm:** bản nháp → Claude review → một vòng sửa do chính agent đó → Claude sửa tay phần nhỏ còn lại và chốt. Không lặp review quá hai vòng. Sau khi đủ các phần, một agent duy nhất rà nhất quán toàn bộ (`99-consistency.md`).

## 4. Danh sách giao việc

| File | Phần | Đầu ra | Effort gợi ý |
|---|---|---|---|
| [01-detection.md](01-detection.md) | Trụ Detection · M1 Reconciliation | `docs/components-v2/m1-reconciliation.md` | xhigh |
| [02-investigation.md](02-investigation.md) | Trụ Investigation · M2 | `docs/components-v2/m2-investigation.md` | high |
| [03-resolution-tracking.md](03-resolution-tracking.md) | Trụ Resolution + Tracking · M3 Case Resolution | `docs/components-v2/m3-case-resolution.md` | xhigh |
| [04-improvement.md](04-improvement.md) | Trụ Prevention & Improvement · M4 | `docs/components-v2/m4-improvement.md` | high |
| [05-business-memory.md](05-business-memory.md) | Trụ Business Memory · M5 Business Knowledge | `docs/components-v2/m5-business-knowledge.md` | high |
| [06-grounding.md](06-grounding.md) | Nền Grounding · F2 Policy | `docs/components-v2/f2-policy-grounding.md` | xhigh |
| [07-data-runtime.md](07-data-runtime.md) | Nền Data + Orchestration · F1, F4 | `docs/components-v2/f1-data-platform.md`, `docs/components-v2/f4-runtime.md` | high |
| [08-trust-experience.md](08-trust-experience.md) | Nền Trust + Experience · F3, E1 | `docs/components-v2/f3-trust.md`, `docs/components-v2/e1-experience.md` | xhigh |

**Thứ tự gợi ý.** Chạy 01, 03, 06 trước (lõi tiền, vòng đời ca, căn cứ). Các phần khác phụ thuộc hợp đồng của ba phần này nhưng có thể chạy song song nếu chấp nhận một vòng chỉnh nhất quán.
