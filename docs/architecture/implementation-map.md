# Implementation map: from diagram to code

**Every box in the MVP has working code or an explicitly documented simulation step.** The VPBank integration has not been built. The seven notes at the end explain where the code goes into more detail than the diagram.

To check quickly, open the [diagram PDF](finora-system-architecture.pdf), choose a box, find the same name in the table for that page, then open the code and the test. The overall architecture is described in the [system overview](../finora-system-overview.md).

| Status | Meaning |
|---|---|
| Working | Implemented in the product and runs with local data |
| Simulated | Has a workflow and a receipt, with no external effects |
| External | Carried out by another person or system |
| Outside MVP | Not built |

The table lists only representative tests. Run one test with `python -m pytest -q <tệp>` and the frontend test suite with `node tests/frontend/run.mjs`.

## Page 1. Overview

![Trang 1](page-1.png)

| Box in the diagram | Code | Test | Status |
|---|---|---|---|
| Policy Engine | [`policy_engine/service.py: resolve_policy`](../../src/backend/policy_engine/service.py)<br>[`resolver.py: resolve_case`](../../src/backend/policy_catalog/resolver.py) | [`test_every_lookup_works_with_no_model_and_no_network`](../../tests/backend/policy_catalog/test_policy_engine.py) | Working |
| Evidence Store (3) | [`snapshot.py: assemble_snapshot`](../../src/backend/data_integration/snapshot.py)<br>[`store.py`](../../src/database/store.py) | [`test_snapshot_identity_follows_content_not_receipt`](../../tests/backend/data_integration/test_snapshots.py) | Working |
| Partner Adapters (2) | [`merchant_files.py: check`](../../src/backend/data_integration/merchant_files.py)<br>[`data_integration/evidence.py: prepare_evidence`](../../src/backend/data_integration/evidence.py) | [`test_wrong_shop_duplicate_invalid_date_conflict_and_no_silent_overwrite`](../../tests/backend/api/test_source_import.py) | Works with files. Direct integration is outside the MVP |
| Data Sources (1) | [`data_integration/service.py: ingest_package`](../../src/backend/data_integration/service.py)<br>[`source_import.py: publish_files`](../../src/backend/api/source_import.py) | [`test_intake.py`](../../tests/backend/data_integration/test_intake.py) | Works with the organisers' dataset and uploaded files |
| Reconciliation Core (4) | [`engine.py: evaluate`](../../src/backend/financial_intelligence/engine.py) | [`test_full_dataset_invariants.py`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Working |
| Obligation Ledger (5) | [`model.py: Obligation`](../../src/backend/financial_intelligence/model.py)<br>[`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py) | [`test_customer_money_obligations`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Working |
| Case Management (6) | [`resolution/api.py: sync_cases`](../../src/backend/resolution/api.py)<br>[`lifecycle.py: transition`](../../src/backend/resolution/lifecycle.py) | [`test_resolution_domain.py`](../../tests/backend/resolution/test_resolution_domain.py) | Working |
| Monitoring & Orchestration (15) | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py)<br>[`orchestrator/service.py: Orchestrator`](../../src/backend/orchestrator/service.py) | [`test_case_monitor.py`](../../tests/backend/api/test_case_monitor.py) | Working |
| Evidence & Simulation Tools | [`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py)<br>[`investigation/simulation.py: AllocationTrial`](../../src/backend/investigation/simulation.py)<br>[`ways.py: plans_for_case`](../../src/backend/investigation/ways.py)<br>[`settle.py: settling`](../../src/backend/investigation/settle.py) | [`test_simulation_leaves_ledger_snapshot_and_release_untouched`](../../tests/backend/investigation/test_simulation.py) | Working |
| Investigation Memory | [`retrieval.py: find_similar_cases`](../../src/backend/knowledge/retrieval.py)<br>[`feedback.py: proven_ways`](../../src/backend/knowledge/feedback.py)<br>[`retrieval.py: search_knowledge`](../../src/backend/knowledge/retrieval.py) | [`test_domain.py`](../../tests/backend/knowledge/test_domain.py)<br>[`test_knowledge_is_context_not_case_evidence`](../../tests/backend/investigation/test_investigation.py) | Working, [note 5](#note-5) |
| Investigation Agent (7) | [`investigation/agent.py: investigate`](../../src/backend/investigation/agent.py)<br>[`runner.py: run_agent`](../../src/backend/agents/runner.py) | [`test_investigation.py`](../../tests/backend/investigation/test_investigation.py) | Working |
| Human Verification (9) | [`human.py: record_disposition`](../../src/backend/investigation/human.py)<br>[`governance/evidence.py: require_confirmed`](../../src/backend/governance/evidence.py) | [`test_finding_confirmation.py`](../../tests/backend/api/test_finding_confirmation.py) | Working |
| Recovery Planner | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py) | [`test_cod_overdue_uses_net_obligation`](../../tests/backend/recovery/test_proposals.py) | Working |
| Recovery Agent (10) | [`recovery/agent.py: select`](../../src/backend/recovery/agent.py) | [`test_agent_cannot_select_unlisted_action_or_change_amount`](../../tests/backend/recovery/test_proposals.py) | Working |
| Accountant & Owner Workspace (12) | [`accountant.py: workspace`](../../src/backend/presentation/accountant.py)<br>[`owner.py: inbox`](../../src/backend/presentation/owner.py)<br>[`owner-approvals.js`](../../src/frontend/public/js/views/owner-approvals.js) | [`accountant.test.mjs`](../../tests/frontend/accountant.test.mjs)<br>[`owner.test.mjs`](../../tests/frontend/owner.test.mjs) | Working |
| Handoff Control (13) | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py) | [`test_first_handoff_rechecks_review_and_an_interrupted_one_leaves_no_receipt`](../../tests/backend/governance/test_decision_gate.py) | Simulated |
| Performed outside Finora (14) | No code | Not applicable | External |
| AI Output Validation (8, 11) | [`validate.py: checked_report`](../../src/backend/investigation/validate.py)<br>[`checks.py: verify`](../../src/backend/recovery/checks.py)<br>[`output_guard.py: review_output`](../../src/backend/governance/output_guard.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_validate_narrative.py`](../../tests/backend/investigation/test_validate_narrative.py)<br>[`test_output_guard.py`](../../tests/backend/governance/test_output_guard.py)<br>[`test_decision_review.py`](../../tests/backend/recovery/test_decision_review.py) | Runs, [note 1](#note-1) and [2](#note-2) |
| Access Control | [`pii.py: mask_pii`](../../src/backend/agents/pii.py)<br>[`llm.py: OpenAICompatibleLLM`](../../src/backend/agents/llm.py) | [`test_buyer_pii_never_reaches_initial_or_follow_up_messages`](../../tests/backend/agents/test_runner.py) | Runs, [note 4](#note-4) |
| Model for the two agents | [`llm.py: OpenAICompatibleLLM`](../../src/backend/agents/llm.py) | [`test_live_investigation_smoke`](../../tests/backend/investigation/test_investigation.py) | External. The live test requires an API key |
| Gemini Decision 2 | [`gemini_decision.py: score_checks`](../../src/backend/agents/gemini_decision.py) | [`test_gemini_decision.py`](../../tests/backend/agents/test_gemini_decision.py)<br>[`test_live_decision_detects_an_unsafe_edit`](../../tests/backend/recovery/test_decision_review.py) | External. The live test requires an API key |
| Channel Inputs | [`vpbank.py: public_terms`](../../src/backend/channel_review/vpbank.py)<br>[`economics.py: alternatives`](../../src/backend/channel_review/economics.py) | [`test_vpbank_public_terms.py`](../../tests/backend/channel_review/test_vpbank_public_terms.py) | Runs |
| Channel Review | [`channel_review/api.py: recommend`](../../src/backend/channel_review/api.py)<br>[`rules.py: decide`](../../src/backend/channel_review/rules.py) | [`test_no_step_of_the_review_reaches_a_model`](../../tests/backend/channel_review/test_review.py) | Runs |
| Owner Dashboard | [`owner.py: dashboard`](../../src/backend/presentation/owner.py) | [`test_owner_channels.py`](../../tests/backend/presentation/test_owner_channels.py)<br>[`owner-channels.test.mjs`](../../tests/frontend/owner-channels.test.mjs) | Runs |
| Consent Registry | [`consent.py: grant_consent`](../../src/backend/governance/consent.py)<br>[`consent.py: revoke_consent`](../../src/backend/governance/consent.py) | [`test_only_owner_can_grant_and_revoke_consent`](../../tests/backend/governance/test_governance.py) | Runs |
| VPBank integration point | No code | Not applicable | Outside the MVP |
| Trust & Governance | [`authz.py: require`](../../src/backend/governance/authz.py)<br>[`audit.py: record_audit`](../../src/backend/governance/audit.py) | [`test_governance.py`](../../tests/backend/governance/test_governance.py)<br>[`test_trust.py`](../../tests/backend/api/test_trust.py) | Runs |
| Platform: two processes | [`server.mjs`](../../src/frontend/server.mjs)<br>[`server.py`](../../src/backend/api/server.py)<br>[`run_services.py`](../../scripts/run_services.py) | [`test_api.py`](../../tests/backend/api/test_api.py) | Runs |
| Platform: SQLite, logging | [`store.py`](../../src/database/store.py)<br>[`zones.py`](../../src/backend/shared_state/zones.py) | [`test_transaction_commits_state_audit_and_event_together_or_not_at_all`](../../tests/database/test_artifacts.py) | Runs |

| Arrow in the diagram | Code | Test | Status |
|---|---|---|---|
| Data Sources → Partner Adapters | [`merchant_files.py: read_table`](../../src/backend/data_integration/merchant_files.py) | [`test_all_supported_formats_without_filenames_or_saved_mappings`](../../tests/backend/api/test_auto_source_import.py) | Runs |
| Partner Adapters → Evidence Store, "Đã kiểm" (Checked) | [`source_import.py: publish_files`](../../src/backend/api/source_import.py) | [`test_preview_commit_mapping_retry_reload_and_receipts`](../../tests/backend/api/test_source_import.py) | Runs |
| Evidence Store → Policy Engine, "Hợp đồng" (Contract) | [`__init__.py: build_policy`](../../src/backend/policy_catalog/__init__.py) | [`test_first_and_last_effective_days_are_inside_the_contract`](../../tests/backend/policy_catalog/test_policy_engine.py) | Runs |
| Policy Engine → Core, "Phí, lịch, hạn" (Fees, schedules, deadlines) | [`forecast.py: forecast_order`](../../src/backend/financial_intelligence/forecast.py)<br>[`__init__.py: build_policy`](../../src/backend/policy_catalog/__init__.py) | [`test_practice_set_50_of_50`](../../tests/backend/financial_intelligence/test_forecast_practice.py) | Runs, [note 6](#note-6) |
| Evidence Store → Core, "Phiên chốt" (Cut-off snapshot) | [`pipeline.py: evaluate_snapshot`](../../src/backend/api/pipeline.py) | [`test_same_inputs_same_canonical_release`](../../tests/backend/financial_intelligence/test_run_modes.py) | Runs |
| Evidence Store → Tools, "Dữ liệu được phép đọc" (Data authorised for reading) | [`scope.py: CaseScope`](../../src/backend/investigation/scope.py) | [`test_other_merchants_records_and_unlinked_records_are_refused`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Core → Obligation Ledger | [`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py) | [`test_integrity_passed_and_ledger_consistent`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Runs |
| Obligation Ledger → Case Management | [`cases.py: case_refs`](../../src/backend/contracts/cases.py)<br>[`resolution/api.py: sync_cases`](../../src/backend/resolution/api.py) | [`test_btc_case_routes`](../../tests/backend/contracts/test_cases.py) | Runs |
| Case Management → Monitoring, "Schedule recheck" | [`outcome.py: recheck_due`](../../src/backend/resolution/outcome.py) | [`test_recheck_waits_for_its_day_then_becomes_an_open_case`](../../tests/backend/api/test_case_monitor.py) | Runs |
| Monitoring → Core | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py) | [`test_missing_statement_is_reported_and_never_read_as_missing_money`](../../tests/backend/api/test_case_monitor.py) | Runs |
| Case Management → Investigation Agent | [`orchestrator/service.py: investigate`](../../src/backend/orchestrator/service.py)<br>[`investigation/api.py: run_investigation`](../../src/backend/investigation/api.py) | [`test_three_cases_ai_and_fallback`](../../tests/backend/investigation/test_investigation.py) | Runs |
| Investigation Agent ↔ Tools, "Query" and "Result" | [`runner.py: run_agent`](../../src/backend/agents/runner.py)<br>[`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py) | [`test_first_reads_consume_two_calls_of_the_budget`](../../tests/backend/investigation/test_first_reads.py) | Runs |
| Investigation Memory → Tools | [`tools.py: find_similar_cases`](../../src/backend/investigation/tools.py) | [`test_build_uses_real_releases_isolated_and_retry_safe`](../../tests/backend/knowledge/test_domain.py) | Runs |
| Investigation Memory → Investigation Agent, "Load into prompt" | [`briefing.py: briefing`](../../src/backend/investigation/briefing.py)<br>[`digest.py`](../../src/backend/knowledge/digest.py) | [`test_a_solved_case_becomes_a_lesson_for_the_next_one`](../../tests/backend/investigation/test_lesson.py)<br>[`test_digest.py`](../../tests/backend/knowledge/test_digest.py) | Runs |
| Human Verification → Investigation Memory, "Lesson" | [`lesson.py: teach`](../../src/backend/investigation/lesson.py)<br>[`feedback.py: record_review`](../../src/backend/knowledge/feedback.py) | [`test_a_solved_case_becomes_a_lesson_for_the_next_one`](../../tests/backend/investigation/test_lesson.py)<br>[`test_agreement_is_counted_once_per_case_and_ranks_the_lesson_first`](../../tests/backend/knowledge/test_feedback.py) | Runs |
| Investigation Agent → AI Gateway → Human Verification, "Checked" | [`validate.py: checked_report`](../../src/backend/investigation/validate.py)<br>[`output_guard.py: review_output`](../../src/backend/governance/output_guard.py) | [`test_investigation_holds_after_at_most_one_correction`](../../tests/backend/investigation/test_investigation.py) | Runs, [note 1](#note-1) |
| Human Verification → Recovery Agent, "With report" | [`governance/evidence.py: confirmation`](../../src/backend/governance/evidence.py) | [`test_confirmation_opens_the_same_draft_and_the_confirmer_may_sign_first`](../../tests/backend/api/test_finding_confirmation.py) | Runs, [note 3](#note-3) |
| Recovery Planner → Recovery Agent, "Permitted" | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py)<br>[`recovery/agent.py: select`](../../src/backend/recovery/agent.py) | [`test_agent_cannot_select_unlisted_action_or_change_amount`](../../tests/backend/recovery/test_proposals.py) | Runs |
| Recovery Agent → AI Gateway → Workspace, "Checked" | [`narrative.py: reviewed`](../../src/backend/recovery/narrative.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_incomplete_or_failed_review_cannot_authorize`](../../tests/backend/recovery/test_decision_review.py) | Runs, [note 2](#note-2) |
| Workspace → Handoff Control, "All required signatures" | [`approval.py: record_approval`](../../src/backend/governance/approval.py) | [`test_signers_must_be_distinct_and_decision_is_final`](../../tests/backend/governance/test_governance.py) | Runs |
| Handoff Control → External, "Handoff" | [`handoff.py: HandoffRecord`](../../src/backend/resolution/handoff.py) | [`test_two_handoffs_remain_independently_auditable`](../../tests/backend/api/test_handoff_audit_matrix.py) | Simulated |
| External → Data Sources, "New evidence" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py)<br>[`source_import.py: publish_files`](../../src/backend/api/source_import.py) | [`test_recover_full_first_receipt_and_confirm_twice_after_restart`](../../tests/backend/api/test_receipt_recovery.py) | User supplies the files |
| Access Control → Model, "Masked" | [`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_buyer_pii_never_reaches_initial_or_follow_up_messages`](../../tests/backend/agents/test_runner.py) | Runs |
| Model → AI Output Validation, "Result" | [`runner.py: run_agent`](../../src/backend/agents/runner.py) | [`test_one_format_mistake_gets_one_correction_without_quoting_the_answer`](../../tests/backend/agents/test_runner.py) | Runs |
| Core → Channel Review, "Figures from the same close" | [`analytics.py: channel_baseline`](../../src/backend/financial_intelligence/analytics.py)<br>[`channel_review/api.py: channel_metrics`](../../src/backend/channel_review/api.py) | [`test_only_the_current_checked_release_of_the_same_shop_is_reviewed`](../../tests/backend/channel_review/test_review.py) | Runs |
| Channel Inputs → Channel Review | [`economics.py: compare`](../../src/backend/channel_review/economics.py) | [`test_permission_service_and_price_are_all_required`](../../tests/backend/channel_review/test_rules.py) | Runs |
| Channel Review → Owner Dashboard | [`owner.py: recommendations`](../../src/backend/presentation/owner.py) | [`owner-review.test.mjs`](../../tests/frontend/owner-review.test.mjs) | Runs |
| Owner Dashboard → Consent Registry | [`owner-consent.js`](../../src/frontend/public/js/views/owner-consent.js)<br>[`orchestrator/service.py: change_consent`](../../src/backend/orchestrator/service.py) | [`owner.test.mjs`](../../tests/frontend/owner.test.mjs) | Runs |

