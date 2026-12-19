# H4B S1 Round 2 Case — Topic 2: AI Merchant Revenue Assurance Agent
Source: `H4B S1_Round 2_Topic 2_Case.pdf` (condensed; PDF prevails).

## A. Case

### 1. Context
VN retailers/household businesses collect via cash, cards, QR, e-wallets, websites, COD, marketplaces; each has own fees, deductions, settlement schedule, report. Merchants can lose money unnoticed: short payout, fee above contract, refund never synchronised, COD remittance unpaid by carrier, cash drawer ≠ till. Harmless differences: money still within settlement window, book entry not yet posted. Banks value merchants with clean, verified revenue (acquiring, cash management, financing), but helping them reconcile is manual and slow.

### 2. Challenge
How might we use AI to help VN merchants know what they should have received, find and explain revenue leakage across channels, and act on it responsibly, while creating sustainable value for both merchants and their bank?

Solution should help answer:
- How much should the merchant receive per order, and when?
- Which orders have a difference: delay, loss, excess or bookkeeping issue?
- What caused it, who should fix it, how much is at stake?
- What should be done, by whom, with what evidence and approval; where is no action needed?
- Which collection channels serve the merchant best?

Not a full accounting/payment platform. Build a focused, practical solution for a merchant's revenue assurance journey that shows how it could support a bank's merchant services.

### 3. Target users
- Merchant owners: see earned vs received, what needs action.
- Merchant accountants: reconcile channels, correct books, prepare claims.
- Household business owners: simple, trustworthy checks without accounting staff.
- Bank merchant-services staff/RMs: understand collection issues, recommend services.
- Providers/platforms/carriers: receive precise, evidenced claims (recipients, not users).

May focus on one segment, channel family or difference type; justify in BRD.

### 4. Dataset
Synthetic: 40 merchants (16 household, 24 companies), 2,400 orders placed 1 Sep – 2 Dec 2026. Exceptions deliberately more frequent than real life.

| Data | Contents |
|---|---|
| Merchants and orders | Merchant profiles, sales orders, order lines |
| Payments and refunds | Payment attempts/captures by method and provider; refunds |
| COD waybills | Carrier shipments, collections, remittances |
| Settlements | Settlement batches and lines from providers and marketplaces |
| Bank and books | Statement lines; general ledger and receivable sub-ledger |
| Cash and operations | Daily cash-drawer counts; manual review tickets (routine checks, not answers) |
| Reference | Provider contracts with effective dates, SLA policies, chart of accounts, root-cause catalogue |

- Field definitions: `docs/data-dictionary.md`
- Matching conventions: `docs/reconciliation-rules.md`
- Worked examples: `samples/worked_examples.md`
- Practice set: 50 orders with reference contractual net and expected payout date
- VPBank public acceptance products: `docs/vpbank-merchant-services-snapshot.md`

Provider/platform/carrier names are labels on synthetic contracts; fees/terms are not those companies' real pricing, nor VPBank's. Dataset is not evidence of market size or merchant behaviour: research the market yourself. External data/simulated scenarios allowed if source and purpose documented.

### 5. Business rules
**5.1 Contract rules (binding):** terms in `reference/merchant_provider_contracts.csv`, sandbox calendar and Appendix A payout rules define what merchant is entitled to and when. Any different assumption (e.g. real provider fee) must be labelled "market configuration".

**5.2 Own method:** you choose and justify matching approach, tolerances, investigation logic, root-cause reasoning, priorities, remediation, AI approach. No algorithm mandated; `docs/reconciliation-rules.md` is guidance only. Different conclusions acceptable if reasonable, evidence-based, consistent with contract rules and your documented method.

## B. Submission requirements
Every item in Part B is required; missing item loses marks directly.

### 6. MVP
**6.1 Scope:** AI Agent MVP with UI running the whole workflow below end to end. Simple UI fine. Provider/marketplace/carrier/bank integrations may be simulated.

