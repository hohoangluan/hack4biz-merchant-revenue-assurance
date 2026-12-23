# Finora: system overview

**Finora tells accountants which payments are due, how much is still missing, who is holding the money and what to do next.** The code calculates every figure. Two AI agents identify causes and draft proposals. People confirm, sign and carry out the actions outside Finora.

This is the official L0 and L1 architecture document. Detailed designs are in [C01 to C14](components/). The [implementation map](architecture/implementation-map.md) links each box in the diagram to the code and tests. The diagram is available in [PDF](architecture/finora-system-architecture.pdf) and [draw.io](architecture/finora-system-architecture.drawio) formats.

## 1. The problem and the users

A multichannel retailer receives payments through payment gateways, wallets, cards, COD, marketplaces and bank transfers. Each channel has its own fees, schedule and payout statement. The total can look right even when one order is short and one customer has been charged twice.

| User | Decisions to make | Screen |
|---|---|---|
| Accountant, primary user | Whether the cause is correct, what to do about the amount, whether to sign at step one | Accountant workspace |
| Business owner, buyer | Whether to sign at step two, whether to keep or switch channels, what the data may be used for | Business owner screen |

The MVP has no screen for banks.

## 2. Principles

1. **The code establishes the financial facts.** Core calculates net amounts, due dates, matches, obligations and proposed amounts.
2. **AI proposes, the code checks.** AI cannot change amounts, statuses, permissions or approvers.
3. **People decide.** The accountant confirms the cause. An authorised person signs.
4. **Make it clear when there is insufficient evidence.** Ambiguous amounts remain in the unallocated section. Missing data appears as unknown, not 0.
5. **Each decision is tied to a data snapshot.** If the data changes, a new decision is required.
6. **Finora does not transfer money, post entries to live books or submit disputes.** Handoffs to partners and banks are simulated.

## 3. Architecture overview

![Page 1: system overview, from data sources to handoff and new evidence](architecture/page-1.png)

Follow the numbers from 1 to 15. The system checks the source (2) of the data (1), then freezes the data as a snapshot in the Evidence Store (3). Core calculates amounts and dates (4), records obligations (5) and opens cases (6). The Investigation Agent identifies the cause (7), the system checks the AI-generated text (8) and the accountant confirms the cause (9). The Recovery Agent drafts a proposal (10), the system checks the proposal again (11) and an authorised person signs (12). Finora generates a simulated receipt (13). The action is carried out in another system (14). The monitoring component waits for evidence and checks again on the due date (15). New evidence goes back to step 1.

**Signatures and receipts do not reduce obligations.** Only new evidence processed by Core can close a case.

## 4. Technology and processes

The MVP runs two processes using `python -B scripts/run_services.py`.

| Process | Function | Code |
|---|---|---|
| Web gateway, port 8080 | Serves the user interface and forwards `/api/*` requests | [`src/frontend/server.mjs`](../src/frontend/server.mjs) |
| Application, port 8000 | API, Core, two agents, scheduler and embedded SQLite | [`src/backend/api/server.py`](../src/backend/api/server.py) |

The application is a modular monolith. [Boundary tests](../tests/backend/architecture/test_boundaries.py) prevent packages from making calls in the wrong direction. Both ports listen only on the local machine.

## 5. Layers and components

The three capability layers are Understand, Resolve and Prevention & Improvement. They share a common foundation.