## Page 2. Obligation-based reconciliation

![Trang 2](page-2.png)

Boxes 3 to 11 and Monitoring are the same as on page 1. The table below lists only the Core extensions and the new arrows.

| Box in the diagram | Code | Test | Status |
|---|---|---|---|
| Evidence Store, discard replayed records | [`snapshot.py: merge_records`](../../src/backend/data_integration/snapshot.py)<br>[`snapshot.py: snapshot_digest`](../../src/backend/data_integration/snapshot.py) | [`test_append_quarantines_conflicting_incoming_identity`](../../tests/backend/data_integration/test_snapshots.py) | Runs |
| Payout Calculator | [`forecast.py: expected_components`](../../src/backend/financial_intelligence/forecast.py)<br>[`forecast.py: payout_dates`](../../src/backend/financial_intelligence/forecast.py) | [`test_practice_set_50_of_50`](../../tests/backend/financial_intelligence/test_forecast_practice.py) | Runs |
| Matching Engine | [`matching.py: transfer_gaps`](../../src/backend/financial_intelligence/matching.py)<br>[`matching.py: build_index`](../../src/backend/financial_intelligence/matching.py) | [`test_only_day_d_and_d_plus_five_are_candidates`](../../tests/backend/investigation/test_simulation.py)<br>[`test_one_dong_off_is_infeasible_and_moves_nothing`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Allocation Engine | [`matching.py: resolve_transfers`](../../src/backend/financial_intelligence/matching.py)<br>[`integrity.py: check_integrity`](../../src/backend/financial_intelligence/integrity.py) | [`test_two_obligations_and_one_credit_stay_open_and_unallocated`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Obligation Ledger | [`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py)<br>[`customer_balance.py: customer_balance`](../../src/backend/financial_intelligence/customer_balance.py) | [`test_signed_reversals_do_not_create_a_second_debit_or_payout`](../../tests/backend/financial_intelligence/test_customer_and_settlement.py) | Runs |
| Exposure Calculator | [`diagnosis.py: _finalize_states`](../../src/backend/financial_intelligence/diagnosis.py)<br>[`customer_balance.py: max_new_request_vnd`](../../src/backend/financial_intelligence/customer_balance.py) | [`test_customer_gross_and_new_request_are_independent`](../../tests/backend/financial_intelligence/test_customer_and_settlement.py) | Runs |
| Exception Classifier | [`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py)<br>[`cases.py: cause_status`](../../src/backend/contracts/cases.py) | [`test_demo_situations.py`](../../tests/backend/financial_intelligence/test_demo_situations.py)<br>[`test_finding_vi.py`](../../tests/backend/presentation/test_finding_vi.py) | Runs |
| Priority Engine | [`case_priority.py: priority_key`](../../src/backend/policy_catalog/case_priority.py) | [`test_duplicate_capture_uses_customer_gross_and_tops_queue`](../../tests/backend/recovery/test_proposals.py) | Runs |

| Arrow in the diagram | Code | Test | Status |
|---|---|---|---|
| Evidence Store → Payout Calculator | [`engine.py: index_context`](../../src/backend/financial_intelligence/engine.py) | [`test_row_order_does_not_matter`](../../tests/backend/financial_intelligence/test_metamorphic.py) | Runs |
| Payout Calculator → Matching Engine, "Dự kiến" (Expected) | [`engine.py: evaluate`](../../src/backend/financial_intelligence/engine.py) | [`test_ord_00047_cod_not_remitted`](../../tests/backend/financial_intelligence/test_demo_situations.py) | Runs, [note 6](#note-6) |
| Matching Engine → Allocation Engine, "Ứng viên" (Candidates) | [`matching.py: resolve_transfers`](../../src/backend/financial_intelligence/matching.py) | [`test_trial_and_engine_share_one_rule`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Allocation Engine → Obligation Ledger, "Đã khớp và chưa phân bổ" (Matched and unallocated) | [`matching.py: _allocate`](../../src/backend/financial_intelligence/matching.py)<br>[`verification.py: build_tasks`](../../src/backend/financial_intelligence/verification.py) | [`test_bank_lines_classified_by_relation`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Runs |
| Obligation Ledger → Exposure → Classifier, "Số dư" (Balance), "Chênh lệch" (Difference) | [`diagnosis.py: _finalize_states`](../../src/backend/financial_intelligence/diagnosis.py) | [`test_accounting_only_cases_have_zero_exposure`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Runs |
| Classifier → Priority Engine, "Phát hiện" (Findings) | [`cases.py: case_refs`](../../src/backend/contracts/cases.py)<br>[`case_priority.py: priority_rank`](../../src/backend/policy_catalog/case_priority.py) | [`test_btc_case_routes`](../../tests/backend/contracts/test_cases.py) | Runs |
| Priority Engine → Case Management, "Hàng đợi" (Queue) | [`resolution/api.py: queue`](../../src/backend/resolution/api.py) | [`test_first_sync_computes_and_persists_every_merchant`](../../tests/backend/api/test_api.py) | Runs |
| Case → Investigation → R13 → Recovery → Sign | [`orchestrator/service.py: investigate`](../../src/backend/orchestrator/service.py)<br>[`orchestrator/service.py: propose`](../../src/backend/orchestrator/service.py) | [`test_situation`](../../tests/backend/e2e/test_demo_workflow.py) | Runs |
| Sign → Handoff → External → Data Sources → Partner Adapters | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py)<br>[`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_partial_pending_completed_and_duplicate_survive_restart_and_refresh`](../../tests/backend/api/test_refund_receipts.py) | Handoff is simulated; the rest runs |
| Case Management → Monitoring, "Còn hạn" (Not yet due) | [`outcome.py: recheck_due`](../../src/backend/resolution/outcome.py) | [`test_early_check_inside_grace_only_sets_the_next_date`](../../tests/backend/api/test_case_monitor.py) | Runs |
| Monitoring → Evidence Store | [`case_monitor.py: evidence_cut`](../../src/backend/api/case_monitor.py)<br>[`pipeline.py: committed_snapshot`](../../src/backend/api/pipeline.py) | [`test_missing_statement_is_reported_and_never_read_as_missing_money`](../../tests/backend/api/test_case_monitor.py) | Runs |
| Partner Adapters → Evidence Store, "Chứng từ đã kiểm, tính lại" (Evidence checked, recalculate) | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_failed_publication_rolls_back_every_write_and_checks_pointer_revision`](../../tests/backend/api/test_refund_receipts.py) | Runs |

**Figures in the three examples.** ORD-00047 is net VND 418,460. ORD-02186 is net VND 120,990 and is due for a recheck on 4 Dec. The full VND 113,958 has been received for ORD-00315, and VND 2,042 in fees has not yet been recorded in the books. Rerunning Core on the 22 Dec 2026 dataset reproduces these exact figures.

## Page 3. Investigation and verification

![Trang 3](page-3.png)

| Box in the diagram | Code | Test | Status |
|---|---|---|---|
| Unresolved Finding (6) | [`released_case.py`](../../src/backend/contracts/released_case.py)<br>[`scope.py: CaseScope`](../../src/backend/investigation/scope.py) | [`test_relations_projection_and_engine_authority`](../../tests/backend/investigation/test_investigation.py) | Runs |
| Investigation Agent (7) | [`investigation/agent.py: investigate`](../../src/backend/investigation/agent.py) | [`test_agent_simulates_competing_hypotheses_and_leaves_the_cause_open`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Read-only Tools | [`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py) | [`test_invalid_claims_tool_scope_and_budget`](../../tests/backend/investigation/test_investigation.py) | Runs |
| Access Control | [`runner.py: ReadTool`](../../src/backend/agents/runner.py)<br>[`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_out_of_scope_read_still_blocks_after_first_reads`](../../tests/backend/investigation/test_first_reads.py) | Runs |
| Evidence & Knowledge | [`tools.py: read_contract`](../../src/backend/investigation/tools.py)<br>[`retrieval.py: search_knowledge`](../../src/backend/knowledge/retrieval.py) | [`test_second_review_reloads_sources_and_separates_contract_and_playbook`](../../tests/backend/investigation/test_investigation.py) | Runs |
| Simulation Tool | [`investigation/simulation.py: AllocationTrial`](../../src/backend/investigation/simulation.py) | [`test_a_simulation_can_never_carry_a_claim_or_a_hypothesis`](../../tests/backend/investigation/test_simulation.py)<br>[`test_search_is_bounded_and_says_so`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Simulation Tool, "Đối soát lại cả cửa hàng" (Rerun reconciliation for the whole store) | [`recheck.py: recheck`](../../src/backend/investigation/recheck.py)<br>[`links.py: checked_links`](../../src/backend/investigation/links.py) | [`test_the_run_is_a_trial_and_changes_nothing`](../../tests/backend/investigation/test_recheck.py)<br>[`test_a_match_that_does_not_reconcile_is_refused`](../../tests/backend/investigation/test_recheck.py) | Runs |
| Simulation Tool, "Giờ bill với giờ tiền về" (Bill time versus payment receipt time) | [`timing.py`](../../src/backend/investigation/timing.py) | [`test_time_settles_only_what_it_can_prove`](../../tests/backend/investigation/test_timing.py) | Runs |
| Step 1: Check against the rules | [`validate.py: checked_report`](../../src/backend/investigation/validate.py)<br>[`validate.py: narrative_issue`](../../src/backend/investigation/validate.py) | [`test_engine_tampering_drops_all_prose`](../../tests/backend/investigation/test_validate_narrative.py) | Runs, [note 1](#note-1) |
| Step 2: Read the risk score | [`output_guard.py: review_output`](../../src/backend/governance/output_guard.py)<br>[`gemini_decision.py: score_checks`](../../src/backend/agents/gemini_decision.py) | [`test_guard_drops_private_fields_and_fails_closed`](../../tests/backend/governance/test_output_guard.py) | Runs |
| Three score ranges with thresholds at 0.35 and 0.80 | [`decision_review.py: REVIEW_AT`](../../src/backend/governance/decision_review.py)<br>[`output_guard.py: review_output`](../../src/backend/governance/output_guard.py) | [`test_incomplete_or_failed_review_cannot_authorize`](../../tests/backend/recovery/test_decision_review.py) | Runs, [note 2](#note-2) |
| Two external models | [`llm.py: OpenAICompatibleLLM`](../../src/backend/agents/llm.py)<br>[`gemini_decision.py: score_checks`](../../src/backend/agents/gemini_decision.py) | [`test_no_redirect_no_general_retry_and_no_sensitive_error`](../../tests/backend/agents/test_gemini_decision.py) | External |
| Human Verification, R13 (9) | [`human.py: record_disposition`](../../src/backend/investigation/human.py)<br>[`governance/evidence.py: needs_confirmation`](../../src/backend/governance/evidence.py) | [`test_correcting_or_rejecting_needs_a_reason_and_closes_the_draft`](../../tests/backend/api/test_finding_confirmation.py) | Runs |
| Recovery Agent (10) | [`recovery/api.py: propose`](../../src/backend/recovery/api.py) | [`test_proposals.py`](../../tests/backend/recovery/test_proposals.py) | Runs, [note 3](#note-3) |
| Evidence Request | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py) | [`test_zero_value_request_needs_no_confirmation`](../../tests/backend/api/test_finding_confirmation.py) | Runs, sending is simulated |
| Partner Adapters (2), Official Reconciliation (4) | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py)<br>[`engine.py: evaluate`](../../src/backend/financial_intelligence/engine.py) | [`test_receipt_recovery.py`](../../tests/backend/api/test_receipt_recovery.py) | Runs |
| Accountant explains, rewrite as a lesson | [`lesson.py: options`](../../src/backend/investigation/lesson.py)<br>[`lesson.py: teach`](../../src/backend/investigation/lesson.py) | [`test_text_about_one_case_is_not_kept`](../../tests/backend/investigation/test_lesson.py)<br>[`test_options_offer_only_free_money`](../../tests/backend/investigation/test_lesson.py) | Runs |
| Replay the same order | [`lesson.py: teach`](../../src/backend/investigation/lesson.py), the `_replay` function | [`test_a_lesson_that_does_not_reproduce_the_answer_is_not_kept`](../../tests/backend/investigation/test_lesson.py)<br>[`test_known_lessons_are_not_repeated_or_contradicted_silently`](../../tests/backend/investigation/test_lesson.py) | Runs |
| Accountant confirms | [`lifecycle.py: confirm`](../../src/backend/knowledge/lifecycle.py)<br>[`feedback.py: record_review`](../../src/backend/knowledge/feedback.py) | [`test_a_wrong_reading_takes_its_lesson_out_of_use`](../../tests/backend/knowledge/test_feedback.py)<br>[`test_a_withdrawn_lesson_stops_at_once`](../../tests/backend/investigation/test_lesson.py) | Runs |
| Investigation Memory | [`briefing.py: briefing`](../../src/backend/investigation/briefing.py)<br>[`digest.py`](../../src/backend/knowledge/digest.py) | [`test_a_reading_the_accountant_confirmed_leads_the_next_briefing`](../../tests/backend/investigation/test_lesson.py)<br>[`test_digest.py`](../../tests/backend/knowledge/test_digest.py) | Runs |

| Arrow in the diagram | Code | Test | Status |
|---|---|---|---|
| Finding → Investigation Agent | [`investigation/api.py: run_investigation`](../../src/backend/investigation/api.py) | [`test_terra_first_turn_exposes_only_masked_claimable_reads`](../../tests/backend/investigation/test_first_reads.py) | Runs |
| Agent ↔ Read-only Tools ↔ Access Control ↔ Evidence & Knowledge | [`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py)<br>[`scope.py: CaseScope`](../../src/backend/investigation/scope.py) | [`test_denied_tool_never_executes`](../../tests/backend/agents/test_runner.py) | Runs |
| Agent ↔ Simulation Tool, "Hypothesis" and "Simulation result" | [`tools.py: simulate_allocation`](../../src/backend/investigation/tools.py) | [`test_identical_call_is_answered_once_and_costs_nothing`](../../tests/backend/investigation/test_simulation.py) | Runs |
| Simulation Tool → Agent, "Indicators for each possible match" | [`recheck.py: signs`](../../src/backend/investigation/recheck.py)<br>[`case_file.py`](../../src/backend/investigation/case_file.py) | [`test_the_tickets_of_competing_orders_reach_the_agent`](../../tests/backend/investigation/test_recheck.py) | Runs |
| Check → Agent, "Send back once" | [`investigation/agent.py: investigate`](../../src/backend/investigation/agent.py)<br>[`recheck.py: singled_out`](../../src/backend/investigation/recheck.py) | [`test_a_refuted_match_goes_back_to_the_agent_once_with_the_reason`](../../tests/backend/investigation/test_recheck.py)<br>[`test_money_left_open_against_a_named_way_is_questioned_once`](../../tests/backend/investigation/test_recheck.py) | Runs |
| Agent → Step 1, "Investigation report" | [`validate.py: checked_report`](../../src/backend/investigation/validate.py) | [`test_grounded_ai_prose_is_kept_and_ungrounded_prose_replaced`](../../tests/backend/investigation/test_validate_narrative.py) | Runs |
| Agent zone → External model, "Masked data only" | [`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_buyer_pii_never_reaches_initial_or_follow_up_messages`](../../tests/backend/agents/test_runner.py) | Runs, [note 4](#note-4) |
| External model → Validation zone, "Model output" | [`runner.py: run_agent`](../../src/backend/agents/runner.py) | [`test_malformed_or_mismatched_answers_fail_the_entire_batch`](../../tests/backend/agents/test_gemini_decision.py) | Runs |
| Step 1 → Step 2 → three score ranges | [`output_guard.py: review_output`](../../src/backend/governance/output_guard.py) | [`test_investigation_holds_after_at_most_one_correction`](../../tests/backend/investigation/test_investigation.py) | Runs |
| Validation zone → Human Verification | [`accountant.py: dossier`](../../src/backend/presentation/accountant.py) | [`test_accountant_dossier_shows_the_trial_and_opens_its_records`](../../tests/backend/investigation/test_simulation.py) | Runs |
| R13, "Sufficient evidence". The Recovery Agent can prepare a draft in advance. R13 blocks signing and handoff | [`governance/evidence.py: require_confirmed`](../../src/backend/governance/evidence.py) | [`test_money_cannot_be_signed_or_handed_off_before_confirmation`](../../tests/backend/api/test_finding_confirmation.py) | Runs |
| R13 → Evidence Request, "Insufficient evidence" | [`governance/evidence.py: human_review`](../../src/backend/governance/evidence.py)<br>[`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py) | [`test_objection_pauses_approved_plan_and_keeps_balance`](../../tests/backend/recovery/test_evidence_gate.py) | Runs |
| Evidence Request → Partner Adapters → Core, "New evidence" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_new_evidence_makes_the_confirmation_stale`](../../tests/backend/api/test_finding_confirmation.py) | The user provides the evidence |
| R13 → Accountant explains, "Accountant's reasoning" | [`lesson.py: teach`](../../src/backend/investigation/lesson.py) | [`test_a_corrected_cause_teaches_without_an_allocation`](../../tests/backend/investigation/test_lesson.py) | Runs |
| Investigation Memory → Investigation Agent, "Load into the system prompt for the next order" | [`briefing.py: briefing`](../../src/backend/investigation/briefing.py) | [`test_a_solved_case_becomes_a_lesson_for_the_next_one`](../../tests/backend/investigation/test_lesson.py) | Runs |

**Example: ORD-70109 and ORD-70111.** The team created the simulated orders. The accountant in the measurement was also simulated. See the [hard case set](../../datasets/hard-cases/README.md) for the measurement method and limitations.

**Example: ORD-00655.** Revenue was VND 146,100, the penalty was VND 15,000, and the amount actually received was VND 131,100. The current action is to ask for the basis for the penalty. The proposed claim is VND 0. Related test: [a penalty does not in itself create a right to claim money](../../tests/backend/investigation/test_counterevidence.py).

## Page 4. Approval, handoff and reopening

![Trang 4](page-4.png)

| Box in the diagram | Code | Test | Status |
|---|---|---|---|
| Recovery Planner | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py)<br>[`policy_engine/service.py: query_recovery_policy`](../../src/backend/policy_engine/service.py) | [`test_fee_claim_excludes_penalty_and_other_merchants_contract`](../../tests/backend/recovery/test_contract_workflow.py) | Runs |
| Recovery Agent (10) | [`recovery/agent.py: select`](../../src/backend/recovery/agent.py)<br>[`checks.py: verify`](../../src/backend/recovery/checks.py) | [`test_review_guards.py`](../../tests/backend/recovery/test_review_guards.py) | Runs |
| Recovery Workflow | [`recovery/api.py: propose`](../../src/backend/recovery/api.py)<br>[`recovery/api.py: revise`](../../src/backend/recovery/api.py)<br>[`approval.py: related_amount`](../../src/backend/governance/approval.py) | [`test_parts_of_one_case_or_obligation_share_the_two_signer_threshold`](../../tests/backend/governance/test_governance.py) | Runs |
| Named Approvers (12) | [`approval.py: approval_requirement`](../../src/backend/governance/approval.py)<br>[`identity.py`](../../src/backend/governance/identity.py) | [`test_approval_threshold_and_engine_authority`](../../tests/backend/governance/test_governance.py) | Runs with demo accounts |
| Approval Record | [`approval.py: write_approval`](../../src/backend/governance/approval.py) | [`test_stale_approval_does_not_publish_to_the_new_version`](../../tests/backend/governance/test_governance.py) | Runs |
| Version Check | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py)<br>[`approval.py: check_obligations`](../../src/backend/governance/approval.py) | [`test_delayed_handoff_cannot_use_a_fully_signed_replacement`](../../tests/backend/governance/test_decision_gate.py)<br>[`test_approval_membership.py`](../../tests/backend/api/test_approval_membership.py) | Runs |
| Handoff Receipt (13) | [`handoff.py: handoff_id`](../../src/backend/resolution/handoff.py) | [`test_handoff_audit_matrix.py`](../../tests/backend/api/test_handoff_audit_matrix.py) | Simulated |
| Performed outside Finora (14) | No code | Not applicable | External |
| Partner Adapters (2) | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py)<br>[`refund_receipts.py: supplement`](../../src/backend/data_integration/refund_receipts.py) | [`test_invalid_or_foreign_rows_never_authorize_a_partial_file`](../../tests/backend/api/test_refund_receipts.py) | Runs |
| Reconciliation Core (4) | [`customer_balance.py: customer_balance`](../../src/backend/financial_intelligence/customer_balance.py)<br>[`outcomes.py: close_outcomes`](../../src/backend/financial_intelligence/outcomes.py) | [`test_partial_refund_cannot_offset_another_charge`](../../tests/backend/financial_intelligence/test_customer_and_settlement.py) | Runs |
| Case Lifecycle (6) | [`resolution/api.py: evaluate_outcomes`](../../src/backend/resolution/api.py)<br>[`lifecycle.py: advance`](../../src/backend/resolution/lifecycle.py) | [`test_closure_needs_pinned_incremental_net_and_no_open_successor`](../../tests/backend/resolution/test_resolution_domain.py) | Runs |
| Investigation Memory | [`build.py: build_knowledge`](../../src/backend/knowledge/build.py)<br>[`lifecycle.py: confirm`](../../src/backend/knowledge/lifecycle.py)<br>[`lesson.py: teach`](../../src/backend/investigation/lesson.py)<br>[`feedback.py: record_review`](../../src/backend/knowledge/feedback.py) | [`test_later_outcomes_require_dated_receipts_and_the_same_adjusting_partner`](../../tests/backend/knowledge/test_domain.py)<br>[`test_lesson.py`](../../tests/backend/investigation/test_lesson.py)<br>[`test_feedback.py`](../../tests/backend/knowledge/test_feedback.py) | Runs, [note 5](#note-5) |
| Monitoring | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py) | [`test_scheduler_applies_owner_context_without_starting_models`](../../tests/backend/api/test_case_monitor.py) | Runs |

| Arrow in the diagram | Code | Test | Status |
|---|---|---|---|
| Planner → Agent, "Allowed" | [`recovery/agent.py: select`](../../src/backend/recovery/agent.py) | [`test_agent_cannot_select_unlisted_action_or_change_amount`](../../tests/backend/recovery/test_proposals.py) | Runs |
| Agent → Workflow, "Draft" | [`narrative.py: reviewed`](../../src/backend/recovery/narrative.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_one_batch_scoped_redacted_and_veto_only`](../../tests/backend/recovery/test_decision_review.py) | Runs |
| Workflow → Approvers, "Valid version" | [`decision_review.py: blocks`](../../src/backend/governance/decision_review.py) | [`test_enabling_review_prevents_each_unreviewed_signature_but_permits_rejection`](../../tests/backend/governance/test_decision_gate.py) | Runs |
| Approvers → Workflow, "Return" | [`resolution/api.py: reject`](../../src/backend/resolution/api.py) | [`owner.test.mjs`](../../tests/frontend/owner.test.mjs)<br>[`accountant.test.mjs`](../../tests/frontend/accountant.test.mjs) | Runs. The code calls it `reject` and requires a reason |
| Planner → Workflow, "Template-based action, no AI required" | [`fallback.py: fallback`](../../src/backend/recovery/fallback.py) | [`test_review_guards.py`](../../tests/backend/recovery/test_review_guards.py)<br>[`test_disabled_or_unsafe_context_makes_no_request`](../../tests/backend/recovery/test_decision_review.py) | Runs during drafting, [note 2](#note-2) |
| Version Check → Workflow, "Version changed, draft and sign again" | [`binding.py: proposal_guard`](../../src/backend/resolution/binding.py) | [`test_old_recovery_receipt_allows_a_new_proposal_without_reusing_signatures`](../../tests/backend/recovery/test_decision_review.py) | Runs |
| Approvers → Approval Record, "Sign by session" | [`approval.py: record_approval`](../../src/backend/governance/approval.py) | [`test_exact_active_version_two_distinct_signers_and_simulated_progress`](../../tests/backend/recovery/test_proposals.py) | Runs |
| Approval Record → Version Check, "All required signatures in place" | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py) | [`test_membership_revoked_after_signature_blocks_both_paths`](../../tests/backend/api/test_approval_membership.py) | Runs |
| Version Check → Handoff Receipt, "Still valid" | [`handoff.py: handoff_id`](../../src/backend/resolution/handoff.py) | [`test_first_handoff_rechecks_review_and_an_interrupted_one_leaves_no_receipt`](../../tests/backend/governance/test_decision_gate.py) | Simulated |
| Handoff Receipt → External | No code | Not applicable | External. Finora does not send it |
| External → Partner Adapters, "New evidence" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_cod_handover_acknowledgement_and_split_bank_receipts`](../../tests/backend/api/test_receipt_recovery.py) | The user supplies the evidence |
| Partner Adapters → Core, "Recalculate" | [`pipeline.py: evaluate_snapshot`](../../src/backend/api/pipeline.py) | [`test_simultaneous_confirmations_do_not_double_count_and_pending_can_fail`](../../tests/backend/api/test_refund_receipts.py) | Runs |
| External → Case Lifecycle, partner declines or does not respond | [`resolution/api.py: report_progress`](../../src/backend/resolution/api.py)<br>[`resolution/api.py: reminder_due`](../../src/backend/resolution/api.py) | [`test_partner_response.py`](../../tests/backend/recovery/test_partner_response.py) | Runs. The accountant records the response. A refusal sends the case back to investigation. No response for 5 business days triggers a reminder |
| Core → Case Lifecycle, "Outcome" | [`outcome.py: verified_outcome`](../../src/backend/resolution/outcome.py) | [`test_split_receipts_require_full_evidence_before_closing_an_order_or_a_batch`](../../tests/backend/resolution/test_resolution_domain.py) | Runs |
| Case Lifecycle → Memory, "Close / open" | [`harvest.py`](../../src/backend/knowledge/harvest.py)<br>[`build.py: build_knowledge`](../../src/backend/knowledge/build.py) | [`test_outcome_metadata_is_idempotent_and_bad_legacy_item_cannot_hide_other_case`](../../tests/backend/knowledge/test_domain.py) | Runs, [note 5](#note-5) |
| Case Lifecycle → Monitoring, "Still open, recheck scheduled" | [`outcome.py: recheck_due`](../../src/backend/resolution/outcome.py) | [`test_due_watch_reopens_without_recording_a_recovery`](../../tests/backend/recovery/test_proposals.py) | Runs |
| Monitoring → Core, "Recheck" | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py) | [`test_credit_closes_and_reversal_reopens_with_a_fresh_investigation`](../../tests/backend/api/test_case_monitor.py) | Runs |

**Three examples.** ORD-00373, with amounts of VND 931,000, VND 400,000 and VND 531,000, is covered in the [refund test](../../tests/backend/api/test_refund_receipts.py). Three cases outside the case brief are loaded as complete files in the [showcase test](../../tests/backend/api/test_showcase.py). Reversing a transaction and then reopening the case is tested on the VND 418,460 amount for ORD-00047 in the [monitoring test](../../tests/backend/api/test_case_monitor.py). The VND 60,000 and VND 40,000 amounts in the extended T08 do not yet have a dedicated test.

## Page 5. Channels and data consent

![Trang 5](page-5.png)

| Box in the diagram | Code | Test | Status |
|---|---|---|---|
| Financial Snapshot | [`channel_review/api.py: pinned`](../../src/backend/channel_review/api.py) | [`test_only_the_current_checked_release_of_the_same_shop_is_reviewed`](../../tests/backend/channel_review/test_review.py) | Runs |
| Merchant Analytics | [`analytics.py: compute_metrics`](../../src/backend/financial_intelligence/analytics.py)<br>[`analytics.py: channel_baseline`](../../src/backend/financial_intelligence/analytics.py) | [`test_contract_metrics.py`](../../tests/backend/financial_intelligence/test_contract_metrics.py)<br>[`test_observed_baselines`](../../tests/backend/channel_review/test_channel_baseline.py) | Runs |
| Channel Breakdown | [`rules.py: group_segments`](../../src/backend/channel_review/rules.py)<br>[`owner_position.py: cash_position`](../../src/backend/presentation/owner_position.py) | [`test_rail_mix_reconciles_to_each_store_and_excludes_transit_and_refunds`](../../tests/backend/presentation/test_owner_position.py)<br>[`test_owner_bank_credits.py`](../../tests/backend/api/test_owner_bank_credits.py) | Runs |
| Evidence Drill-down | [`presentation/evidence.py: evidence_for`](../../src/backend/presentation/evidence.py) | [`test_owner_drilldown_matches_both_the_channel_and_the_discrepancy`](../../tests/backend/api/test_api.py)<br>[`test_orders_never_expose_buyer_fields`](../../tests/backend/api/test_api.py) | Runs |
| Channel Inputs | [`vpbank.py: public_terms`](../../src/backend/channel_review/vpbank.py)<br>[`economics.py: compare`](../../src/backend/channel_review/economics.py) | [`test_vpbank_requires_real_same_merchant_method_terms_for_every_order`](../../tests/backend/channel_review/test_channel_economics.py) | Runs |
| Channel Review | [`rules.py: candidates`](../../src/backend/channel_review/rules.py)<br>[`rules.py: decide`](../../src/backend/channel_review/rules.py) | [`test_each_change_wins_only_with_a_positive_net_benefit`](../../tests/backend/channel_review/test_rules.py) | Runs |
| Recommendation | [`templates.py`](../../src/backend/channel_review/templates.py)<br>[`rules.py: weak_point`](../../src/backend/channel_review/rules.py) | [`test_every_channel_gets_a_sourced_decision_and_a_vpbank_answer`](../../tests/backend/channel_review/test_review.py) | Runs, [note 7](#note-7) |
| Owner Dashboard | [`owner.py: dashboard`](../../src/backend/presentation/owner.py)<br>[`owner-dashboard.js`](../../src/frontend/public/js/views/owner-dashboard.js) | [`owner-review.test.mjs`](../../tests/frontend/owner-review.test.mjs) | Works |
| Consent Registry | [`consent.py: grant_consent`](../../src/backend/governance/consent.py) | [`owner.test.mjs`](../../tests/frontend/owner.test.mjs)<br>[`test_owner_context_consent_and_drain_replay`](../../tests/backend/e2e/test_demo_workflow.py) | Works |
| Consent Check | [`consent.py: require_active`](../../src/backend/governance/consent.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Works |
| Preview Only | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Simulated, field names only |
| Audit Trail | [`audit.py: audit_trail`](../../src/backend/governance/audit.py) | [`test_audit_and_events_are_merchant_local`](../../tests/backend/shared_state/test_zones.py) | Works. See the last two arrows |
| Three VPBank integration points | No code | Not applicable | Outside the MVP |

| Arrow in the diagram | Code | Test | Status |
|---|---|---|---|
| Snapshot → Analytics → Breakdown, "Same period" and "KPI" | [`analytics.py: channel_baseline`](../../src/backend/financial_intelligence/analytics.py) | [`test_comparison_windows_use_coverage_not_first_or_last_sale`](../../tests/backend/presentation/test_owner_position.py) | Works |
| Breakdown → Drill-down, "Trace to source" | [`presentation/evidence.py: evidence_for`](../../src/backend/presentation/evidence.py) | [`test_every_signal_matches_the_owner_channel_projection`](../../tests/backend/channel_review/test_signal_evidence.py) | Works |
| Analytics → Channel Review, "Metrics and scope" | [`channel_review/api.py: channel_metrics`](../../src/backend/channel_review/api.py) | [`test_cash_and_each_incumbent_stay_separate`](../../tests/backend/channel_review/test_review.py) | Works |
| Channel Inputs → Channel Review, "Conditions" | [`economics.py: alternatives`](../../src/backend/channel_review/economics.py) | [`test_permission_service_and_price_are_all_required`](../../tests/backend/channel_review/test_rules.py) | Works |
| Channel Review → Recommendation, "Ranking" | [`rules.py: decide`](../../src/backend/channel_review/rules.py) | [`test_best_net_benefit_wins_and_ties_prefer_the_reversible_change`](../../tests/backend/channel_review/test_rules.py) | Works |
| Recommendation → Owner Dashboard, "Recommendation" | [`artifacts.py: publish`](../../src/backend/channel_review/artifacts.py)<br>[`owner.py: recommendations`](../../src/backend/presentation/owner.py) | [`test_routes_enforce_principal_scope_and_split_the_two_roles`](../../tests/backend/channel_review/test_review.py) | Works |
| Owner Dashboard → Drill-down, "Xem chi tiết" (View details) | [`owner.py`](../../src/backend/api/routes/owner.py)<br>[`presentation/evidence.py: evidence_for`](../../src/backend/presentation/evidence.py) | [`test_owner_drilldown_matches_both_the_channel_and_the_discrepancy`](../../tests/backend/api/test_api.py) | Works |
| Owner Dashboard → Consent Registry, "Grant or revoke" | [`orchestrator/service.py: change_consent`](../../src/backend/orchestrator/service.py) | [`test_only_owner_can_grant_and_revoke_consent`](../../tests/backend/governance/test_governance.py) | Works |
| Consent Registry → Consent Check, "New session" | [`consent.py: require_active`](../../src/backend/governance/consent.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Works |
| Consent Check → Preview, "Valid" | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Works |
| Preview → Audit Trail, "Audit logging" | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Works. Records who accessed the preview, the purpose, the consent session, the reconciliation record and the time |
| Consent check fails | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Returns 403 or 409 and does not expose the data. Denials are logged when consent has not been granted or has been revoked |

## Page 6. Information security

![Trang 6](page-6.png)

| Box in the diagram | Code | Test | Status |
|---|---|---|---|
| Accountant & Owner | [`session.py: accounts`](../../src/backend/api/session.py) | [`test_grant_revoke_and_stale_tabs_use_the_same_signed_session`](../../tests/backend/api/test_store_access.py) | Works with demo accounts. No passwords yet |
| Web Gateway | [`server.mjs: limiter`](../../src/frontend/server.mjs) | [`security.test.mjs`](../../tests/frontend/security.test.mjs) | Works |
| Access Control | [`session.py: read_cookie`](../../src/backend/api/session.py) | [`test_store_access.py`](../../tests/backend/api/test_store_access.py)<br>[`test_cross_merchant_read_and_approval_denied`](../../tests/backend/governance/test_governance.py) | Works |
| Approval Control | [`approval.py: approval_requirement`](../../src/backend/governance/approval.py)<br>[`approval.py: record_approval`](../../src/backend/governance/approval.py) | [`test_signers_must_be_distinct_and_decision_is_final`](../../tests/backend/governance/test_governance.py)<br>[`test_threshold_uses_whole_obligation_and_distinct_parts`](../../tests/backend/governance/test_governance.py) | Works |
| Data Masking | [`people.py`](../../src/backend/agents/people.py)<br>[`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_people.py`](../../tests/backend/agents/test_people.py) | Works |
| AI Model | [`investigation/tools.py`](../../src/backend/investigation/tools.py) | [`test_denied_tool_never_executes`](../../tests/backend/agents/test_runner.py) | Works |
| AI Output Validation | [`validate.py`](../../src/backend/investigation/validate.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_decision_gate.py`](../../tests/backend/governance/test_decision_gate.py) | Runs |
| Shared SQLite Store | [`store.py: transaction`](../../src/database/store.py) | [`test_a_rolled_back_change_leaves_no_seal`](../../tests/database/test_audit_chain.py) | Runs |
| Sealed Audit Log | [`store.py: append_audit`](../../src/database/store.py)<br>[`schema.sql`](../../src/database/schema.sql) | [`test_the_database_refuses_to_change_the_audit_log`](../../tests/database/test_audit_chain.py)<br>[`test_an_edit_behind_the_application_is_found`](../../tests/database/test_audit_chain.py) | Runs |
| Encrypted Backup | [`backup_store.py: create`](../../scripts/backup_store.py) | [`test_a_changed_file_or_another_key_does_not_open`](../../tests/database/test_backup.py) | Runs manually, not yet scheduled to run automatically |
| Restore Test | [`backup_store.py: check`](../../scripts/backup_store.py) | [`test_a_backup_restores_one_moment_with_its_audit_log_and_contracts`](../../tests/database/test_backup.py) | Runs manually |
| Four VPBank integration points | No code | Not applicable | Outside the MVP |

The "Kế toán xác nhận" (Accountant confirms) box is step 9 on [page 3](#page-3-investigation-and-verification). See [information security](../quality/security.md) for the comparison against standards and the remaining gaps.

<a id="policy-now"></a>

## Policy Engine and contract documents

The Policy Engine runs deterministic code and makes no model or network calls. The [boundary test](../../tests/backend/architecture/test_boundaries.py) blocks imports of those libraries.

| Task | Code | Test | Status |
|---|---|---|---|
| Look up contract terms for a case | [`policy_engine/service.py: resolve_policy`](../../src/backend/policy_engine/service.py) | [`test_conflicts_are_per_topic_and_independent_of_order`](../../tests/backend/policy_catalog/test_policy_engine.py) | Runs |
| Supply rules to C03 and C05 | [`policy_engine/service.py: test_hypothesis`](../../src/backend/policy_engine/service.py)<br>[`policy_engine/service.py: query_recovery_policy`](../../src/backend/policy_engine/service.py) | [`test_policy_binding_holds_only_related_plans`](../../tests/backend/recovery/test_contract_workflow.py) | Runs |
| Receive files, copy the originals and read the text | [`intake.py`](../../src/backend/policy_intake/intake.py)<br>[`documents.py`](../../src/backend/policy_catalog/documents.py) | [`test_contract_documents.py`](../../tests/backend/policy_catalog/test_contract_documents.py) | Runs |
| AI classifies sentences that describe procedures, and Decision 2 scores the output | [`contract_reader.py`](../../src/backend/policy_intake/contract_reader.py)<br>[`policy_gate.py`](../../src/backend/governance/policy_gate.py) | [`test_policy_gate.py`](../../tests/backend/governance/test_policy_gate.py)<br>[`test_contract_reader.py`](../../tests/backend/policy_catalog/test_contract_reader.py) | Runs, but takes effect only after business owner approval |
| Business owner approves the interpretation or addendum | [`policy_sources.py: review`](../../src/backend/governance/policy_sources.py)<br>[`agreements.py: decide`](../../src/backend/governance/agreements.py) | [`test_only_an_owner_approved_reading_reaches_c03_and_c05_without_changing_the_amount_or_rights`](../../tests/backend/recovery/test_policy_library.py) | Runs |
| Read registered public pages from partners | [`external.py`](../../src/backend/policy_intake/external.py)<br>[`policy_monitor.py`](../../src/backend/api/policy_monitor.py) | [`test_monitor_is_opt_in`](../../tests/backend/api/test_policy_monitor.py) | Runs when enabled, for reference only |

## Notes on reading the diagram

<a id="note-1"></a>
**1. An evidence citation error does not always invalidate the whole report.** The rules remove only the incorrect claim or replace the flawed explanation with a rule-based sentence. If the AI changes an amount, status or cause code from Core, or makes too many errors, all AI-generated text is discarded. A format or scope error invalidates the entire output. See [`validate.py`](../../src/backend/investigation/validate.py).

<a id="note-2"></a>
**2. The two agents handle risk scores differently.** For investigations, a score from 0.35 up to but not including 0.80 allows one rewrite. After that, the system uses rule-based text. For proposals, any result other than "đạt" (pass) blocks signing and handoff until a new version is available. Template-based proposals must also go through Decision 2. So when AI is off, the plan is still visible but cannot yet be signed in `enforce` mode.

<a id="note-3"></a>
**3. Drafting can happen early, but signing cannot.** Recovery can prepare a draft before the accountant confirms. The R13 gate blocks signing and handoff with code 409 `confirmation_required`.

<a id="note-4"></a>
**4. A few AI calls take place outside the two agents.** These are [reading contract procedures](../../src/backend/policy_intake/contract_reader.py), [writing short notes](../../src/backend/presentation/note.py) and [suggesting column name matches](../../src/backend/api/column_mapping.py). All three use reduced data and go through Decision 2. Terra also [rewrites accountants’ comments as lessons](../../src/backend/investigation/lesson.py) and [condenses the lessons](../../src/backend/knowledge/digest.py). A lesson is used only after someone confirms it. [Cloud OCR](../../src/backend/policy_intake/cloudflare_ocr.py) is optional and requires separate configuration. It sends an unmasked image of the scanned area when the user clicks and does not go through Decision 2.

<a id="note-5"></a>
**5. Memory includes unresolved cases.** Similar cases are always from the same business. Open cases are marked `still_open` and `resolution_proven=false` so the agent can distinguish them from precedents with supporting evidence. A new reconciliation rebuilds the memory. The previous version is not used for cases in the new reconciliation.

<a id="note-6"></a>
**6. The boxes in Core represent steps within a single call.** They are not separate services. Core reads fees and deadlines through `build_policy` in `policy_catalog`. The `policy_engine` package supports investigations and proposals. Both belong to C12.

<a id="note-7"></a>
**7. The channel examples reflect decisions made under the BRD.** The code reaches the same decision to retain them conditionally. The weaknesses noted earlier stem from the data selected: COD via GHN on WEB for MCH-018, QR via VNPAY on WEB for MCH-011, and a remaining COD shortfall of VND 1,723,585 via J&T.