**6.2 Required capabilities:**
- **Analyze:** show key measures per merchant and channel: match rate, deductions and effective fee, settlement speed, unresolved differences, open exposure and ageing. Separate sales from non-sales credits where possible.
- **Forecast:** per order, compute contractual net amount and expected payout date from contract terms and calendar (App. A).
- **Evaluate:** compare expected vs actual across payment, settlement, bank and book records; decide which orders are exceptions; assign root cause from `reference/root_causes.csv` (or map own taxonomy to it); size open exposure with audit trail.
- **Recommend:** per exception: proportionate action, accountable owner, approval path, evidence (claim, refund, book correction or simply waiting); customer-money cases first. Per merchant: channel recommendation (keep, change provider, add or drop channel).

**6.3 VPBank alternative:** if a merchant's channel recommendation names a non-VPBank payment/collection service (or keeps a non-VPBank setup), also show the closest VPBank service from snapshot (MerchantQR, POS and SmartPOS, SoftPOS or EcomPay), how it compares with your top choice, and what would make it the better choice. VPBank fees/settlement times not in package: cite dated source or label as assumption; never reuse sandbox contract fees for VPBank. Not needed for order-level actions (claim, refund). Keep ranking honest: VPBank ranked first needs same evidence as any other.

**6.4 Required user protections:**
- Agent proposes, never executes refunds, chargeback responses, journal entries, write-offs or claims.
- Named human approval for every action; second named approver for any action above VND 1,000,000 or any change to books (sandbox control).
- Audit trail linking each finding and action to source records and approvers.
- Point in flow where merchant consent is recorded before verified revenue is used for financing or any other purpose.
- Buyer personal data masked in prompts, logs and video; one merchant's data never shown to another.

### 7. Demonstration situations
Show all four in video and in README Testing section.

| Situation | Order | Merchant | What to show |
|---|---|---|---|
| Money at risk | ORD-00047 | MCH-018 | COD order. Follow carrier remittance, decide whether money overdue, size it, propose who should act. |
| Customer money | ORD-00373 | MCH-011 | Check captures and refunds. Decide whether merchant holds money belonging to customer and what should happen, with approval. |
| No loss, no chase | ORD-02186 | MCH-018 | Order placed close to cut-off. Show whether loss or expected delay, and what merchant should (not) do. |
| Team-selected | your choice | any | Shows your segment or differentiator, e.g. conflicting identifiers, household business, book-vs-payout difference. |

Also show merchant view + channel recommendation for MCH-018 and MCH-011, with VPBank alternative where 6.3 applies. For each situation connect problem → records used → method → finding → proposed action. Not expected to match a predetermined answer.

### 8. Deliverables

| # | Deliverable | Required content |
|---|---|---|
| 1 | Project Overview (.pptx, ≤10 slides) | Problem, solution, workflow, system architecture, business value, financial metrics (8.2) |
| 2 | BRD (.docx) | Contents in 8.1 |
| 3 | Business Flow Diagram | As-Is and To-Be, showing where AI acts and where humans approve |
| 4 | Use Cases & User Stories | Key interactions with acceptance criteria, incl. ≥1 "no action, wait" case. May sit inside BRD. |
| 5 | Wireframe / UI Mockup | Key screens of working journey |
| 6 | Sequence Diagram | Interactions among user, application, AI, rules, data, mocked systems. May sit in slides. |
| 7 | API Specification | Interfaces used in MVP: inputs, outputs, errors. One page acceptable. |
| 8 | Prompt Engineering Document | Model and parameters, system prompt, examples, guardrails, edge cases. Must match code; checked against agent at Hackathon. |
| 9 | Source code (GitHub) | Runnable MVP, with commit hash of submission |
| 10 | README (in GitHub) | Setup/run steps, assumptions, limitations, Testing section: four situations (records, finding, why right), two merchant views, edge cases |
| 11 | Video Demo (3–5 min) | Real product running from submitted commit (state hash), covering four situations |