| Layer | Component | Responsibilities | Outside its decision authority | Code |
|---|---|---|---|---|
| Foundation | C01 Data Integration | Receive files, standardise data, check sources and duplicates, create data snapshots | Whether there is a match or mismatch, the cause | [`data_integration`](../src/backend/data_integration/) |
| Understand | C02 Financial Intelligence | Forecasting, matching, obligations, cause codes, metrics | Actions, approvers | [`financial_intelligence`](../src/backend/financial_intelligence/) |
| Understand | C03 Investigation Agent | Hypotheses, supporting evidence, counter-evidence, missing evidence | Amounts, case closure | [`investigation`](../src/backend/investigation/) |
| Understand | C04 Human Verification | Record the accountant’s decision on the cause | Amounts, approval signatures | [`investigation/human.py`](../src/backend/investigation/human.py) |
| Resolve | C05 Recovery | Filter actions, select one and prepare a draft | Amounts, signing authority, sending automatically | [`recovery`](../src/backend/recovery/) |
| Resolve | C06 Resolution | Case lifecycle, simulated handoff, closure and reopening | Automatically treating a receipt as payment received | [`resolution`](../src/backend/resolution/) |
| Prevention & Improvement | C07 Channel Review | Rules-based channel recommendations | Switching providers automatically | [`channel_review`](../src/backend/channel_review/) |
| Prevention & Improvement | C08 Channel Scenarios | Recalculate costs using the business owner’s assumptions | Treating assumptions as actual figures | [`channel_review/simulation.py`](../src/backend/channel_review/simulation.py), [`economics.py`](../src/backend/channel_review/economics.py) |
| Foundation | C09 Shared State | Snapshots, transactions, outbox, logs | Business logic | [`shared_state`](../src/backend/shared_state/), [`src/database`](../src/database/) |
| Foundation | C10 Orchestrator | Task sequencing, event delivery, duplicate prevention | Financial conclusions | [`orchestrator`](../src/backend/orchestrator/) |
| Foundation | C11 Trust & Governance | Permissions, signing thresholds, consent, AI output checks | Causes, amounts | [`governance`](../src/backend/governance/) |
| Foundation | C12 Policy Engine | Look up contracts, fees, deadlines and SOPs applicable on the relevant date | Approving documents on its own, selecting actions | [`policy_engine`](../src/backend/policy_engine/), [`policy_catalog`](../src/backend/policy_catalog/) |
| Foundation | C13 Merchant Experience | Two user interfaces and role-specific read models | Recalculating amounts | [`presentation`](../src/backend/presentation/), [`src/frontend/public`](../src/frontend/public/) |
| Foundation | C14 Business Knowledge | Recurring patterns, similar cases, confirmed notes | Using knowledge as evidence | [`knowledge`](../src/backend/knowledge/) |

## 6. Understanding the payment

![Page 2: Core reconciliation by obligation](architecture/page-2.png)

- **Net amount and dates.** Calculated using the contract, Appendix A, cut-off time and holiday calendar. For COD, the due date is 7 business days after the order is placed.
- **Matching (R04).** The difference must be VND 0. Bank transfers are considered from day D to D+5. The match must be unique in both directions. If two possibilities remain, the cause is only suspected.
- **Classification (R06).** The organisers’ 22 codes, plus technical codes `ENG_*` when no conclusion can be reached.
- **Priority (R07).** Customers’ money comes first, followed by payments nearing the response deadline, then by amount.

Example ORD-00047: the carrier collected VND 436,000 and charged a fee of VND 17,540. The net amount of VND 418,460 was due on 14 Sep, and the grace period ended on 15 Sep. For ORD-02186, VND 120,990 is still within the grace period, so the only action is to schedule a check for 4 Dec.

**Simulation Tool** treats each possible match as a hypothesis. The [tool](../src/backend/investigation/simulation.py) finds matches that account for the full amount on a copy of the data, then [reconciles the entire shop again](../src/backend/investigation/recheck.py) as if the match were correct. It rejects a match if an order receives an amount other than expected, a fee differs from the contract or the outstanding amount on another order increases. If a contract term is missing, the tool records that the check could not be completed. If two matches both close the books, the wording in the evidence or the transaction time must distinguish between them. Otherwise, the question is left open. The code extracts the order IDs mentioned and prepares a record of each possible match for the Agent to compare. If the Agent leaves the question open when only one match allocates the payments correctly to the orders identified by ID, it is asked to reconsider once. Each hypothesis tests up to 8 pairs. Results are labelled "Phép thử, không phải bằng chứng" (Test, not evidence). They do not update balances and cannot be used to substantiate a claim.

![Page 3: investigation, AI output checks and the R13 gate](architecture/page-3.png)

**R13 gate.** The accountant confirms, corrects or rejects the cause. Corrections and rejections require a reason. The amount remains unchanged in all three cases. Finora can prepare a draft in advance, but a draft involving money cannot be signed or handed off without confirmation. The API returns 409 `confirmation_required`. Evidence requests for VND 0 and scheduled checks do not require this confirmation. If the facts change, the previous confirmation is no longer valid.

