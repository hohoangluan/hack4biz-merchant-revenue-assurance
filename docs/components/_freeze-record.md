# Finora — Bản ghi chốt Component Design L2

**Ngày chốt:** 12/12/2026 · **Phạm vi:** C01–C13 trong `docs/components/` · **Nguồn L0–L1:** `finora-system-overview.md` v1.1

**Trạng thái:** Đã chốt hợp đồng liên component ở mức L2: owner, tên hợp đồng, event/command, zone state và quyền quyết định. Bộ tài liệu **chưa triển khai** và **chưa nghiệm thu bằng fixture liên component**. Từ đây, mọi thay đổi hợp đồng L2 phải ghi changelog §12 của file liên quan và kiểm lại các file consume hợp đồng đó.

## 1. Phiên bản chốt

| ID | Tài liệu | Version | Dòng | [OPEN] còn lại |
|---|---|---|---|---|
| C01 | `c01-data-integration.md` | 1.3 | 478 | 13 |
| C02 | `c02-financial-intelligence.md` | 2.3 | 690 | 2 |
| C03 | `c03-ai-verification.md` | 1.3 | 435 | 16 |
| C04 | `c04-human-verification.md` | 1.3 | 479 | 5 |
| C05 | `c05-recovery-agent.md` | 1.3 | 494 | 15 |
| C06 | `c06-resolution-lifecycle.md` | 1.3 | 508 | 9 |
| C07 | `c07-optimization-agent.md` | 1.3 | 487 | 16 |
| C08 | `c08-strategy-simulation.md` | 1.3 | 454 | 24 |
| C09 | `c09-shared-state.md` | 1.3 | 696 | 27 |
| C10 | `c10-workflow-orchestrator.md` | 1.3 | 534 | 11 |
| C11 | `c11-trust-governance.md` | 1.3 | 548 | 16 |
| C12 | `c12-policy-capability-catalog.md` | 1.3 | 430 | 15 |
| C13 | `c13-merchant-experience.md` | 1.3 | 553 | 17 |

Các [OPEN] còn lại là quyết định L3 (wire format, storage, tham số, ngưỡng vận hành, chi tiết UX). Chúng không đổi owner, field logic hay safety guard đã chốt. Khi một [OPEN] cần đổi hợp đồng liên component, phải mở lại theo quy trình ở đầu tài liệu này.

## 2. Lịch sử review tích hợp

| Lần | Blocker | Major | Minor | Kết quả | Báo cáo |
|---|---|---|---|---|---|
| 1 | 2 | 13 | 2 | Sửa toàn bộ (C02 → 2.1, còn lại → 1.1) | `reviews/integration-review-v1.md` |
| 2 | 1 | 11 | 1 | Đồng bộ overview §10; sửa L2 (→ 2.2 / 1.2) | `reviews/integration-review-v2.md` |
| 3 | 0 | 4 | 2 | Đồng bộ overview §10; sửa L2 (→ 2.3 / 1.3) | `reviews/integration-review-v3.md` |
| 4 | 0 | 5 | 2 | Sửa trực tiếp 7 mục bên dưới rồi chốt | `reviews/integration-review-v4.md` |

Sau lần 4, mọi ID còn **Partial** của lần 1 (M13, OI-03, OI-04, OI-06 → OI-10) đều quy về 7 mục dưới đây.

## 3. Sửa đổi lần 4 (khi chốt)

| ID | Sửa | File |
|---|---|---|
| R-M13 | Thêm `continuation_poll` / `continuation_settle` cho `continuation_intents[]`, tách khỏi outbox event. C10 drain và settle qua kênh này. | C09 §7, C10 §5 |
| V3-03 | Thêm `ComparisonCriteriaSpec` bất biến do C07 author trong Z7a. `criteria_ref` là exact sub-ref. C10 đọc spec này, không tự dựng tiêu chí. | C07 §7, C09 §5, C10 §5 |
| V4-01 | Thêm `ScopedLifecycleContext.gate_decisions_by_action[]` do C11 author. C10 lấy gate tại `ApprovalRecorded` và lấy lại tại `RequestHandoff`. | C06 §6–7, C10 §7 |
| V4-02 | Guard chống trùng dùng identity ổn định cho cả dòng `monetary` và `non_monetary`. C12 cấp `action_family` và alias. | C06 §6, C12 §4 |
| V4-03 | Monitoring lấy KPI/target từ `ImprovementPlan.target_specs[]`, lấy cohort/window/mốc từ `RolloutRecord`. Định nghĩa `comparison_spec`. | C08 §4/§7, C10 §5 |
| V4-04 | `GoalsOrConstraintsChanged`: C13 author Z8 theo xác nhận của merchant, C10 phát event sau commit. Merchant là actor, không phải producer. | overview §10, C09 §7 |
| V4-05 | Bỏ route trực tiếp `DataSnapshotReady` → C04. Câu hỏi chỉ được recheck gián tiếp qua release C02. | C10 §7, C04 §7 |

