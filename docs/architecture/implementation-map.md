# Bản đồ triển khai: sơ đồ đối chiếu với mã

**Mọi ô của phần MVP đều có mã chạy hoặc bước mô phỏng ghi rõ.** Phần kết nối VPBank chưa xây. Bảy ghi chú ở cuối nêu chỗ mã chi tiết hơn chữ trong hình.

Cách kiểm nhanh: mở [PDF sơ đồ](finora-system-architecture.pdf), chọn một ô, tìm cùng tên trong bảng của trang đó, mở mã rồi mở bài kiểm thử. Kiến trúc tổng thể nằm trong [tổng quan hệ thống](../finora-system-overview.md).

| Trạng thái | Nghĩa |
|---|---|
| Chạy | Có mã trong sản phẩm, chạy với dữ liệu cục bộ |
| Mô phỏng | Có luồng và biên nhận, không tác động ra ngoài |
| Bên ngoài | Người hoặc hệ thống khác thực hiện |
| Ngoài MVP | Chưa xây |

Bảng chỉ ghi bài tiêu biểu. Chạy một bài bằng `python -m pytest -q <tệp>`, chạy bộ giao diện bằng `node tests/frontend/run.mjs`.

## Trang 1. Tổng quan

![Trang 1](page-1.png)

| Ô trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Policy Engine | [`policy_engine/service.py: resolve_policy`](../../src/backend/policy_engine/service.py)<br>[`resolver.py: resolve_case`](../../src/backend/policy_catalog/resolver.py) | [`test_every_lookup_works_with_no_model_and_no_network`](../../tests/backend/policy_catalog/test_policy_engine.py) | Chạy |
| Evidence Store (3) | [`snapshot.py: assemble_snapshot`](../../src/backend/data_integration/snapshot.py)<br>[`store.py`](../../src/database/store.py) | [`test_snapshot_identity_follows_content_not_receipt`](../../tests/backend/data_integration/test_snapshots.py) | Chạy |
| Partner Adapters (2) | [`merchant_files.py: check`](../../src/backend/data_integration/merchant_files.py)<br>[`data_integration/evidence.py: prepare_evidence`](../../src/backend/data_integration/evidence.py) | [`test_wrong_shop_duplicate_invalid_date_conflict_and_no_silent_overwrite`](../../tests/backend/api/test_source_import.py) | Chạy với tệp. Kết nối trực tiếp ngoài MVP |
| Data Sources (1) | [`data_integration/service.py: ingest_package`](../../src/backend/data_integration/service.py)<br>[`source_import.py: publish_files`](../../src/backend/api/source_import.py) | [`test_intake.py`](../../tests/backend/data_integration/test_intake.py) | Chạy với dataset BTC và tệp tải lên |
| Reconciliation Core (4) | [`engine.py: evaluate`](../../src/backend/financial_intelligence/engine.py) | [`test_full_dataset_invariants.py`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Chạy |
| Obligation Ledger (5) | [`model.py: Obligation`](../../src/backend/financial_intelligence/model.py)<br>[`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py) | [`test_customer_money_obligations`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Chạy |
| Case Management (6) | [`resolution/api.py: sync_cases`](../../src/backend/resolution/api.py)<br>[`lifecycle.py: transition`](../../src/backend/resolution/lifecycle.py) | [`test_resolution_domain.py`](../../tests/backend/resolution/test_resolution_domain.py) | Chạy |
| Monitoring & Orchestration (15) | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py)<br>[`orchestrator/service.py: Orchestrator`](../../src/backend/orchestrator/service.py) | [`test_case_monitor.py`](../../tests/backend/api/test_case_monitor.py) | Chạy |
| Evidence & Simulation Tools | [`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py)<br>[`investigation/simulation.py: AllocationTrial`](../../src/backend/investigation/simulation.py)<br>[`ways.py: plans_for_case`](../../src/backend/investigation/ways.py)<br>[`settle.py: settling`](../../src/backend/investigation/settle.py) | [`test_simulation_leaves_ledger_snapshot_and_release_untouched`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Investigation Memory | [`retrieval.py: find_similar_cases`](../../src/backend/knowledge/retrieval.py)<br>[`feedback.py: proven_ways`](../../src/backend/knowledge/feedback.py)<br>[`retrieval.py: search_knowledge`](../../src/backend/knowledge/retrieval.py) | [`test_domain.py`](../../tests/backend/knowledge/test_domain.py)<br>[`test_knowledge_is_context_not_case_evidence`](../../tests/backend/investigation/test_investigation.py) | Chạy, [ghi chú 5](#note-5) |
| Investigation Agent (7) | [`investigation/agent.py: investigate`](../../src/backend/investigation/agent.py)<br>[`runner.py: run_agent`](../../src/backend/agents/runner.py) | [`test_investigation.py`](../../tests/backend/investigation/test_investigation.py) | Chạy |
| Human Verification (9) | [`human.py: record_disposition`](../../src/backend/investigation/human.py)<br>[`governance/evidence.py: require_confirmed`](../../src/backend/governance/evidence.py) | [`test_finding_confirmation.py`](../../tests/backend/api/test_finding_confirmation.py) | Chạy |
| Recovery Planner | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py) | [`test_cod_overdue_uses_net_obligation`](../../tests/backend/recovery/test_proposals.py) | Chạy |
| Recovery Agent (10) | [`recovery/agent.py: select`](../../src/backend/recovery/agent.py) | [`test_agent_cannot_select_unlisted_action_or_change_amount`](../../tests/backend/recovery/test_proposals.py) | Chạy |
| Accountant & Owner Workspace (12) | [`accountant.py: workspace`](../../src/backend/presentation/accountant.py)<br>[`owner.py: inbox`](../../src/backend/presentation/owner.py)<br>[`owner-approvals.js`](../../src/frontend/public/js/views/owner-approvals.js) | [`accountant.test.mjs`](../../tests/frontend/accountant.test.mjs)<br>[`owner.test.mjs`](../../tests/frontend/owner.test.mjs) | Chạy |
| Handoff Control (13) | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py) | [`test_first_handoff_rechecks_review_and_an_interrupted_one_leaves_no_receipt`](../../tests/backend/governance/test_decision_gate.py) | Mô phỏng |
| Thực hiện ngoài Finora (14) | Không có mã | Không áp dụng | Bên ngoài |
| AI Output Validation (8, 11) | [`validate.py: checked_report`](../../src/backend/investigation/validate.py)<br>[`checks.py: verify`](../../src/backend/recovery/checks.py)<br>[`output_guard.py: review_output`](../../src/backend/governance/output_guard.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_validate_narrative.py`](../../tests/backend/investigation/test_validate_narrative.py)<br>[`test_output_guard.py`](../../tests/backend/governance/test_output_guard.py)<br>[`test_decision_review.py`](../../tests/backend/recovery/test_decision_review.py) | Chạy, [ghi chú 1](#note-1) và [2](#note-2) |
| Access Control | [`pii.py: mask_pii`](../../src/backend/agents/pii.py)<br>[`llm.py: OpenAICompatibleLLM`](../../src/backend/agents/llm.py) | [`test_buyer_pii_never_reaches_initial_or_follow_up_messages`](../../tests/backend/agents/test_runner.py) | Chạy, [ghi chú 4](#note-4) |
| Mô hình cho hai agent | [`llm.py: OpenAICompatibleLLM`](../../src/backend/agents/llm.py) | [`test_live_investigation_smoke`](../../tests/backend/investigation/test_investigation.py) | Bên ngoài. Test live cần khóa API |
| Gemini Decision 2 | [`gemini_decision.py: score_checks`](../../src/backend/agents/gemini_decision.py) | [`test_gemini_decision.py`](../../tests/backend/agents/test_gemini_decision.py)<br>[`test_live_decision_detects_an_unsafe_edit`](../../tests/backend/recovery/test_decision_review.py) | Bên ngoài. Test live cần khóa API |
| Channel Inputs | [`vpbank.py: public_terms`](../../src/backend/channel_review/vpbank.py)<br>[`economics.py: alternatives`](../../src/backend/channel_review/economics.py) | [`test_vpbank_public_terms.py`](../../tests/backend/channel_review/test_vpbank_public_terms.py) | Chạy |
| Channel Review | [`channel_review/api.py: recommend`](../../src/backend/channel_review/api.py)<br>[`rules.py: decide`](../../src/backend/channel_review/rules.py) | [`test_no_step_of_the_review_reaches_a_model`](../../tests/backend/channel_review/test_review.py) | Chạy |
| Owner Dashboard | [`owner.py: dashboard`](../../src/backend/presentation/owner.py) | [`test_owner_channels.py`](../../tests/backend/presentation/test_owner_channels.py)<br>[`owner-channels.test.mjs`](../../tests/frontend/owner-channels.test.mjs) | Chạy |
| Consent Registry | [`consent.py: grant_consent`](../../src/backend/governance/consent.py)<br>[`consent.py: revoke_consent`](../../src/backend/governance/consent.py) | [`test_only_owner_can_grant_and_revoke_consent`](../../tests/backend/governance/test_governance.py) | Chạy |
| Điểm nối VPBank | Không có mã | Không áp dụng | Ngoài MVP |
| Trust & Governance | [`authz.py: require`](../../src/backend/governance/authz.py)<br>[`audit.py: record_audit`](../../src/backend/governance/audit.py) | [`test_governance.py`](../../tests/backend/governance/test_governance.py)<br>[`test_trust.py`](../../tests/backend/api/test_trust.py) | Chạy |
| Nền tảng: hai tiến trình | [`server.mjs`](../../src/frontend/server.mjs)<br>[`server.py`](../../src/backend/api/server.py)<br>[`run_services.py`](../../scripts/run_services.py) | [`test_api.py`](../../tests/backend/api/test_api.py) | Chạy |
| Nền tảng: SQLite, nhật ký | [`store.py`](../../src/database/store.py)<br>[`zones.py`](../../src/backend/shared_state/zones.py) | [`test_transaction_commits_state_audit_and_event_together_or_not_at_all`](../../tests/database/test_artifacts.py) | Chạy |

| Mũi tên trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Data Sources → Partner Adapters | [`merchant_files.py: read_table`](../../src/backend/data_integration/merchant_files.py) | [`test_all_supported_formats_without_filenames_or_saved_mappings`](../../tests/backend/api/test_auto_source_import.py) | Chạy |
| Partner Adapters → Evidence Store, "Đã kiểm" | [`source_import.py: publish_files`](../../src/backend/api/source_import.py) | [`test_preview_commit_mapping_retry_reload_and_receipts`](../../tests/backend/api/test_source_import.py) | Chạy |
| Evidence Store → Policy Engine, "Hợp đồng" | [`__init__.py: build_policy`](../../src/backend/policy_catalog/__init__.py) | [`test_first_and_last_effective_days_are_inside_the_contract`](../../tests/backend/policy_catalog/test_policy_engine.py) | Chạy |
| Policy Engine → Core, "Phí, lịch, hạn" | [`forecast.py: forecast_order`](../../src/backend/financial_intelligence/forecast.py)<br>[`__init__.py: build_policy`](../../src/backend/policy_catalog/__init__.py) | [`test_practice_set_50_of_50`](../../tests/backend/financial_intelligence/test_forecast_practice.py) | Chạy, [ghi chú 6](#note-6) |
| Evidence Store → Core, "Phiên chốt" | [`pipeline.py: evaluate_snapshot`](../../src/backend/api/pipeline.py) | [`test_same_inputs_same_canonical_release`](../../tests/backend/financial_intelligence/test_run_modes.py) | Chạy |
| Evidence Store → Tools, "Dữ liệu được phép đọc" | [`scope.py: CaseScope`](../../src/backend/investigation/scope.py) | [`test_other_merchants_records_and_unlinked_records_are_refused`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Core → Obligation Ledger | [`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py) | [`test_integrity_passed_and_ledger_consistent`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Chạy |
| Obligation Ledger → Case Management | [`cases.py: case_refs`](../../src/backend/contracts/cases.py)<br>[`resolution/api.py: sync_cases`](../../src/backend/resolution/api.py) | [`test_btc_case_routes`](../../tests/backend/contracts/test_cases.py) | Chạy |
| Case Management → Monitoring, "Hẹn kiểm" | [`outcome.py: recheck_due`](../../src/backend/resolution/outcome.py) | [`test_recheck_waits_for_its_day_then_becomes_an_open_case`](../../tests/backend/api/test_case_monitor.py) | Chạy |
| Monitoring → Core | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py) | [`test_missing_statement_is_reported_and_never_read_as_missing_money`](../../tests/backend/api/test_case_monitor.py) | Chạy |
| Case Management → Investigation Agent | [`orchestrator/service.py: investigate`](../../src/backend/orchestrator/service.py)<br>[`investigation/api.py: run_investigation`](../../src/backend/investigation/api.py) | [`test_three_cases_ai_and_fallback`](../../tests/backend/investigation/test_investigation.py) | Chạy |
| Investigation Agent ↔ Tools, "Truy vấn" và "Kết quả" | [`runner.py: run_agent`](../../src/backend/agents/runner.py)<br>[`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py) | [`test_first_reads_consume_two_calls_of_the_budget`](../../tests/backend/investigation/test_first_reads.py) | Chạy |
| Investigation Memory → Tools | [`tools.py: find_similar_cases`](../../src/backend/investigation/tools.py) | [`test_build_uses_real_releases_isolated_and_retry_safe`](../../tests/backend/knowledge/test_domain.py) | Chạy |
| Investigation Memory → Investigation Agent, "Nạp vào prompt" | [`briefing.py: briefing`](../../src/backend/investigation/briefing.py)<br>[`digest.py`](../../src/backend/knowledge/digest.py) | [`test_a_solved_case_becomes_a_lesson_for_the_next_one`](../../tests/backend/investigation/test_lesson.py)<br>[`test_digest.py`](../../tests/backend/knowledge/test_digest.py) | Chạy |
| Human Verification → Investigation Memory, "Bài học" | [`lesson.py: teach`](../../src/backend/investigation/lesson.py)<br>[`feedback.py: record_review`](../../src/backend/knowledge/feedback.py) | [`test_a_solved_case_becomes_a_lesson_for_the_next_one`](../../tests/backend/investigation/test_lesson.py)<br>[`test_agreement_is_counted_once_per_case_and_ranks_the_lesson_first`](../../tests/backend/knowledge/test_feedback.py) | Chạy |
| Investigation Agent → Cổng AI → Human Verification, "Đã kiểm" | [`validate.py: checked_report`](../../src/backend/investigation/validate.py)<br>[`output_guard.py: review_output`](../../src/backend/governance/output_guard.py) | [`test_investigation_holds_after_at_most_one_correction`](../../tests/backend/investigation/test_investigation.py) | Chạy, [ghi chú 1](#note-1) |
| Human Verification → Recovery Agent, "Kèm báo cáo" | [`governance/evidence.py: confirmation`](../../src/backend/governance/evidence.py) | [`test_confirmation_opens_the_same_draft_and_the_confirmer_may_sign_first`](../../tests/backend/api/test_finding_confirmation.py) | Chạy, [ghi chú 3](#note-3) |
| Recovery Planner → Recovery Agent, "Được phép" | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py)<br>[`recovery/agent.py: select`](../../src/backend/recovery/agent.py) | [`test_agent_cannot_select_unlisted_action_or_change_amount`](../../tests/backend/recovery/test_proposals.py) | Chạy |
| Recovery Agent → Cổng AI → Workspace, "Đã kiểm" | [`narrative.py: reviewed`](../../src/backend/recovery/narrative.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_incomplete_or_failed_review_cannot_authorize`](../../tests/backend/recovery/test_decision_review.py) | Chạy, [ghi chú 2](#note-2) |
| Workspace → Handoff Control, "Đủ chữ ký" | [`approval.py: record_approval`](../../src/backend/governance/approval.py) | [`test_signers_must_be_distinct_and_decision_is_final`](../../tests/backend/governance/test_governance.py) | Chạy |
| Handoff Control → Bên ngoài, "Bàn giao" | [`handoff.py: HandoffRecord`](../../src/backend/resolution/handoff.py) | [`test_two_handoffs_remain_independently_auditable`](../../tests/backend/api/test_handoff_audit_matrix.py) | Mô phỏng |
| Bên ngoài → Data Sources, "Chứng từ mới" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py)<br>[`source_import.py: publish_files`](../../src/backend/api/source_import.py) | [`test_recover_full_first_receipt_and_confirm_twice_after_restart`](../../tests/backend/api/test_receipt_recovery.py) | Người dùng đưa tệp vào |
| Access Control → Mô hình, "Đã che" | [`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_buyer_pii_never_reaches_initial_or_follow_up_messages`](../../tests/backend/agents/test_runner.py) | Chạy |
| Mô hình → AI Output Validation, "Kết quả" | [`runner.py: run_agent`](../../src/backend/agents/runner.py) | [`test_one_format_mistake_gets_one_correction_without_quoting_the_answer`](../../tests/backend/agents/test_runner.py) | Chạy |
| Core → Channel Review, "Số liệu cùng phiên chốt" | [`analytics.py: channel_baseline`](../../src/backend/financial_intelligence/analytics.py)<br>[`channel_review/api.py: channel_metrics`](../../src/backend/channel_review/api.py) | [`test_only_the_current_checked_release_of_the_same_shop_is_reviewed`](../../tests/backend/channel_review/test_review.py) | Chạy |
| Channel Inputs → Channel Review | [`economics.py: compare`](../../src/backend/channel_review/economics.py) | [`test_permission_service_and_price_are_all_required`](../../tests/backend/channel_review/test_rules.py) | Chạy |
| Channel Review → Owner Dashboard | [`owner.py: recommendations`](../../src/backend/presentation/owner.py) | [`owner-review.test.mjs`](../../tests/frontend/owner-review.test.mjs) | Chạy |
| Owner Dashboard → Consent Registry | [`owner-consent.js`](../../src/frontend/public/js/views/owner-consent.js)<br>[`orchestrator/service.py: change_consent`](../../src/backend/orchestrator/service.py) | [`owner.test.mjs`](../../tests/frontend/owner.test.mjs) | Chạy |

## Trang 2. Đối soát theo nghĩa vụ

![Trang 2](page-2.png)

Các ô 3 đến 11 và Monitoring trùng với trang 1. Bảng dưới chỉ ghi phần mở rộng của Core và các mũi tên mới.

| Ô trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Evidence Store, loại bản phát lại | [`snapshot.py: merge_records`](../../src/backend/data_integration/snapshot.py)<br>[`snapshot.py: snapshot_digest`](../../src/backend/data_integration/snapshot.py) | [`test_append_quarantines_conflicting_incoming_identity`](../../tests/backend/data_integration/test_snapshots.py) | Chạy |
| Payout Calculator | [`forecast.py: expected_components`](../../src/backend/financial_intelligence/forecast.py)<br>[`forecast.py: payout_dates`](../../src/backend/financial_intelligence/forecast.py) | [`test_practice_set_50_of_50`](../../tests/backend/financial_intelligence/test_forecast_practice.py) | Chạy |
| Matching Engine | [`matching.py: transfer_gaps`](../../src/backend/financial_intelligence/matching.py)<br>[`matching.py: build_index`](../../src/backend/financial_intelligence/matching.py) | [`test_only_day_d_and_d_plus_five_are_candidates`](../../tests/backend/investigation/test_simulation.py)<br>[`test_one_dong_off_is_infeasible_and_moves_nothing`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Allocation Engine | [`matching.py: resolve_transfers`](../../src/backend/financial_intelligence/matching.py)<br>[`integrity.py: check_integrity`](../../src/backend/financial_intelligence/integrity.py) | [`test_two_obligations_and_one_credit_stay_open_and_unallocated`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Obligation Ledger | [`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py)<br>[`customer_balance.py: customer_balance`](../../src/backend/financial_intelligence/customer_balance.py) | [`test_signed_reversals_do_not_create_a_second_debit_or_payout`](../../tests/backend/financial_intelligence/test_customer_and_settlement.py) | Chạy |
| Exposure Calculator | [`diagnosis.py: _finalize_states`](../../src/backend/financial_intelligence/diagnosis.py)<br>[`customer_balance.py: max_new_request_vnd`](../../src/backend/financial_intelligence/customer_balance.py) | [`test_customer_gross_and_new_request_are_independent`](../../tests/backend/financial_intelligence/test_customer_and_settlement.py) | Chạy |
| Exception Classifier | [`diagnosis.py: diagnose`](../../src/backend/financial_intelligence/diagnosis.py)<br>[`cases.py: cause_status`](../../src/backend/contracts/cases.py) | [`test_demo_situations.py`](../../tests/backend/financial_intelligence/test_demo_situations.py)<br>[`test_finding_vi.py`](../../tests/backend/presentation/test_finding_vi.py) | Chạy |
| Priority Engine | [`case_priority.py: priority_key`](../../src/backend/policy_catalog/case_priority.py) | [`test_duplicate_capture_uses_customer_gross_and_tops_queue`](../../tests/backend/recovery/test_proposals.py) | Chạy |

| Mũi tên trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Evidence Store → Payout Calculator | [`engine.py: index_context`](../../src/backend/financial_intelligence/engine.py) | [`test_row_order_does_not_matter`](../../tests/backend/financial_intelligence/test_metamorphic.py) | Chạy |
| Payout Calculator → Matching Engine, "Dự kiến" | [`engine.py: evaluate`](../../src/backend/financial_intelligence/engine.py) | [`test_ord_00047_cod_not_remitted`](../../tests/backend/financial_intelligence/test_demo_situations.py) | Chạy, [ghi chú 6](#note-6) |
| Matching Engine → Allocation Engine, "Ứng viên" | [`matching.py: resolve_transfers`](../../src/backend/financial_intelligence/matching.py) | [`test_trial_and_engine_share_one_rule`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Allocation Engine → Obligation Ledger, "Đã khớp và chưa phân bổ" | [`matching.py: _allocate`](../../src/backend/financial_intelligence/matching.py)<br>[`verification.py: build_tasks`](../../src/backend/financial_intelligence/verification.py) | [`test_bank_lines_classified_by_relation`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Chạy |
| Obligation Ledger → Exposure → Classifier, "Số dư", "Chênh lệch" | [`diagnosis.py: _finalize_states`](../../src/backend/financial_intelligence/diagnosis.py) | [`test_accounting_only_cases_have_zero_exposure`](../../tests/backend/financial_intelligence/test_full_dataset_invariants.py) | Chạy |
| Classifier → Priority Engine, "Phát hiện" | [`cases.py: case_refs`](../../src/backend/contracts/cases.py)<br>[`case_priority.py: priority_rank`](../../src/backend/policy_catalog/case_priority.py) | [`test_btc_case_routes`](../../tests/backend/contracts/test_cases.py) | Chạy |
| Priority Engine → Case Management, "Hàng đợi" | [`resolution/api.py: queue`](../../src/backend/resolution/api.py) | [`test_first_sync_computes_and_persists_every_merchant`](../../tests/backend/api/test_api.py) | Chạy |
| Case → Investigation → R13 → Recovery → Ký | [`orchestrator/service.py: investigate`](../../src/backend/orchestrator/service.py)<br>[`orchestrator/service.py: propose`](../../src/backend/orchestrator/service.py) | [`test_situation`](../../tests/backend/e2e/test_demo_workflow.py) | Chạy |
| Ký → Handoff → Bên ngoài → Data Sources → Partner Adapters | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py)<br>[`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_partial_pending_completed_and_duplicate_survive_restart_and_refresh`](../../tests/backend/api/test_refund_receipts.py) | Bàn giao mô phỏng, phần còn lại chạy |
| Case Management → Monitoring, "Còn hạn" | [`outcome.py: recheck_due`](../../src/backend/resolution/outcome.py) | [`test_early_check_inside_grace_only_sets_the_next_date`](../../tests/backend/api/test_case_monitor.py) | Chạy |
| Monitoring → Evidence Store | [`case_monitor.py: evidence_cut`](../../src/backend/api/case_monitor.py)<br>[`pipeline.py: committed_snapshot`](../../src/backend/api/pipeline.py) | [`test_missing_statement_is_reported_and_never_read_as_missing_money`](../../tests/backend/api/test_case_monitor.py) | Chạy |
| Partner Adapters → Evidence Store, "Chứng từ đã kiểm, tính lại" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_failed_publication_rolls_back_every_write_and_checks_pointer_revision`](../../tests/backend/api/test_refund_receipts.py) | Chạy |

**Số trong ba ví dụ.** ORD-00047 ròng 418.460 đồng, ORD-02186 ròng 120.990 đồng và kiểm lại 4/12, ORD-00315 đã nhận đủ 113.958 đồng và còn 2.042 đồng phí chưa ghi sổ. Chạy lại Core trên dataset ngày 22/12/2026 ra đúng các số này.

## Trang 3. Điều tra và xác minh

![Trang 3](page-3.png)

| Ô trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Unresolved Finding (6) | [`released_case.py`](../../src/backend/contracts/released_case.py)<br>[`scope.py: CaseScope`](../../src/backend/investigation/scope.py) | [`test_relations_projection_and_engine_authority`](../../tests/backend/investigation/test_investigation.py) | Chạy |
| Investigation Agent (7) | [`investigation/agent.py: investigate`](../../src/backend/investigation/agent.py) | [`test_agent_simulates_competing_hypotheses_and_leaves_the_cause_open`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Read-only Tools | [`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py) | [`test_invalid_claims_tool_scope_and_budget`](../../tests/backend/investigation/test_investigation.py) | Chạy |
| Access Control | [`runner.py: ReadTool`](../../src/backend/agents/runner.py)<br>[`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_out_of_scope_read_still_blocks_after_first_reads`](../../tests/backend/investigation/test_first_reads.py) | Chạy |
| Evidence & Knowledge | [`tools.py: read_contract`](../../src/backend/investigation/tools.py)<br>[`retrieval.py: search_knowledge`](../../src/backend/knowledge/retrieval.py) | [`test_second_review_reloads_sources_and_separates_contract_and_playbook`](../../tests/backend/investigation/test_investigation.py) | Chạy |
| Simulation Tool | [`investigation/simulation.py: AllocationTrial`](../../src/backend/investigation/simulation.py) | [`test_a_simulation_can_never_carry_a_claim_or_a_hypothesis`](../../tests/backend/investigation/test_simulation.py)<br>[`test_search_is_bounded_and_says_so`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Simulation Tool, "Đối soát lại cả cửa hàng" | [`recheck.py: recheck`](../../src/backend/investigation/recheck.py)<br>[`links.py: checked_links`](../../src/backend/investigation/links.py) | [`test_the_run_is_a_trial_and_changes_nothing`](../../tests/backend/investigation/test_recheck.py)<br>[`test_a_match_that_does_not_reconcile_is_refused`](../../tests/backend/investigation/test_recheck.py) | Chạy |
| Simulation Tool, "Giờ bill với giờ tiền về" | [`timing.py`](../../src/backend/investigation/timing.py) | [`test_time_settles_only_what_it_can_prove`](../../tests/backend/investigation/test_timing.py) | Chạy |
| Bước 1: kiểm bằng quy tắc | [`validate.py: checked_report`](../../src/backend/investigation/validate.py)<br>[`validate.py: narrative_issue`](../../src/backend/investigation/validate.py) | [`test_engine_tampering_drops_all_prose`](../../tests/backend/investigation/test_validate_narrative.py) | Chạy, [ghi chú 1](#note-1) |
| Bước 2: đọc điểm rủi ro | [`output_guard.py: review_output`](../../src/backend/governance/output_guard.py)<br>[`gemini_decision.py: score_checks`](../../src/backend/agents/gemini_decision.py) | [`test_guard_drops_private_fields_and_fails_closed`](../../tests/backend/governance/test_output_guard.py) | Chạy |
| Ba khoảng điểm 0,35 và 0,80 | [`decision_review.py: REVIEW_AT`](../../src/backend/governance/decision_review.py)<br>[`output_guard.py: review_output`](../../src/backend/governance/output_guard.py) | [`test_incomplete_or_failed_review_cannot_authorize`](../../tests/backend/recovery/test_decision_review.py) | Chạy, [ghi chú 2](#note-2) |
| Hai mô hình bên ngoài | [`llm.py: OpenAICompatibleLLM`](../../src/backend/agents/llm.py)<br>[`gemini_decision.py: score_checks`](../../src/backend/agents/gemini_decision.py) | [`test_no_redirect_no_general_retry_and_no_sensitive_error`](../../tests/backend/agents/test_gemini_decision.py) | Bên ngoài |
| Human Verification, R13 (9) | [`human.py: record_disposition`](../../src/backend/investigation/human.py)<br>[`governance/evidence.py: needs_confirmation`](../../src/backend/governance/evidence.py) | [`test_correcting_or_rejecting_needs_a_reason_and_closes_the_draft`](../../tests/backend/api/test_finding_confirmation.py) | Chạy |
| Recovery Agent (10) | [`recovery/api.py: propose`](../../src/backend/recovery/api.py) | [`test_proposals.py`](../../tests/backend/recovery/test_proposals.py) | Chạy, [ghi chú 3](#note-3) |
| Evidence Request | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py) | [`test_zero_value_request_needs_no_confirmation`](../../tests/backend/api/test_finding_confirmation.py) | Chạy, gửi đi là mô phỏng |
| Partner Adapters (2), Official Reconciliation (4) | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py)<br>[`engine.py: evaluate`](../../src/backend/financial_intelligence/engine.py) | [`test_receipt_recovery.py`](../../tests/backend/api/test_receipt_recovery.py) | Chạy |
| Kế toán giải thích, Viết lại thành bài học | [`lesson.py: options`](../../src/backend/investigation/lesson.py)<br>[`lesson.py: teach`](../../src/backend/investigation/lesson.py) | [`test_text_about_one_case_is_not_kept`](../../tests/backend/investigation/test_lesson.py)<br>[`test_options_offer_only_free_money`](../../tests/backend/investigation/test_lesson.py) | Chạy |
| Giải lại đơn đó | [`lesson.py: teach`](../../src/backend/investigation/lesson.py), hàm `_replay` | [`test_a_lesson_that_does_not_reproduce_the_answer_is_not_kept`](../../tests/backend/investigation/test_lesson.py)<br>[`test_known_lessons_are_not_repeated_or_contradicted_silently`](../../tests/backend/investigation/test_lesson.py) | Chạy |
| Kế toán xác nhận | [`lifecycle.py: confirm`](../../src/backend/knowledge/lifecycle.py)<br>[`feedback.py: record_review`](../../src/backend/knowledge/feedback.py) | [`test_a_wrong_reading_takes_its_lesson_out_of_use`](../../tests/backend/knowledge/test_feedback.py)<br>[`test_a_withdrawn_lesson_stops_at_once`](../../tests/backend/investigation/test_lesson.py) | Chạy |
| Investigation Memory | [`briefing.py: briefing`](../../src/backend/investigation/briefing.py)<br>[`digest.py`](../../src/backend/knowledge/digest.py) | [`test_a_reading_the_accountant_confirmed_leads_the_next_briefing`](../../tests/backend/investigation/test_lesson.py)<br>[`test_digest.py`](../../tests/backend/knowledge/test_digest.py) | Chạy |

| Mũi tên trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Finding → Investigation Agent | [`investigation/api.py: run_investigation`](../../src/backend/investigation/api.py) | [`test_terra_first_turn_exposes_only_masked_claimable_reads`](../../tests/backend/investigation/test_first_reads.py) | Chạy |
| Agent ↔ Read-only Tools ↔ Access Control ↔ Evidence & Knowledge | [`tools.py: InvestigationTools`](../../src/backend/investigation/tools.py)<br>[`scope.py: CaseScope`](../../src/backend/investigation/scope.py) | [`test_denied_tool_never_executes`](../../tests/backend/agents/test_runner.py) | Chạy |
| Agent ↔ Simulation Tool, "Giả thuyết" và "Kết quả thử" | [`tools.py: simulate_allocation`](../../src/backend/investigation/tools.py) | [`test_identical_call_is_answered_once_and_costs_nothing`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| Simulation Tool → Agent, "Dấu hiệu của từng cách" | [`recheck.py: signs`](../../src/backend/investigation/recheck.py)<br>[`case_file.py`](../../src/backend/investigation/case_file.py) | [`test_the_tickets_of_competing_orders_reach_the_agent`](../../tests/backend/investigation/test_recheck.py) | Chạy |
| Kiểm → Agent, "Trả lại một lần" | [`investigation/agent.py: investigate`](../../src/backend/investigation/agent.py)<br>[`recheck.py: singled_out`](../../src/backend/investigation/recheck.py) | [`test_a_refuted_match_goes_back_to_the_agent_once_with_the_reason`](../../tests/backend/investigation/test_recheck.py)<br>[`test_money_left_open_against_a_named_way_is_questioned_once`](../../tests/backend/investigation/test_recheck.py) | Chạy |
| Agent → Bước 1, "Báo cáo điều tra" | [`validate.py: checked_report`](../../src/backend/investigation/validate.py) | [`test_grounded_ai_prose_is_kept_and_ungrounded_prose_replaced`](../../tests/backend/investigation/test_validate_narrative.py) | Chạy |
| Vùng agent → Mô hình ngoài, "Chỉ dữ liệu đã che" | [`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_buyer_pii_never_reaches_initial_or_follow_up_messages`](../../tests/backend/agents/test_runner.py) | Chạy, [ghi chú 4](#note-4) |
| Mô hình ngoài → Vùng kiểm, "Kết quả mô hình" | [`runner.py: run_agent`](../../src/backend/agents/runner.py) | [`test_malformed_or_mismatched_answers_fail_the_entire_batch`](../../tests/backend/agents/test_gemini_decision.py) | Chạy |
| Bước 1 → Bước 2 → ba khoảng điểm | [`output_guard.py: review_output`](../../src/backend/governance/output_guard.py) | [`test_investigation_holds_after_at_most_one_correction`](../../tests/backend/investigation/test_investigation.py) | Chạy |
| Vùng kiểm → Human Verification | [`accountant.py: dossier`](../../src/backend/presentation/accountant.py) | [`test_accountant_dossier_shows_the_trial_and_opens_its_records`](../../tests/backend/investigation/test_simulation.py) | Chạy |
| R13, "Đủ căn cứ". Recovery Agent có thể soạn nháp trước, R13 chặn lúc ký và bàn giao | [`governance/evidence.py: require_confirmed`](../../src/backend/governance/evidence.py) | [`test_money_cannot_be_signed_or_handed_off_before_confirmation`](../../tests/backend/api/test_finding_confirmation.py) | Chạy |
| R13 → Evidence Request, "Chưa đủ" | [`governance/evidence.py: human_review`](../../src/backend/governance/evidence.py)<br>[`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py) | [`test_objection_pauses_approved_plan_and_keeps_balance`](../../tests/backend/recovery/test_evidence_gate.py) | Chạy |
| Evidence Request → Partner Adapters → Core, "Chứng từ mới" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_new_evidence_makes_the_confirmation_stale`](../../tests/backend/api/test_finding_confirmation.py) | Người dùng đưa chứng từ vào |
| R13 → Kế toán giải thích, "Lý do của kế toán" | [`lesson.py: teach`](../../src/backend/investigation/lesson.py) | [`test_a_corrected_cause_teaches_without_an_allocation`](../../tests/backend/investigation/test_lesson.py) | Chạy |
| Investigation Memory → Investigation Agent, "Nạp vào system prompt của đơn sau" | [`briefing.py: briefing`](../../src/backend/investigation/briefing.py) | [`test_a_solved_case_becomes_a_lesson_for_the_next_one`](../../tests/backend/investigation/test_lesson.py) | Chạy |

**Ví dụ ORD-70109 và ORD-70111.** Đơn mô phỏng do nhóm viết, kế toán trong phép đo cũng là mô phỏng. Cách đo và giới hạn ở [bộ ca khó](../../datasets/hard-cases/README.md).

**Ví dụ ORD-00655.** Doanh thu 146.100 đồng, phạt 15.000 đồng, thực nhận 131.100 đồng. Hành động hiện tại là xin căn cứ, đề nghị 0 đồng. Bài liên quan: [phạt không tự tạo quyền đòi tiền](../../tests/backend/investigation/test_counterevidence.py).

## Trang 4. Phê duyệt, bàn giao, mở lại

![Trang 4](page-4.png)

| Ô trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Recovery Planner | [`recovery/policy.py: options_for`](../../src/backend/recovery/policy.py)<br>[`policy_engine/service.py: query_recovery_policy`](../../src/backend/policy_engine/service.py) | [`test_fee_claim_excludes_penalty_and_other_merchants_contract`](../../tests/backend/recovery/test_contract_workflow.py) | Chạy |
| Recovery Agent (10) | [`recovery/agent.py: select`](../../src/backend/recovery/agent.py)<br>[`checks.py: verify`](../../src/backend/recovery/checks.py) | [`test_review_guards.py`](../../tests/backend/recovery/test_review_guards.py) | Chạy |
| Recovery Workflow | [`recovery/api.py: propose`](../../src/backend/recovery/api.py)<br>[`recovery/api.py: revise`](../../src/backend/recovery/api.py)<br>[`approval.py: related_amount`](../../src/backend/governance/approval.py) | [`test_parts_of_one_case_or_obligation_share_the_two_signer_threshold`](../../tests/backend/governance/test_governance.py) | Chạy |
| Named Approvers (12) | [`approval.py: approval_requirement`](../../src/backend/governance/approval.py)<br>[`identity.py`](../../src/backend/governance/identity.py) | [`test_approval_threshold_and_engine_authority`](../../tests/backend/governance/test_governance.py) | Chạy với tài khoản demo |
| Approval Record | [`approval.py: write_approval`](../../src/backend/governance/approval.py) | [`test_stale_approval_does_not_publish_to_the_new_version`](../../tests/backend/governance/test_governance.py) | Chạy |
| Version Check | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py)<br>[`approval.py: check_obligations`](../../src/backend/governance/approval.py) | [`test_delayed_handoff_cannot_use_a_fully_signed_replacement`](../../tests/backend/governance/test_decision_gate.py)<br>[`test_approval_membership.py`](../../tests/backend/api/test_approval_membership.py) | Chạy |
| Handoff Receipt (13) | [`handoff.py: handoff_id`](../../src/backend/resolution/handoff.py) | [`test_handoff_audit_matrix.py`](../../tests/backend/api/test_handoff_audit_matrix.py) | Mô phỏng |
| Thực hiện ngoài Finora (14) | Không có mã | Không áp dụng | Bên ngoài |
| Partner Adapters (2) | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py)<br>[`refund_receipts.py: supplement`](../../src/backend/data_integration/refund_receipts.py) | [`test_invalid_or_foreign_rows_never_authorize_a_partial_file`](../../tests/backend/api/test_refund_receipts.py) | Chạy |
| Reconciliation Core (4) | [`customer_balance.py: customer_balance`](../../src/backend/financial_intelligence/customer_balance.py)<br>[`outcomes.py: close_outcomes`](../../src/backend/financial_intelligence/outcomes.py) | [`test_partial_refund_cannot_offset_another_charge`](../../tests/backend/financial_intelligence/test_customer_and_settlement.py) | Chạy |
| Case Lifecycle (6) | [`resolution/api.py: evaluate_outcomes`](../../src/backend/resolution/api.py)<br>[`lifecycle.py: advance`](../../src/backend/resolution/lifecycle.py) | [`test_closure_needs_pinned_incremental_net_and_no_open_successor`](../../tests/backend/resolution/test_resolution_domain.py) | Chạy |
| Investigation Memory | [`build.py: build_knowledge`](../../src/backend/knowledge/build.py)<br>[`lifecycle.py: confirm`](../../src/backend/knowledge/lifecycle.py)<br>[`lesson.py: teach`](../../src/backend/investigation/lesson.py)<br>[`feedback.py: record_review`](../../src/backend/knowledge/feedback.py) | [`test_later_outcomes_require_dated_receipts_and_the_same_adjusting_partner`](../../tests/backend/knowledge/test_domain.py)<br>[`test_lesson.py`](../../tests/backend/investigation/test_lesson.py)<br>[`test_feedback.py`](../../tests/backend/knowledge/test_feedback.py) | Chạy, [ghi chú 5](#note-5) |
| Monitoring | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py) | [`test_scheduler_applies_owner_context_without_starting_models`](../../tests/backend/api/test_case_monitor.py) | Chạy |

| Mũi tên trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Planner → Agent, "Được phép" | [`recovery/agent.py: select`](../../src/backend/recovery/agent.py) | [`test_agent_cannot_select_unlisted_action_or_change_amount`](../../tests/backend/recovery/test_proposals.py) | Chạy |
| Agent → Workflow, "Nháp" | [`narrative.py: reviewed`](../../src/backend/recovery/narrative.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_one_batch_scoped_redacted_and_veto_only`](../../tests/backend/recovery/test_decision_review.py) | Chạy |
| Workflow → Approvers, "Bản hợp lệ" | [`decision_review.py: blocks`](../../src/backend/governance/decision_review.py) | [`test_enabling_review_prevents_each_unreviewed_signature_but_permits_rejection`](../../tests/backend/governance/test_decision_gate.py) | Chạy |
| Approvers → Workflow, "Trả lại" | [`resolution/api.py: reject`](../../src/backend/resolution/api.py) | [`owner.test.mjs`](../../tests/frontend/owner.test.mjs)<br>[`accountant.test.mjs`](../../tests/frontend/accountant.test.mjs) | Chạy. Mã gọi là `reject`, phải có lý do |
| Planner → Workflow, "Hành động theo mẫu, không cần AI" | [`fallback.py: fallback`](../../src/backend/recovery/fallback.py) | [`test_review_guards.py`](../../tests/backend/recovery/test_review_guards.py)<br>[`test_disabled_or_unsafe_context_makes_no_request`](../../tests/backend/recovery/test_decision_review.py) | Chạy khi soạn, [ghi chú 2](#note-2) |
| Version Check → Workflow, "Đổi phiên, lập và ký lại" | [`binding.py: proposal_guard`](../../src/backend/resolution/binding.py) | [`test_old_recovery_receipt_allows_a_new_proposal_without_reusing_signatures`](../../tests/backend/recovery/test_decision_review.py) | Chạy |
| Approvers → Approval Record, "Ký theo phiên" | [`approval.py: record_approval`](../../src/backend/governance/approval.py) | [`test_exact_active_version_two_distinct_signers_and_simulated_progress`](../../tests/backend/recovery/test_proposals.py) | Chạy |
| Approval Record → Version Check, "Đủ chữ ký" | [`resolution/api.py: handoff`](../../src/backend/resolution/api.py) | [`test_membership_revoked_after_signature_blocks_both_paths`](../../tests/backend/api/test_approval_membership.py) | Chạy |
| Version Check → Handoff Receipt, "Còn hiệu lực" | [`handoff.py: handoff_id`](../../src/backend/resolution/handoff.py) | [`test_first_handoff_rechecks_review_and_an_interrupted_one_leaves_no_receipt`](../../tests/backend/governance/test_decision_gate.py) | Mô phỏng |
| Handoff Receipt → Bên ngoài | Không có mã | Không áp dụng | Bên ngoài. Finora không gửi |
| Bên ngoài → Partner Adapters, "Chứng từ mới" | [`receipts.py: process_receipts`](../../src/backend/api/receipts.py) | [`test_cod_handover_acknowledgement_and_split_bank_receipts`](../../tests/backend/api/test_receipt_recovery.py) | Người dùng đưa chứng từ vào |
| Partner Adapters → Core, "Tính lại" | [`pipeline.py: evaluate_snapshot`](../../src/backend/api/pipeline.py) | [`test_simultaneous_confirmations_do_not_double_count_and_pending_can_fail`](../../tests/backend/api/test_refund_receipts.py) | Chạy |
| Bên ngoài → Case Lifecycle, đối tác từ chối hoặc im lặng | [`resolution/api.py: report_progress`](../../src/backend/resolution/api.py)<br>[`resolution/api.py: reminder_due`](../../src/backend/resolution/api.py) | [`test_partner_response.py`](../../tests/backend/recovery/test_partner_response.py) | Chạy. Kế toán nhập phản hồi. Từ chối thì trả về bước điều tra, im lặng 5 ngày làm việc thì nhắc |
| Core → Case Lifecycle, "Kết quả" | [`outcome.py: verified_outcome`](../../src/backend/resolution/outcome.py) | [`test_split_receipts_require_full_evidence_before_closing_an_order_or_a_batch`](../../tests/backend/resolution/test_resolution_domain.py) | Chạy |
| Case Lifecycle → Memory, "Đóng / mở" | [`harvest.py`](../../src/backend/knowledge/harvest.py)<br>[`build.py: build_knowledge`](../../src/backend/knowledge/build.py) | [`test_outcome_metadata_is_idempotent_and_bad_legacy_item_cannot_hide_other_case`](../../tests/backend/knowledge/test_domain.py) | Chạy, [ghi chú 5](#note-5) |
| Case Lifecycle → Monitoring, "Còn mở, hẹn kiểm" | [`outcome.py: recheck_due`](../../src/backend/resolution/outcome.py) | [`test_due_watch_reopens_without_recording_a_recovery`](../../tests/backend/recovery/test_proposals.py) | Chạy |
| Monitoring → Core, "Kiểm lại" | [`case_monitor.py: CaseMonitor`](../../src/backend/api/case_monitor.py) | [`test_credit_closes_and_reversal_reopens_with_a_fresh_investigation`](../../tests/backend/api/test_case_monitor.py) | Chạy |

**Ba ví dụ.** ORD-00373 với 931.000, 400.000 và 531.000 đồng nằm trong [bài hoàn tiền](../../tests/backend/api/test_refund_receipts.py). Ba ca ngoài đề được nạp nguyên tệp trong [bài showcase](../../tests/backend/api/test_showcase.py). Đảo giao dịch rồi mở lại được thử trên khoản 418.460 đồng của ORD-00047 trong [bài theo dõi](../../tests/backend/api/test_case_monitor.py). Cặp số 60.000 và 40.000 đồng của T08 mở rộng chưa có bài kiểm thử riêng.

## Trang 5. Kênh và consent

![Trang 5](page-5.png)

| Ô trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Financial Snapshot | [`channel_review/api.py: pinned`](../../src/backend/channel_review/api.py) | [`test_only_the_current_checked_release_of_the_same_shop_is_reviewed`](../../tests/backend/channel_review/test_review.py) | Chạy |
| Merchant Analytics | [`analytics.py: compute_metrics`](../../src/backend/financial_intelligence/analytics.py)<br>[`analytics.py: channel_baseline`](../../src/backend/financial_intelligence/analytics.py) | [`test_contract_metrics.py`](../../tests/backend/financial_intelligence/test_contract_metrics.py)<br>[`test_observed_baselines`](../../tests/backend/channel_review/test_channel_baseline.py) | Chạy |
| Channel Breakdown | [`rules.py: group_segments`](../../src/backend/channel_review/rules.py)<br>[`owner_position.py: cash_position`](../../src/backend/presentation/owner_position.py) | [`test_rail_mix_reconciles_to_each_store_and_excludes_transit_and_refunds`](../../tests/backend/presentation/test_owner_position.py)<br>[`test_owner_bank_credits.py`](../../tests/backend/api/test_owner_bank_credits.py) | Chạy |
| Evidence Drill-down | [`presentation/evidence.py: evidence_for`](../../src/backend/presentation/evidence.py) | [`test_owner_drilldown_matches_both_the_channel_and_the_discrepancy`](../../tests/backend/api/test_api.py)<br>[`test_orders_never_expose_buyer_fields`](../../tests/backend/api/test_api.py) | Chạy |
| Channel Inputs | [`vpbank.py: public_terms`](../../src/backend/channel_review/vpbank.py)<br>[`economics.py: compare`](../../src/backend/channel_review/economics.py) | [`test_vpbank_requires_real_same_merchant_method_terms_for_every_order`](../../tests/backend/channel_review/test_channel_economics.py) | Chạy |
| Channel Review | [`rules.py: candidates`](../../src/backend/channel_review/rules.py)<br>[`rules.py: decide`](../../src/backend/channel_review/rules.py) | [`test_each_change_wins_only_with_a_positive_net_benefit`](../../tests/backend/channel_review/test_rules.py) | Chạy |
| Recommendation | [`templates.py`](../../src/backend/channel_review/templates.py)<br>[`rules.py: weak_point`](../../src/backend/channel_review/rules.py) | [`test_every_channel_gets_a_sourced_decision_and_a_vpbank_answer`](../../tests/backend/channel_review/test_review.py) | Chạy, [ghi chú 7](#note-7) |
| Owner Dashboard | [`owner.py: dashboard`](../../src/backend/presentation/owner.py)<br>[`owner-dashboard.js`](../../src/frontend/public/js/views/owner-dashboard.js) | [`owner-review.test.mjs`](../../tests/frontend/owner-review.test.mjs) | Chạy |
| Consent Registry | [`consent.py: grant_consent`](../../src/backend/governance/consent.py) | [`owner.test.mjs`](../../tests/frontend/owner.test.mjs)<br>[`test_owner_context_consent_and_drain_replay`](../../tests/backend/e2e/test_demo_workflow.py) | Chạy |
| Consent Check | [`consent.py: require_active`](../../src/backend/governance/consent.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Chạy |
| Preview Only | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Mô phỏng, chỉ tên trường |
| Audit Trail | [`audit.py: audit_trail`](../../src/backend/governance/audit.py) | [`test_audit_and_events_are_merchant_local`](../../tests/backend/shared_state/test_zones.py) | Chạy, xem hai mũi tên cuối |
| Ba điểm nối VPBank | Không có mã | Không áp dụng | Ngoài MVP |

| Mũi tên trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Snapshot → Analytics → Breakdown, "Cùng kỳ" và "KPI" | [`analytics.py: channel_baseline`](../../src/backend/financial_intelligence/analytics.py) | [`test_comparison_windows_use_coverage_not_first_or_last_sale`](../../tests/backend/presentation/test_owner_position.py) | Chạy |
| Breakdown → Drill-down, "Truy nguồn" | [`presentation/evidence.py: evidence_for`](../../src/backend/presentation/evidence.py) | [`test_every_signal_matches_the_owner_channel_projection`](../../tests/backend/channel_review/test_signal_evidence.py) | Chạy |
| Analytics → Channel Review, "Chỉ số và phạm vi" | [`channel_review/api.py: channel_metrics`](../../src/backend/channel_review/api.py) | [`test_cash_and_each_incumbent_stay_separate`](../../tests/backend/channel_review/test_review.py) | Chạy |
| Channel Inputs → Channel Review, "Điều kiện" | [`economics.py: alternatives`](../../src/backend/channel_review/economics.py) | [`test_permission_service_and_price_are_all_required`](../../tests/backend/channel_review/test_rules.py) | Chạy |
| Channel Review → Recommendation, "Xếp hạng" | [`rules.py: decide`](../../src/backend/channel_review/rules.py) | [`test_best_net_benefit_wins_and_ties_prefer_the_reversible_change`](../../tests/backend/channel_review/test_rules.py) | Chạy |
| Recommendation → Owner Dashboard, "Đề xuất" | [`artifacts.py: publish`](../../src/backend/channel_review/artifacts.py)<br>[`owner.py: recommendations`](../../src/backend/presentation/owner.py) | [`test_routes_enforce_principal_scope_and_split_the_two_roles`](../../tests/backend/channel_review/test_review.py) | Chạy |
| Owner Dashboard → Drill-down, "Xem chi tiết" | [`owner.py`](../../src/backend/api/routes/owner.py)<br>[`presentation/evidence.py: evidence_for`](../../src/backend/presentation/evidence.py) | [`test_owner_drilldown_matches_both_the_channel_and_the_discrepancy`](../../tests/backend/api/test_api.py) | Chạy |
| Owner Dashboard → Consent Registry, "Cấp hoặc rút" | [`orchestrator/service.py: change_consent`](../../src/backend/orchestrator/service.py) | [`test_only_owner_can_grant_and_revoke_consent`](../../tests/backend/governance/test_governance.py) | Chạy |
| Consent Registry → Consent Check, "Phiên mới" | [`consent.py: require_active`](../../src/backend/governance/consent.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Chạy |
| Consent Check → Preview, "Hợp lệ" | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Chạy |
| Preview → Audit Trail, "Lưu vết" | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Chạy. Lưu người, mục đích, phiên consent, bản đối soát và giờ |
| Consent Check bị từ chối | [`owner.py: preview`](../../src/backend/api/routes/owner.py) | [`test_consent_before_read`](../../tests/backend/api/test_trust.py) | Trả 403 hoặc 409 và không mở dữ liệu. Lần từ chối vì chưa đồng ý hoặc đã thu hồi được ghi vào nhật ký |

## Trang 6. An toàn thông tin

![Trang 6](page-6.png)

| Ô trong hình | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Accountant & Owner | [`session.py: accounts`](../../src/backend/api/session.py) | [`test_grant_revoke_and_stale_tabs_use_the_same_signed_session`](../../tests/backend/api/test_store_access.py) | Chạy với tài khoản demo, chưa có mật khẩu |
| Web Gateway | [`server.mjs: limiter`](../../src/frontend/server.mjs) | [`security.test.mjs`](../../tests/frontend/security.test.mjs) | Chạy |
| Access Control | [`session.py: read_cookie`](../../src/backend/api/session.py) | [`test_store_access.py`](../../tests/backend/api/test_store_access.py)<br>[`test_cross_merchant_read_and_approval_denied`](../../tests/backend/governance/test_governance.py) | Chạy |
| Approval Control | [`approval.py: approval_requirement`](../../src/backend/governance/approval.py)<br>[`approval.py: record_approval`](../../src/backend/governance/approval.py) | [`test_signers_must_be_distinct_and_decision_is_final`](../../tests/backend/governance/test_governance.py)<br>[`test_threshold_uses_whole_obligation_and_distinct_parts`](../../tests/backend/governance/test_governance.py) | Chạy |
| Data Masking | [`people.py`](../../src/backend/agents/people.py)<br>[`pii.py: mask_pii`](../../src/backend/agents/pii.py) | [`test_people.py`](../../tests/backend/agents/test_people.py) | Chạy |
| Mô hình AI | [`investigation/tools.py`](../../src/backend/investigation/tools.py) | [`test_denied_tool_never_executes`](../../tests/backend/agents/test_runner.py) | Chạy |
| AI Output Validation | [`validate.py`](../../src/backend/investigation/validate.py)<br>[`decision_review.py: review`](../../src/backend/governance/decision_review.py) | [`test_decision_gate.py`](../../tests/backend/governance/test_decision_gate.py) | Chạy |
| Shared SQLite Store | [`store.py: transaction`](../../src/database/store.py) | [`test_a_rolled_back_change_leaves_no_seal`](../../tests/database/test_audit_chain.py) | Chạy |
| Sealed Audit Log | [`store.py: append_audit`](../../src/database/store.py)<br>[`schema.sql`](../../src/database/schema.sql) | [`test_the_database_refuses_to_change_the_audit_log`](../../tests/database/test_audit_chain.py)<br>[`test_an_edit_behind_the_application_is_found`](../../tests/database/test_audit_chain.py) | Chạy |
| Encrypted Backup | [`backup_store.py: create`](../../scripts/backup_store.py) | [`test_a_changed_file_or_another_key_does_not_open`](../../tests/database/test_backup.py) | Chạy bằng tay, chưa có lịch tự động |
| Restore Test | [`backup_store.py: check`](../../scripts/backup_store.py) | [`test_a_backup_restores_one_moment_with_its_audit_log_and_contracts`](../../tests/database/test_backup.py) | Chạy bằng tay |
| Bốn điểm nối VPBank | Không có mã | Không áp dụng | Ngoài MVP |

Ô "Kế toán xác nhận" là bước 9 ở [trang 3](#trang-3-điều-tra-và-xác-minh). Đối chiếu tiêu chuẩn và phần còn thiếu nằm ở [an toàn thông tin](../quality/security.md).

<a id="policy-now"></a>

## Policy Engine và tài liệu hợp đồng

Policy Engine là mã tất định, không gọi mô hình hoặc mạng. [Bài ranh giới](../../tests/backend/architecture/test_boundaries.py) chặn việc nhập các thư viện đó.

| Việc | Mã | Bài kiểm thử | Trạng thái |
|---|---|---|---|
| Hỏi điều khoản cho một hồ sơ | [`policy_engine/service.py: resolve_policy`](../../src/backend/policy_engine/service.py) | [`test_conflicts_are_per_topic_and_independent_of_order`](../../tests/backend/policy_catalog/test_policy_engine.py) | Chạy |
| Cấp quy tắc cho C03 và C05 | [`policy_engine/service.py: test_hypothesis`](../../src/backend/policy_engine/service.py)<br>[`policy_engine/service.py: query_recovery_policy`](../../src/backend/policy_engine/service.py) | [`test_policy_binding_holds_only_related_plans`](../../tests/backend/recovery/test_contract_workflow.py) | Chạy |
| Nhận tệp, chép bản gốc, đọc chữ | [`intake.py`](../../src/backend/policy_intake/intake.py)<br>[`documents.py`](../../src/backend/policy_catalog/documents.py) | [`test_contract_documents.py`](../../tests/backend/policy_catalog/test_contract_documents.py) | Chạy |
| AI phân loại câu thủ tục, chấm bằng Decision 2 | [`contract_reader.py`](../../src/backend/policy_intake/contract_reader.py)<br>[`policy_gate.py`](../../src/backend/governance/policy_gate.py) | [`test_policy_gate.py`](../../tests/backend/governance/test_policy_gate.py)<br>[`test_contract_reader.py`](../../tests/backend/policy_catalog/test_contract_reader.py) | Chạy, chỉ có hiệu lực sau khi chủ duyệt |
| Chủ doanh nghiệp duyệt bản đọc hoặc phụ lục | [`policy_sources.py: review`](../../src/backend/governance/policy_sources.py)<br>[`agreements.py: decide`](../../src/backend/governance/agreements.py) | [`test_only_an_owner_approved_reading_reaches_c03_and_c05_without_changing_the_amount_or_rights`](../../tests/backend/recovery/test_policy_library.py) | Chạy |
| Đọc trang công khai đã đăng ký của đối tác | [`external.py`](../../src/backend/policy_intake/external.py)<br>[`policy_monitor.py`](../../src/backend/api/policy_monitor.py) | [`test_monitor_is_opt_in`](../../tests/backend/api/test_policy_monitor.py) | Chạy khi bật, chỉ để tham khảo |

## Ghi chú khi đọc hình

<a id="note-1"></a>
**1. Lỗi dẫn chứng không luôn xóa cả báo cáo.** Quy tắc bỏ riêng nhận định sai, hoặc thay đoạn giải thích có lỗi bằng câu theo quy tắc. Nếu AI đổi số tiền, trạng thái, mã nguyên nhân của Core hoặc sai quá nhiều, toàn bộ lời AI bị bỏ. Sai định dạng hoặc phạm vi thì hủy cả bản. Xem [`validate.py`](../../src/backend/investigation/validate.py).

<a id="note-2"></a>
**2. Hai agent xử lý điểm rủi ro khác nhau.** Với điều tra, điểm từ 0,35 đến dưới 0,80 cho viết lại một lần, sau đó dùng văn bản theo quy tắc. Với đề xuất, mọi kết quả khác "đạt" khóa ký và bàn giao đến khi có bản mới. Đề xuất theo mẫu cũng phải qua Decision 2. Vì vậy khi tắt AI, phương án vẫn hiện nhưng chưa ký được ở chế độ `enforce`.

<a id="note-3"></a>
**3. Có thể soạn trước, không thể ký trước.** Recovery có thể lập nháp trước khi kế toán xác nhận. Cổng R13 chặn ở bước ký và bàn giao với mã 409 `confirmation_required`.

<a id="note-4"></a>
**4. Còn vài lượt gọi AI ngoài hai agent.** Đó là [đọc thủ tục hợp đồng](../../src/backend/policy_intake/contract_reader.py), [ghi chú ngắn](../../src/backend/presentation/note.py) và [gợi ý ghép tên cột](../../src/backend/api/column_mapping.py). Cả ba dùng dữ liệu rút gọn và qua Decision 2. Terra còn [viết lại lời kế toán thành bài học](../../src/backend/investigation/lesson.py) và [nén các bài học](../../src/backend/knowledge/digest.py). Bài học chỉ dùng khi có người xác nhận. [OCR đám mây](../../src/backend/policy_intake/cloudflare_ocr.py) là tùy chọn, cần cấu hình riêng. Nó gửi ảnh vùng quét chưa che khi người dùng bấm và không qua Decision 2.

<a id="note-5"></a>
**5. Bộ nhớ có cả ca chưa giải quyết.** Ca tương tự luôn cùng doanh nghiệp. Ca còn mở mang `still_open` và `resolution_proven=false`, để agent phân biệt với tiền lệ đã có chứng từ. Bản đối soát mới dựng lại bộ nhớ. Bản cũ không được dùng cho hồ sơ của bản mới.

<a id="note-6"></a>
**6. Các ô trong Core là các bước trong cùng một lời gọi.** Chúng không phải dịch vụ riêng. Core đọc phí và hạn qua `build_policy` của `policy_catalog`. Package `policy_engine` phục vụ điều tra và đề xuất. Cả hai thuộc C12.

<a id="note-7"></a>
**7. Ví dụ kênh là quyết định theo BRD.** Mã cho cùng quyết định giữ có điều kiện. Điểm yếu nêu trước do số liệu chọn: COD qua GHN ở WEB của MCH-018, QR qua VNPAY ở WEB của MCH-011, kèm khoản COD qua J&T còn thiếu 1.723.585 đ.
