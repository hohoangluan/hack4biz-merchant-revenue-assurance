# C10 · Workflow Orchestrator

## Purpose

Answers the question: "When new data arrives or someone clicks a button, what runs next, and does it run twice?" C10 calls the components in the right order, passes events between them and resumes unfinished work. C10 contains no rules for calculating amounts.

Source code: [`src/backend/orchestrator/`](../../src/backend/orchestrator/), with the event log in [`events.py`](../../src/backend/orchestrator/events.py) and background tasks in [`api/background.py`](../../src/backend/api/background.py).

## What it decides and what it does not decide

| Decides | Does not decide |
|---|---|
| Call order and when to retry | Amount, cause, action |
| Whether an event has been processed | User permissions (C11) |
| Record the owner's choices and constraints | Channel recommendations (C07) |

## Inputs and outputs

**Main workflow**

1. Import data (C01) → calculate the snapshot (C02) → record a transaction (C09).
2. `publish`: build lessons (C14), evaluate outcomes and synchronise cases (C06).
3. For the demo case and the case at the head of the queue: investigate (C03), then draft a plan (C05).
4. Calculate channel recommendations (C07).
5. The user confirms, signs and hands off in a simulation. New evidence sends the case back to step 1.

Main functions of `Orchestrator`: `publish`, `investigate`, `propose`, `revise`, `dispose`, `decide_step_two`, `change_context`, `select_strategy`, `change_consent`, `settle`, `drain`.

**Events that go through the outbox**

| Event | Source | Handling |
|---|---|---|
| `ResolutionPlanProposed` | C05 | Attach the plan to the case |
| `ApprovalRecorded` | C11 | Update the status based on the signature |
| `InvestigationCompleted` | C03 | Add the hypothesis to the C14 list of items awaiting approval |
| `HumanDispositionRecorded` | C04 | Record feedback on the lessons used |
| `CaseOutcomeRecorded` | C06 | Save the outcome supported by evidence in C14 |
| `GoalsOrConstraintsChanged` | C10 | Save the owner's constraints and rerun C07 |
| `StrategySelected` | C10 | Save the channel choice |
| `ConsentGranted`, `ConsentRevoked` | C11 | Update consent status |

The remaining events in `EVENTS` are direct calls or data read alongside the snapshot. `EvidenceProposed` and `HumanDecisionRecorded` are explicitly marked as `not_implemented`.

## Rules

Requirements: [BR-06](../brd/brd.md#br-06), [BR-11](../brd/brd.md#br-11).

1. **Each event is processed once.** The `event_receipt` in Z10 prevents repeat processing.
2. **Events are processed in order within each store.** `drain` processes events from oldest to newest while holding the store lock.
3. **Check the snapshot before writing.** Results calculated from an old snapshot are discarded.
4. **No lock is held while waiting for the model.** Users can still view the screen while the AI runs.
5. **No duplicate drafting.** `Progress` rejects a second request on the same case and tells the screen how long it has been waiting.
6. **Rerunning does not change the result.** Running `settle` on the same data writes nothing further.

**Two background tasks**

| Task | Environment variable | Default |
|---|---|---|
| Check cases that are due and close or reopen them ([C06](c06-resolution-lifecycle.md)) | `FINORA_MONITOR_SECONDS` | 300 seconds, 0 disables it |
| Reread registered public policy pages ([C12](c12-policy-engine.md)) | `FINORA_POLICY_REFRESH_HOURS` | Off |

Neither task calls an Agent, signs or hands off.

## Errors and fallback

- AI failure: mark the store as degraded and use the rules-based version. The snapshot is unaffected.
- C14 failure: other steps still run, and the event is kept for a later retry.
- Required event fails: stop at that point without skipping it. The background check retries and reports an error if it still fails.
- Process stops midway: the next run resumes processing events without receipts.

## Testing

- [`test_boundaries.py`](../../tests/backend/architecture/test_boundaries.py): registered events match where they are emitted and handled.
- [`test_case_monitor.py`](../../tests/backend/api/test_case_monitor.py): resumption after an interruption and longer intervals between runs on failure.
- [`test_case_flow.py`](../../tests/backend/api/test_case_flow.py), [`test_demo_workflow.py`](../../tests/backend/e2e/test_demo_workflow.py): full workflow.
- [`test_policy_monitor.py`](../../tests/backend/api/test_policy_monitor.py): rereading policy sources.

## Limitations

- Runs in a single process, with no separate message queue.
- Plans are drafted in advance only for the demo case and the case at the head of the queue. For other cases, the AI runs when the user opens the case and requests it.
- `replay_outcome` replays simulated evidence for the demo. The result is labelled as simulated, the recovered amount is 0 and no lessons are created.

## Change history

- 22 Dec 2026: rewritten to reflect the current code, with two background tasks added.