Lần 4 không chạy thêm review độc lập sau 7 sửa đổi này. Đã kiểm: mỗi file đủ 14 mục, mọi bảng đúng số cột, không có trích dẫn hỏng tới file review cũ.

## 4. Thay đổi ở overview (v1.0 → v1.1)

Bảng event §10 được đồng bộ với L2 như sau:

- `VerifiedDraftCandidate` là command nội bộ, chạy trước commit. `ResolutionPlanProposed` chỉ phát sau khi validation pass và plan đã commit.
- `RequestHandoff` / `ReportProgress` là command của merchant. `HandoffRecorded` do Lifecycle phát. `OutcomeEvidenceReceived` do Integration phát.
- `FindingsPublished` không tạo verification task; chỉ `VerificationRequired` mở lượt điều tra.
- Với `StrategySelected` và `GoalsOrConstraintsChanged`, Orchestrator phát event sau commit; merchant là người quyết định. `NewMonitoringData` tách thành hàng riêng.

Các nguyên tắc, ranh giới quyền hạn và quyết định đã chốt khác của overview không đổi.

## 5. Điều kiện trước khi triển khai

Các fixture liên component cần chạy khi bắt đầu L3/L4. Danh sách đầy đủ theo nhóm G01–G11 nằm ở mục cuối của `reviews/integration-review-v4.md`. Tối thiểu gồm:

1. Crash giữa commit Z9 và drain continuation; retry không nhân đôi task (R-M13).
2. Hồ sơ gộp quanh ngưỡng 1.000.000 VND, có dòng phi tiền tệ và thay đổi sổ, đi qua hai plan version (B01, V3-01, V4-01, V4-02).
3. Release mới giải quyết gap của câu hỏi đang mở; câu hỏi được retire, không hỏi lại (V3-02, V4-05).
4. `compare` có và không có VPBank alternative; monitoring khi rollout đến sau post-release (V3-03, V4-03, M11).
5. Replay historical không phát event xử lý hiện hành; cross-tenant read và stale approval bị chặn.

## 6. Sửa đổi sau chốt — 13/12/2026

**Lý do:** chốt lại người dùng và bổ sung trí nhớ nghiệp vụ của doanh nghiệp.

| Thay đổi | Nội dung | File |
|---|---|---|
| Vai trò | Kế toán merchant là người dùng chính; chủ doanh nghiệp là người mua và người quyết định. Thay "Merchant Owner là người dùng trung tâm duy nhất" | Overview v1.2 §0–§2; C01, C03–C12 câu phạm vi; CLAUDE.md |
| Hai UI | Không gian kế toán (hàng đợi + case 6 bước + trang tri thức) và Màn chủ doanh nghiệp (tiền, vấn đề, duyệt lần 2, kênh/VPBank, consent) | Overview §15; C13 §1.4, S07 |
| Người duyệt mặc định | Kế toán duyệt lần 1, chủ duyệt lần 2. Quy tắc > 1.000.000 VND hoặc đổi sổ cần người thứ hai khác người thứ nhất **không đổi** | C11 A03.3; C06 |
| C14 Business Knowledge (mới) | Rút tri thức từ state đã commit (Z1–Z9) và hồ sơ doanh nghiệp; tier policy/observed/verified/hypothesis; ba cảnh báo; truy xuất cắt thời gian; người có tên xác nhận | `c14-business-knowledge.md` v1.0 |
| Hợp đồng mới | Zone Z11, view V10, event `KnowledgeUpdated`, command `ConfirmKnowledge` / `RejectKnowledge` / `AddBusinessNote` / `EscalateAlert`, cờ `save_as_knowledge`, `knowledge_used[]` / `knowledge_hypotheses[]`, quyền A01.5, tham số cảnh báo C12 S07 | C09, C10, C03, C04, C05, C07, C11, C12, overview §9–§10 |

**Phiên bản sau sửa đổi:** C01, C03–C13 → 1.4; C02 giữ 2.3; C14 1.0; overview 1.2.

**Không đổi:** sự thật tài chính chỉ do C02; quy tắc duyệt, consent, PII, cách ly merchant; mọi safety guard đã chốt. Tri thức là ngữ cảnh, không phải bằng chứng; AI không tạo được tri thức `verified`.

**Fixture bổ sung:** AI không tạo `verified`; truy xuất chéo merchant bị chặn; case trước mốc H không thấy tri thức sau H; đổi hợp đồng làm tri thức liên quan `expired`; C14 lỗi thì luồng chính vẫn chạy.

Sửa đổi này chưa qua integration review độc lập.