**8.1 BRD contents:**
- Market context, target segment, problem statement
- Stakeholders and user needs
- As-Is and To-Be process
- Business requirements and priority
- Business rules and parameters: tolerances, thresholds, priorities, each with value and rationale/source
- MVP scope, exclusions, assumptions, risks
- Success metrics and expected benefits

**8.2 Financial metrics (Project Overview):** business case on 1–2 slides: CapEx, OpEx, expected benefits (e.g. reconciliation hours saved, recovered revenue, additional deposits/service income), ROI with low/base/high scenarios. Use App. B defaults unless citing dated source.

### 9. Submission
- Deadline: **23:59, 23 December 2026**. Submit every item via official submission form.
- No live demo in Round 2. Judges assess video, repo, slides, documents. Organizers do not deploy or run your product.
- Top 4 (two per topic) advance to Hackathon: demo live and extend same codebase.
- Binding sources, in order: published clarifications log > this case > data package. Ask in official Q&A channel (answers published to all). If unclear, state a consistent assumption and raise it there.

## C. Assessment criteria

**Business Analysis — 30%**
- Credible, dated market research kept apart from dataset observations and assumptions
- Clear segment and channel focus
- Requirements traced from problems to what MVP implements
- Justified rules, tolerances, method

**Solution Design Quality — 25%**
- Creativity, relevance, feasibility
- Good UX and system design
- Meaningful AI: value beyond data retrieval, static reports or rephrasing a mismatch report; reliable, transparent outputs; handles wrong or harmful ones
- Responsible operation: customer money first, approvals built in, data protected

**MVP / Feature Quality — 25%**
- Full workflow running on every order and on the four situations
- VPBank alternative where required
- Correct contract arithmetic and payout dates under App. A
- Sound findings and root causes
- Consistency with own method; handling of edge and no-action cases, shown in video, code, README

**Technical Documentation & Presentation — 20%**
- Clear, consistent, complete documents
- Reproducible setup with clear instructions
- Convincing demo and business case (8.2)

Technical complexity, model size, number of agents do not by themselves earn marks.
**Materially reduce marks:** executing money movements or book changes without approval; presenting money in transit as loss; leaking data between merchants.
**No credit:** rules keyed to description wording, identifiers or row order instead of reconciliation evidence.

## Appendix A. Binding payout rules
- **Reference cut-off:** 2 Dec 2026 23:59:59 Vietnam time. Business days: Mon–Fri except 2 Sep 2026 (sandbox calendar).
- Terms in `merchant_provider_contracts.csv` apply by effective date.
- **Seller basis** (`seller_basis_vnd`) = list price (`gmv_vnd`) − merchant discount (`discount_merchant_vnd`).
- **Contractual net** = seller basis + platform subsidy + customer shipping − processing fee − commission − payout deduction − merchant shipping.
- **Processing fee** = `percent_bps` and `payment_fee_bps` (marketplaces) of amount customer paid, plus `fixed_fee_vnd`. Commission and payout deductions (`withholding_bps`) apply to seller basis. Fees rounded to nearest VND. `withholding_bps` = 150 for household sellers on marketplaces is sandbox contract term, not statutory tax rate.
- **Card rail:** where provider has domestic and international rail, use the rail whose fee equals a fee actually charged (payout line or payment record); otherwise domestic.
- **Expected payout date:** start from transaction time; if at/after contract `cutoff_hour`, or not a business day, move to next business day; then add `sla_business_days` business days. **COD:** start from order time, 7-business-day SLA. No date when no successful capture or carrier-confirmed COD collection.
- **Overdue** when cut-off date is later than expected payout date + 1 business day grace.
- COD claims pursue net after carrier fee.
- Root-cause codes: `reference/root_causes.csv`.

## Appendix B. Financial-model parameters
Illustrative; feed only Project Overview business case. Use unless citing dated source; list any changed value + source in BRD parameters section.

