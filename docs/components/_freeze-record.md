# Finora component index

The 14 documents below describe the system running as at 22 Dec 2026. The [system overview](../finora-system-overview.md) covers the overall architecture. The [BRD](../brd/brd.md) sets out the business requirements.

The status "Running" means that source code and tests are available. "Partial" means that the document specifies what is not yet available.

| Component | Version | Date | Status | Tests and sample data |
|---|---|---|---|---|
| [C01 Data Integration](c01-data-integration.md) | 2.0 | 22 Dec 2026 | Running | [`data_integration/`](../../tests/backend/data_integration/), [sample inputs](../examples/) |
| [C02 Financial Intelligence](c02-financial-intelligence.md) | 3.0 | 22 Dec 2026 | Running | [`financial_intelligence/`](../../tests/backend/financial_intelligence/) |
| [C03 AI Verification](c03-ai-verification.md) | 2.0 | 22 Dec 2026 | Running | [`investigation/`](../../tests/backend/investigation/) |
| [C04 Human Verification](c04-human-verification.md) | 2.0 | 22 Dec 2026 | Running | [`test_finding_confirmation.py`](../../tests/backend/api/test_finding_confirmation.py) |
| [C05 Recovery Agent](c05-recovery-agent.md) | 2.0 | 22 Dec 2026 | Running | [`recovery/`](../../tests/backend/recovery/) |
| [C06 Resolution Lifecycle](c06-resolution-lifecycle.md) | 2.0 | 22 Dec 2026 | Running | [`resolution/`](../../tests/backend/resolution/) |
| [C07 Channel Review](c07-channel-review.md) | 2.0 | 22 Dec 2026 | Running | [`channel_review/`](../../tests/backend/channel_review/) |
| [C08 Strategy Simulation](c08-strategy-simulation.md) | 2.0 | 22 Dec 2026 | Partial | [`test_strategy_trials.py`](../../tests/backend/api/test_strategy_trials.py) |
| [C09 Shared State](c09-shared-state.md) | 2.0 | 22 Dec 2026 | Running | [`tests/database/`](../../tests/database/), [`shared_state/`](../../tests/backend/shared_state/) |
| [C10 Workflow Orchestrator](c10-workflow-orchestrator.md) | 2.0 | 22 Dec 2026 | Running | [`test_demo_workflow.py`](../../tests/backend/e2e/test_demo_workflow.py) |
| [C11 Trust & Governance](c11-trust-governance.md) | 2.0 | 22 Dec 2026 | Running | [`governance/`](../../tests/backend/governance/) |
| [C12 Policy Engine](c12-policy-engine.md) | 2.0 | 22 Dec 2026 | Running | [`policy_catalog/`](../../tests/backend/policy_catalog/) |
| [C13 Merchant Experience](c13-merchant-experience.md) | 2.0 | 22 Dec 2026 | Running | [`tests/frontend/`](../../tests/frontend/), [`presentation/`](../../tests/backend/presentation/) |
| [C14 Business Knowledge](c14-business-knowledge.md) | 2.0 | 22 Dec 2026 | Running | [`knowledge/`](../../tests/backend/knowledge/) |

When a contract between components changes, update the documentation for the component that owns the contract, add an entry to its revision history and update this table. [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py) checks import boundaries and write permissions for data areas.