## 7. Handling the payment

![Page 4: proposal, signing, handoff, closure and reopening](architecture/page-4.png)

1. [Recovery Planner](../src/backend/recovery/policy.py) queries the Policy Engine, then filters for permitted actions and their associated amounts, evidence and signing routes.
2. The Recovery Agent selects one action from that list. If the model fails, the rules make the selection instead.
3. The [signing rules](../src/backend/governance/approval.py) require two different people if the related amounts total more than VND 1,000,000 or the action involves a book correction. If the total is exactly VND 1,000,000 and there is no book correction, one person is required. When two people are required, the accountant signs first.
4. At handoff, the system rechecks the version, obligation, confirmation, checkpoint and signer permissions in a single transaction. Resubmitting the same request returns the original receipt.
5. The case closes only when Core finds that the evidence is sufficient and relates to the correct payment.

Example ORD-00373: the customer was charged VND 931,000 twice for one order. The excess belongs to the customer. If a refund instruction for VND 400,000 is pending, the additional amount that can be proposed is 0. Once that instruction is completed, VND 531,000 remains and a new proposal is required.

**Policy Engine** is deterministic code and makes no model calls. It returns one of six statuses: `resolved`, `not_found`, `expired`, `not_effective`, `conflict`, `unknown`. AI can help read the procedures in an uploaded contract. Those procedures take effect only after the business owner approves them. An approved appendix changes procedures or deadlines, not amounts already finalised.

## 8. Channel recommendations and data consent

![Page 5: channel metrics, recommendations and consent](architecture/page-5.png)

[Channel Review](../src/backend/channel_review/rules.py) uses rules only. Each channel for each business receives a decision: keep, switch, add or remove. A switch is recommended only if customers can use the alternative, the owner agrees and the net benefit is positive for the same set of transactions. If these conditions are not yet met, the decision is to keep the channel provisionally, with a review date. The closest VPBank alternative is always listed, even when pricing is not yet available for comparison.

The business owner grants or withdraws consent for each purpose separately. The MVP only allows a preview of field names.

## 9. Data and transactions

A single SQLite file holds the entire state. The [library documentation](../src/database/README.md) explains how to back it up.

- **History is never overwritten.** Each edit creates a new version. A pointer identifies the version currently in use.
- **Each data zone has one owner.** [`zones.py`](../src/backend/shared_state/zones.py) prevents a component from writing to another component’s zone.
- **Check the version before writing.** The writer specifies the version it read. If the versions differ, the system returns 409 and writes nothing.
- **All changes succeed or all are rolled back.** Case changes, log entries and events are part of a single `BEGIN IMMEDIATE` transaction.
- **No model calls while a transaction is open.**

## 10. Component interaction

Immediate operations are function calls. Post-write tasks go through an outbox in the same SQLite database. [`events.py`](../src/backend/orchestrator/events.py) is the authoritative list.

| Event / command | Sender → recipient | How it runs in the MVP |
|---|---|---|
| DataSnapshotReady | C01 → C02 | Direct call in the pipeline |
| ReconcileRequested | C13 → C02 | Recalculation command |
| FindingsPublished / FindingChanged | C02 → C06, C07 | Included with the finalised reconciliation. C13 and C14 also read FindingsPublished |
| VerificationRequired | C02 → C03, C04 | Included with the finalised reconciliation |
| EvidenceProposed / HumanDecisionRecorded | C03, C04 → C02 | **Not yet implemented.** New evidence comes in through C01 |
| InvestigationCompleted / HumanDispositionRecorded | C03, C04 → C14 | Outbox |
| VerifiedDraftCandidate | C05 → C11 | Direct call to check the draft |
| ResolutionPlanProposed | C05 → C06, C11 | Outbox |
| ApprovalRecorded | C11 → C06 | Outbox |
| RequestHandoff / ReportProgress | C13 → C06 | User command |
| HandoffRecorded / CaseReopened | C06 → C13 | On-screen read model |
| CaseOutcomeRecorded | C06 → C14 | Outbox |
| OutcomeEvidenceReceived | C01 → C02, C06 | Replay of simulated evidence |
| OutcomeVerified | C02 → C06, C07 | Included with the finalised reconciliation |
| NewMonitoringData | C01 → C07 | Read model after new data arrives |
| GoalsOrConstraintsChanged / StrategySelected | C10 → C07 | Outbox |
| KnowledgeUpdated | C14 → C03, C05, C07, C13 | Read model |
| ConfirmKnowledge / RejectKnowledge / AddBusinessNote / EscalateAlert | C13 → C11, C14 | User commands |
| ConsentGranted / ConsentRevoked | C11 → C10 | Outbox |

