# Finora · Hack4Biz submission package

**Mây Trắng Qua Đồi · Round 2 · Topic 2**
Open the [11-item submission package](index.html) in a browser. If using the ZIP package, extract all files, then open `index.html` in `Supporting files`. No server is needed to read the submission package.

## Files in the ZIP package

The package is `Mây Trắng Qua Đồi_Round 2_Deliverables.zip`. It holds the deliverables in section 6.1 of the Round 2 booklet. Use cases and user stories sit inside the BRD, as the booklet allows. Each name starts with `Mây Trắng Qua Đồi_`.

| No. | Deliverable | File |
|---|---|---|
| 01 | Project Overview | `Project Overview.pptx`, 10 slides. The same deck in Vietnamese: `Project Overview (Vietnamese).pptx`. Calculations: `Financial Model.xlsx` |
| 02 | Business Requirements Document | `BRD.docx` |
| 03 | Business Flow Diagram | `Business Flow.png`, As-Is and To-Be |
| 04 | Use Cases & User Stories | In `BRD.docx`, Chapter 6 and Appendix F.6 |
| 05 | Wireframe / UI Mockup | `UI Mockup.pdf`, screens of the running product |
| 06 | Sequence Diagram | `Sequence Diagram.pdf`, and slide 8 of the Project Overview |
| 07 | API Specification | `API Specification.pdf`, `API Specification.yaml` in OpenAPI 3.1 |
| 08 | Prompt Engineering Document | `Prompt Engineering.pdf` |
| 09 | Source Code & README | `Source Code & README.pdf` with the repository link and the submitted commit. A copy of the code is in `Supporting files/source` |
| 10 | Video Demo | `Video Demo.mp4`, 4 minutes 47 seconds, with English subtitles in `Video Demo.srt` |

## Reading guide by judging criterion

| Criterion | Question | Where to look |
|---|---|---|
| Business analysis · 30% | Who faces the problem, what do they lose, and which rules determine what is right or wrong? | [BRD](finora-brd.docx): read the executive summary and main text first. Refer to Appendices A–F for verification as needed. Chapters 1–3 cover the market, users and processes, Chapters 5–6 requirements and user stories, Chapters 7–9 rules and controls, and Chapter 11 economic benefits. |
| Solution design · 25% | What does AI do, and who is accountable when it gets things wrong? | [Architecture](../finora-system-overview.md), [processes and sequence diagrams](diagrams/index.html), [prompts and controls](prompt-engineering.md). |
| Information security | How is data protected, which standards apply, and what gaps remain? | [Architecture diagram, page 6](../architecture/finora-system-architecture.pdf), [standards mapping](../quality/security.md), BRD sections 9.6 and F.9.6.5. |
| MVP quality · 25% | If payment has not arrived for either order, why does one require a claim while the other requires a wait? | [Testing](../../README.md#testing): four scenarios, two stores and [six real incidents](../../README.md#six-real-incidents-ai-resolves-what-the-rules-must-leave-open) show what AI can do. [Coverage table from 2,400 orders to 40 stores](../quality/case-coverage.md): 2,400/2,400 orders have a conclusion, 550/550 cases have an action and an approval level, and 40/40 stores have a channel recommendation. [Three cases outside the case brief](../examples/showcase/README.md) show that Finora knows when to stop. |
| Documentation and presentation · 20% | Can the results be reproduced, and how are the benefits measured? | Slides in [English](finora-project-overview.pptx) and [Vietnamese](finora-project-overview-vi.pptx), [video](video/finora-demo.mp4), [narration script](video/script.md), [how to run Finora](../../README.md#installation-and-running), [API](api-spec.md), [financial model](financial-model.xlsx). |

## How to interpret the figures

- **Payments are recorded as received only when there is supporting evidence.** Approving a case or receiving a promise of payment from a partner does not reduce the outstanding debt. All handoffs in the MVP are simulated.
- **VPBank’s EcomPay is an option for comparison.** There is no price quote or commitment on when funds will arrive yet, so Finora states only the benchmark to beat. Payments for marketplace orders must be collected through the marketplace.
- **Task time fell by 28.3%** compared with reading the supporting documents unaided and by 14.6% compared with using rule-based wording. AI was faster than the rules in only 2/6 cases. The measurements used a simulated agent on [six cases](../quality/ai-time-study.md), with suggestions already available. Including the wait for the AI response increases total time. This has not been measured with real accountants.
- **The benefits for VPBank are projections.** Three-year NPV is negative VND 1,918.02 million in the low scenario, VND 189.55 million in the base scenario and VND 14,261.16 million in the high scenario. The base scenario relies on 2,500 customers from accounting partners who have not yet signed agreements. The immediate recommendation is therefore an eight-week pilot with 12 SMEs, at a maximum cost of VND 180 million (BRD sections 11.5 to 11.7).
- **55/55 investigation runs were correct, and 11/11 cases yielded the same result across all five runs.** These results were measured using real AI on [six publicly reported incidents reconstructed with simulated data](../../datasets/incident-cases/README.md). The team used this dataset to refine the system, so this was not a blind test and does not measure accuracy on real data. **After the AI was taught, it handled 12/12 orders correctly in all five runs,** as measured across [six stores with their own recording conventions](../../datasets/hard-cases/README.md#can-the-agent-learn), up from 0/12.
- **Security, capacity and deployment locations** are covered in separate documents: [security](../quality/security.md), [order processing capacity](../quality/capacity.md), [CapEx and OpEx for 18 deployment options](../quality/deployment-capex-opex.md), [customer growth plans and ROI](../quality/growth-plans.md), [low-cost and high-performance models](../quality/model-tiers.md).
- **AI results** are in the [evaluation report](evaluation.md), including errors that still occur.
