# Chỉ mục component Finora

14 tài liệu dưới đây mô tả hệ thống đang chạy tại ngày 22/12/2026. Kiến trúc chung ở [tổng quan hệ thống](../finora-system-overview.md). Yêu cầu nghiệp vụ ở [BRD](../brd/brd.md).

Trạng thái "Đang chạy" nghĩa là có mã nguồn và có kiểm thử. "Một phần" nghĩa là tài liệu nêu rõ phần chưa có.

| Component | Bản | Ngày | Trạng thái | Kiểm thử và dữ liệu mẫu |
|---|---|---|---|---|
| [C01 Data Integration](c01-data-integration.md) | 2.0 | 22/12/2026 | Đang chạy | [`data_integration/`](../../tests/backend/data_integration/), [mẫu nhập](../examples/) |
| [C02 Financial Intelligence](c02-financial-intelligence.md) | 3.0 | 22/12/2026 | Đang chạy | [`financial_intelligence/`](../../tests/backend/financial_intelligence/) |
| [C03 AI Verification](c03-ai-verification.md) | 2.0 | 22/12/2026 | Đang chạy | [`investigation/`](../../tests/backend/investigation/) |
| [C04 Human Verification](c04-human-verification.md) | 2.0 | 22/12/2026 | Đang chạy | [`test_finding_confirmation.py`](../../tests/backend/api/test_finding_confirmation.py) |
| [C05 Recovery Agent](c05-recovery-agent.md) | 2.0 | 22/12/2026 | Đang chạy | [`recovery/`](../../tests/backend/recovery/) |
| [C06 Resolution Lifecycle](c06-resolution-lifecycle.md) | 2.0 | 22/12/2026 | Đang chạy | [`resolution/`](../../tests/backend/resolution/) |
| [C07 Channel Review](c07-channel-review.md) | 2.0 | 22/12/2026 | Đang chạy | [`channel_review/`](../../tests/backend/channel_review/) |
| [C08 Strategy Simulation](c08-strategy-simulation.md) | 2.0 | 22/12/2026 | Một phần | [`test_strategy_trials.py`](../../tests/backend/api/test_strategy_trials.py) |
| [C09 Shared State](c09-shared-state.md) | 2.0 | 22/12/2026 | Đang chạy | [`tests/database/`](../../tests/database/), [`shared_state/`](../../tests/backend/shared_state/) |
| [C10 Workflow Orchestrator](c10-workflow-orchestrator.md) | 2.0 | 22/12/2026 | Đang chạy | [`test_demo_workflow.py`](../../tests/backend/e2e/test_demo_workflow.py) |
| [C11 Trust & Governance](c11-trust-governance.md) | 2.0 | 22/12/2026 | Đang chạy | [`governance/`](../../tests/backend/governance/) |
| [C12 Policy Engine](c12-policy-engine.md) | 2.0 | 22/12/2026 | Đang chạy | [`policy_catalog/`](../../tests/backend/policy_catalog/) |
| [C13 Merchant Experience](c13-merchant-experience.md) | 2.0 | 22/12/2026 | Đang chạy | [`tests/frontend/`](../../tests/frontend/), [`presentation/`](../../tests/backend/presentation/) |
| [C14 Business Knowledge](c14-business-knowledge.md) | 2.0 | 22/12/2026 | Đang chạy | [`knowledge/`](../../tests/backend/knowledge/) |

Khi đổi hợp đồng giữa các component, cập nhật tài liệu của component sở hữu, một dòng trong mục lịch sử của nó và bảng này. Ranh giới import và quyền ghi vùng dữ liệu được kiểm bởi [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py).