| Parameter | Default |
|---|---|
| Horizon | 3 years after go-live |
| Discount rate | 12%/year |
| Productive hours per FTE | 1,760/year |
| Adoption (share of target base) | Y1 20%, Y2 50%, Y3 80% |
| Reconciliation time today | ~6 h per merchant per week |

## Appendix C. As-Is merchant journey (reference)
Starting point only, not required design: check against own research, draw own As-Is/To-Be. MVP mainly covers stages 3–7 (Analyze, Forecast, Evaluate, Recommend); 1–2 provide data; 8 may be in roadmap.

| Stage | Merchant does | Difficulties |
|---|---|---|
| 1. Sell and collect | Records orders in POS, sales software (e.g. KiotViet, Sapo) or marketplace. Money lands in bank accounts, wallets, platform balances, carriers' COD balances. | Each channel has own records, order reference, payout schedule. Bank sees money, not order detail. |
| 2. Daily close | Cashier counts cash; owner checks bank notifications. | Only cash and instant transfers checkable same day. |
| 3. Reconcile | Accountant matches orders, payouts, bank statement in Excel, weekly/monthly. | Lump-sum payouts without order detail; references differ between systems; fee terms change over time. |
| 4. Detect differences | Sales vs money-received gaps spotted at daily close or reconciliation. | Found late, if at all. Money in transit confused with money lost. |
| 5. Find cause | Calls/messages bank, payment provider, platform or carrier. | Slow, manual, depends on who remembers what. |
| 6. Remediate | E-mails, tickets, Zalo groups; claims, refunds, invoice corrections. | Unclear who should act; evidence gathered by hand per claim. |
| 7. Track and close | Follows up open claims/cases. | Issues dropped or closed before money recovered. |
| 8. Report and tax | Declares revenue for tax. | Books not matching money → wrong revenue and VAT figures. |

### Banking practice notes
- Value the bank measures, e.g. shorter handling time per request, higher CASA balances, lower merchant churn, lower cost to serve.
- Order data comes from partnerships with sales-software vendors (KiotViet, Sapo), marketplace APIs or merchant file uploads; each route needs data-sharing agreement and merchant consent.
- Cash differences usually from cashier's float and late deposits. Banks monitor large or unusually split cash deposits for AML. Leaving cash out of MVP acceptable if you say why.
- Virtual accounts or dynamic VietQR per order auto-reconcile on arrival: valid process change to propose and service bank can offer.
- Cards: bank is acquirer, handles disputes itself. E-wallets, marketplaces, carriers: bank only helps merchant prepare evidence to claim from third party.
- Chargebacks follow card-scheme rules (Visa, Mastercard, NAPAS): reason codes, response deadlines, required documents. Missed deadline = merchant loses money, so agent should track it.
- Marketplaces: main risks are fees/deductions changing with platform policy, returns, unpaid COD. Small sellers rarely have separate platform contract, so state which terms you check against.
- Know each intermediary's settlement cycle and its responsibility when paying late.
- Carriers are not licensed payment intermediaries; COD money protected only by contract. Higher counterparty risk, so overdue COD deserves early warning.
- Unrefunded cancellation or duplicate charge is consumer-protection issue, can become complaint to bank. Handle first.
- Owner top-ups and transfers of unclear origin are AML signals for bank. Record and classify, don't just exclude.
- Maker-checker (one prepares, another approves) for large actions or anything changing books, with amount thresholds per approval level. Agent proposes, merchant/accountant approves, bank staff handle bank's part (card disputes), every step logged. Complaints should follow State Bank deadlines for payment-service disputes.
- As acquirer, bank carries merchant fraud and dispute risk. Flag signals such as high refund rate or card payments not matching orders.
- Owners often mix personal and business money in one account. Separating personal transfers from sales, and suggesting separate business account, is useful advice.
- Order data holds buyer names, phones, addresses. Under Personal Data Protection Law, mask/minimise before sending claims to third parties and before passing to an LLM.
- With merchant consent, verified revenue can support cash-flow loans, marketplace payout advances or overdrafts. Roadmap idea, not part of MVP.