**Consistency rules:**

- Events are only published after the data has been written. Redelivering the same event does not produce a second result.
- Reports, recommendations and signatures are tied to a specific reconciliation version. Late results from an earlier version are rejected.

## 11. Information security

![Page 6: three layers of checks on each request, data masking before sending to AI, log sealing and encrypted backups](architecture/page-6.png)

Finora protects data at three points. **On entry to the system:** each request passes through the web gateway, followed by permission and signature checks. **When communicating with the AI model:** buyer data is masked first and the response is checked afterwards. **In storage:** logs are tamper-evident, backups are encrypted and restores are tested.

The team has checked the controls against Annex A of ISO/IEC 27001:2022, the standard VPBank maintains, and Circulars 09/2020 and 53/2026 of the State Bank of Vietnam. This is a self-assessment by the team. Finora is not yet certified. Finora is not yet connected to any VPBank system. The full table, integration points and eight outstanding tasks are in [information security](quality/security.md).

| Risk | Preventive measures |
|---|---|
| Inadvertently reading another business’s data | Permissions are checked at the API, in the agent’s tools and in the data store. Every record carries a business ID |
| Self-approval or signing twice | When two signatures are required, they must come from two separate accounts. When one is enough, the person who prepared the request may sign only if they hold signing authority. Permissions are checked again at signing and handoff |
| Splitting amounts to bypass a threshold | Related portions of the same obligation are added together before the total is checked against the threshold |
| Using data for the wrong purpose | Separate, versioned consent for each purpose. Only the business owner can grant or withdraw consent |
| Inability to trace a decision | The log records the person, time, action and version in the same transaction |
| Altering or deleting logs | The database rejects update and delete commands. Each entry is sealed with a SHA-256 hash linked to the previous entry, so even direct changes to the file are detected |
| Exposing buyer data to the AI model | Names are replaced with labels. Phone numbers, email addresses, addresses and account numbers are removed. The data is scanned again before it is sent |
| Data loss or exposure of backups | Backups are encrypted with AES-256-GCM while the system is running. A command is available to test restores |
| Vulnerable libraries | A component inventory [SBOM](quality/sbom.json) and a command to scan against public vulnerability lists |

Login sessions use a signed cookie with `HttpOnly` and `SameSite=Strict`, valid for 8 hours. It selects a demo account and does not yet authenticate the user’s actual identity. Set `FINORA_COOKIE_SECURE=1` when running behind HTTPS.

The web server adds security headers to every response and limits calls to 1,200 per minute per session and login attempts to 60 per minute per address. It returns `429` if either limit is exceeded. The standards mapping table and outstanding gaps are in [information security](quality/security.md).

## 12. What AI does and where it stops

**AI is useful for reading large volumes of supporting documents, weighing hypotheses and writing explanations that busy people can understand.** Financial calculations must be accurate to the last dong, repeatable and verifiable, so they are handled by code.

| | Investigation Agent (C03) | Recovery Agent (C05) |
|---|---|---|
| Question | What caused the difference and what evidence is still missing? | Which of the permitted actions should come first? |
| Tools | Nine read-only tools, including `read_trace`, `read_records`, `read_contract`, `find_similar_cases` and `simulate_allocation` | No tools. Receives a pre-filtered list of actions |
| Limits | 8 tool calls, 6 rounds | Must preserve the actions, amounts and basis of calculation |
| Stops when | The report is valid, time runs out, the call limit is reached, the scope is breached or the format is wrong twice | The selection is valid, time runs out or the facts are changed |
| Fallback | Rules-based report | Rules-based course of action |

The default time limit is 75 seconds per run, with a maximum of 45 seconds per call. See the [prompt documentation](submission/prompt-engineering.md).

**The Investigation Agent receives domain knowledge before it reads the case.** The system prompt for each run includes confirmed accounting lessons, agreed practices, applicable terms and a guide to that type of difference. Accountants’ comments do not go straight into memory. Finora rewrites them as general rules, filters out duplicate or conflicting lessons and solves the same order again with the answer hidden. Only lessons that pass go forward for confirmation by a named individual. An explanation without a payment match provides no answer to test against, so it is marked `unchecked` and awaits human confirmation only. If an accountant rejects a conclusion, the lessons used are suspended. See [C03](components/c03-ai-verification.md#learning-from-the-accountant) and [C14](components/c14-business-knowledge.md) for details.

**Output checks have two steps.**

1. Rules check the format, scope, supporting evidence and amounts. If the evidence is incorrect, the item is discarded. If the AI changes an amount or status set by Core, all its wording is discarded and only the statements already checked against the records remain.
2. Gemini Decision 2 assigns a warning score to each question. The scores have not been calibrated to represent the probability of error. The code takes the highest score and applies the thresholds.

| Highest score | Investigation report | Recommended action |
|---|---|---|
| Below 0.35 | Use the AI wording | May proceed to signing |
| 0.35 to below 0.80 | Rewrite once. If it still fails, use rules-based wording | Block signing and handoff |
| 0.80 or above, missing score or error | Use rules-based wording | Block signing and handoff |

Rules-based recommendations must also undergo this scoring step. So when AI is switched off or Decision 2 fails, accountants still have the figures, evidence and proposed course of action, but cannot sign in the default `enforce` mode. To unlock signing, they must create a new version or edit the draft, then rerun the scoring step. Previous signatures do not carry over to the new version. Approvers can still reject the recommendation. The two thresholds are internal benchmarks with no statistical basis yet. A passing score does not replace a signature.

**Data leaving the server**

| Recipient | What is sent | What is not sent |
|---|---|---|
| OpenAI-compatible model gateway, `cx/gpt-6.1-terra` | Minimum facts from the masked case, facts for short notes, accountants’ explanations and masked lessons for rewriting and summarisation, contract procedure labels, column names already in the dictionary | Buyer names, phone numbers and addresses, API keys |
| Google, `gemini-decision-2` | Draft and masked facts | As above |
| Cloud OCR, optional | Image of the scanned area when the user clicks to read it again. **The image is not masked** | Automatically sending the entire file |

Cloud OCR requires separate configuration, bypasses Decision 2 and only lets users compare results. Local OCR does not send any data externally.

## 13. Monitoring and reopening cases

The [timer](../src/backend/api/case_monitor.py) runs every 300 seconds within the application. It does not call AI, sign or make claims.

- **Due date reached.** A payment is only deemed overdue if the bank statement covers the date to be checked. Missing bank statements are flagged as missing data.
- **Payment received.** Close the case if paid in full. Otherwise, leave the outstanding balance open.
- **Payment reversed.** The case is reopened. The previous report becomes part of the case history and a new investigation run is required.
- **Error.** Retry at increasing intervals, up to five times, then stop and display the error in the log.

## 14. Handling incidents

| Incident | What Finora does | What the user sees |
|---|---|---|
| Agent model does not respond | Uses a rules-based report and action plan | Amount, evidence and the label "Theo quy tắc" (Rules-based) |
| Decision 2 fails | Fails closed | Rules-based wording. No proposals can be signed yet |
| Reconciliation version has changed | Rejects the write, 409 | Prompt to reload and sign the new version |
| Terms conflict or have expired | Returns `conflict`, `expired` or `unknown` without choosing for the user | What is missing and what needs verification |
| Evidence arrives late | Retains the original version, finalises a new session and recalculates | Closed, still open or reopened |
| Core detects an imbalance | Does not release that reconciliation version | The previous version remains available for use |
| Database error | Rolls back the entire transaction | Error 503, no partial writes |

## 15. User experience for two roles

The accountant opens the work queue and sees the amount, cause, supporting evidence and next step. The business owner sees amounts by channel, items awaiting signature and recommendations. Users can open the orders and supporting documents behind any metric. The conventions are set out in the [design system](design/design-system.md).

## 16. MVP limitations and path to production

| Current MVP | Replace with | When to change |
|---|---|---|
| One application process, SQLite | PostgreSQL, database-level locking | When two or more processes or zero-downtime updates are needed |
| Demo account selection | OIDC, multi-factor authentication, session management | Before the first real user |
| Files on the server | Encrypted object storage, retention policies | Before receiving real supporting documents |
| In-app timer | Durable queue and worker | When there are two or more processes or long-running background tasks |
| CSV, XLSX, PDF imports | Bank statement integration, VietQR for each order | Once an agreement and a bank test environment are in place |
| Simulated handoff | Integration with each partner, including reconciliation of responses | Once contracts and permissions to act are in place |
| Model gateway for the trial version | Data processing agreement, cost and quality monitoring | Before sending real data |

The VPBank integrations shown in the diagram have not yet been built.

Figures to inform decisions: [processing capacity](quality/capacity.md), [deployment location, CapEx and OpEx](quality/deployment-capex-opex.md), [growth plan](quality/growth-plans.md), [model selection by difficulty](quality/model-tiers.md).

## 17. Verification

- **Calculations.** [50 forecasting cases](../tests/backend/financial_intelligence/test_forecast_practice.py), [invariants across the full dataset](../tests/backend/financial_intelligence/test_full_dataset_invariants.py) and [four demo scenarios](../tests/backend/financial_intelligence/test_demo_situations.py).
- **Signing and R13.** [Cause confirmation](../tests/backend/api/test_finding_confirmation.py), [signing thresholds](../tests/backend/governance/test_governance.py), [end-to-end workflow](../tests/backend/e2e/test_demo_workflow.py).
- **Information security.** [Log sealing](../tests/database/test_audit_chain.py), [encrypted backup and recovery](../tests/database/test_backup.py), [headers and rate limiting](../tests/frontend/security.test.mjs), [power loss during a transaction](../scripts/check_service_resilience.py).
- **Live AI, 23 Dec 2026.** Four demo cases, prompts `investigation.v12` and `recovery.v6`. Both agents returned AI results for 4/4 cases. No amounts were changed and no buyer data was exposed. Median times were 14 seconds for investigation and 16 seconds for a proposal. ORD-00655 displays a rules-based proposal because penalties are a sensitive category.
- **Six publicly reported incidents, live AI, 23 Dec 2026.** Each incident was reconstructed as two simulated cases with the same amount, one without and one with the decisive evidence. 11 cases required AI, with five runs per case using prompt `investigation.v12`: 55/55 runs were correct, 11/11 cases produced the same result on every run, and there were no incorrect matches. Of the four cases with sufficient evidence for a match, the rules left all four open. This dataset was used to correct the system, so this was not a blind test. See the [incident dataset](../datasets/incident-cases/README.md).
- **Learning from the accountant, live AI, 23 Dec 2026.** After the accountant explained the shop's own recording conventions, 12/12 subsequent orders were resolved, compared with 0/12 beforehand. See the [learning assessment](../datasets/hard-cases/README.md#can-the-agent-learn).

A sample of four cases is not sufficient to draw conclusions about real-world accuracy. See also the [evaluation report](submission/evaluation.md).

## 18. Requirements traceability

Requirement IDs follow the [BRD](brd/brd.md).

| Requirement | Component | Rules |
|---|---|---|
| BR-01, BR-02 | C01, C02, C12 | R01 to R05 |
| BR-03, BR-04 | C02, C05, C06, C11 | R03, R05 to R08 |
| BR-05, BR-09 | C03, C04, C14 | R06, R09, R13 |
| BR-06, BR-08 | C06, C09, C11 | R01, R05, R08, R09 |
| BR-07 | C07, C08, C13 | R10, R11 |
| BR-10 | C10, C13 | R12, partially met |
| BR-11 | C04, C06, C10 | R13, handoff still simulated |
