# Finora | Business Requirements Document (BRD)

The GitHub reading copy of the [official Word BRD](../submission/finora-brd.docx), exported by `scripts/sync_brd.py`. The draw.io sources of the diagrams are in [diagrams](diagrams/).

## DOCUMENT INFORMATION

| Item | Details |
|---|---|
| Document title | Finora – Business Requirements Document |
| Topic | AI Merchant Revenue Assurance. Hack4Biz Season 1, Round 2, Topic 2 |
| Version | 2.6, dated 23 Dec 2026 |
| Status | Round 2 submission |
| Author | Finora team |
| Primary audience | Judging panel, VPBank, development and testing teams |
| Data cut-off date | 2 Dec 2026, 23:59:59, Vietnam time. Currency: VND |
| Related documents | docs/brd/research (Finora-S1.docx research report and source register), ui/README.md (screens M01–M10, screenshots from the MVP), financial-model.xlsx (financial model), evaluation.md (AI evaluation) |

## REVISION HISTORY

| Version | Date | Key changes |
|---|---|---|
| 1.0 | 13 Dec 2026 | First version of the BRD. |
| 1.1 | 20 Dec 2026 | Updated to reflect the scope of the working MVP. |
| 2.0 | 21 Dec 2026 | Official Word version. Added market research, a requirements tree, use cases and tests. |
| 2.1 | 21 Dec 2026 | Reorganised into 11 chapters and 5 appendices. Added use case specifications, business requirements cards, AI governance, a matrix mapping coverage of the case brief requirements and financial calculations. |
| 2.2 | 22 Dec 2026 | Aligned with the current MVP: confirmation of the cause before signing, business owner approval of contract terms, rules-based channel recommendations and automatic rechecking on the scheduled date. Updated diagrams 2, 5, 6, the statuses in section 5.5 and the list of tests. |
| 2.3 | 22 Dec 2026 | Added the growth plan in section F.11.5.3, two banking circulars in section F.9.6.4 and information security controls in section F.9.6.5. Figures for the three scenarios are unchanged. |
| 2.4 | 22 Dec 2026 | Shortened the main text and added an executive summary. Moved the detailed tables and examples unchanged to Appendix F, retaining the original section numbering. Revised traceability, boundary conditions and pilot limitations. Results for the three scenarios are unchanged. |
| 2.5 | 23 Dec 2026 | Re-evaluated the Investigation Agent on six publicly reported incidents reconstructed as simulated cases. Each of the 11 cases requiring AI was run five times. Each possible match is reconciled again before it is proposed. If contract terms are missing, the proposal says that this could not be done. Added a check comparing the invoice print time with the payment receipt time. Added gaps in existing tools and Finora’s distinguishing features in sections 1.5.3 and F.1.5. Financial figures are unchanged. |
| 2.6 | 23 Dec 2026 | Rewrote the executive summary and chapters 1 to 3 for clarity. The channel screen now shows the full match rate and the excluded orders. A case now shows when a payout statement contradicts another source. Added the order of precedence for primary codes to F.7.7. Financial figures are unchanged. |

## Executive Summary

Finora helps retailers determine how much they should receive for each order, when payment is due and how to resolve any discrepancies.

**The business problem**

Businesses that sell through online marketplaces and collect cash on delivery (COD) on direct sales often receive a single payment covering multiple orders after partners have deducted various fees. Relying on bank statements alone, accountants find it difficult to determine whether each order has been paid in full and on time.

Without sufficient evidence for reconciliation, accountants may ask a partner to pay an amount that is not yet due, overlook an amount owed to the business or be slow to identify money owed to a customer as a refund.

**Proposed solution**

Finora calculates the expected net amount and payment due date for each order under the contract, then checks these against the relevant supporting documents to identify the cause of any discrepancy and propose a course of action.

Business rules determine amounts, deadlines and approval authority. AI analyses supporting documents, tests hypotheses and explains the basis for each proposal. When evidence is insufficient, the system keeps the case open pending verification.

Each action requires a named approver with sufficient authority. Amounts over VND 1 million or any change to the books require two different approvers. AI does not directly transfer money, make ledger entries or send requests to partners.

**Evaluation results on simulated data**

Of 2,400 orders across 40 entities, 2,314 had sufficient evidence for the net amount and receipt date, 4 required an assumption about the card payment route and 82 still lacked one or both values. The practice dataset matched 50/50 rows under the agreed conventions, with 41 amounts and 42 dates available for comparison. On six publicly reported incidents reconstructed using simulated data, AI was correct in 55/55 runs, returned the same result in all five runs for 11/11 cases and made no incorrect matches. In the four cases with sufficient evidence for a match, the rules left all four open. The team used this dataset to refine the system, so this was not a blind test.

Two examples illustrate how the proposed actions differ.

- ORD-00373: Finora recommends giving priority to submitting a refund of VND 931,000 for approval because the customer was charged twice.

- ORD-02186: Finora recommends checking again on 4 Dec to avoid requesting payment before it is due.

Section 11.2 and F.11.2.3 set out the evaluation method, the results and their limits.

**Business value and feasibility**

For businesses, the expected benefits come from time saved on reconciliation and the ability to resolve discrepancies on the basis of evidence. For VPBank, the expected benefits come from additional deposit balances, payment activity and subscription revenue.

Under the three-year financial model, with a discount rate of 12% per year, the base scenario gives VPBank a net present value (NPV) of VND 189.55 million and a nominal return on investment of 17.14%.

**Table 1.  Three financial scenarios over three years**

| VPBank over three years, VND million except percentages | Low | Base | High |
|---|---|---|---|
| Total costs, including VND 744 million in investment | 2,381.21 | 3,328.95 | 4,982.55 |
| Benefits before costs | 182.78 | 3,899.61 | 23,982.38 |
| Net present value (NPV), discounted at 12% per year | −1,918.02 | 189.55 | 14,261.16 |
| Nominal return on investment (ROI) | −92.32% | 17.14% | 381.33% |

Financial performance depends heavily on the ability to expand the customer base. If VPBank serves only 3,000 businesses from its own customer base, NPV falls to −VND 643.69 million. With all other base assumptions unchanged, the project needs at least 1,932 additional businesses from partners to break even (Appendix E).

**Proposed pilot and conditions for expansion**

The team asks VPBank to approve VND 180 million for an 8-week pilot of Finora with 12 businesses, comprising VND 135 million to build a reusable prototype and VND 45 million to measure its effectiveness. The VND 609 million for further rollout is not part of this approval request.

The pilot aims to establish whether Finora helps businesses reduce reconciliation time by at least 20% compared with their current process while meeting the requirements for quality, safety and ability to pay.

If reconciliation time falls by less than 20%, the team recommends stopping after the pilot at VND 180 million, or VND 345 million if security funding has been released early. Consider expansion only after meeting all the conditions in section 11.7, monitoring a larger group of businesses for at least six months and confirming that NPV remains positive after updating the assumptions with actual results.

## 1. Business Context & Problem Definition

A single transfer may match the total for two different groups of orders. From the bank statement alone, the accountant cannot determine which group the partner has paid for.

Finora focuses on retailers that receive both marketplace payments and COD payments from carriers for direct sales. Accountants at these businesses have to reconcile two different sets of supporting documents and explain the results to the reviewer.

### 1.1. Market Context & Key Drivers

**Table 2.  Three market facts and limits on their use**

| Fact and date | Implications and limitations |
|---|---|
| Of the 80 small and medium-sized enterprises (SMEs) surveyed in 2024, 42% had difficulty reconciling revenue from Shopee or TikTok, 53% lacked accounting documents for transactions on digital platforms and 47% lacked procedures for controlling returns and discounts [[14]](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=30). | The purposive sample covers two sectors, fashion and dietary supplements, in Hà Nội and Ho Chi Minh City. The percentages reflect difficulties within the sample. The survey does not establish the proportion of orders with discrepancies or the amount of money lost. |
| According to YouNet ECI [[13]](https://youneteci.com/vi/bao-cao-toan-canh-tmdt-viet-nam-nua-dau-nam-2026/), gross merchandise value (GMV) across four marketplaces reached an estimated VND 264.8 trillion in the first half of 2026, up 19% on the same period in 2025. | GMV indicates the scale of transactions. To determine the amount actually received, accountants need to check deductions, withdrawals and bank statements. |
| At the end of 2025, VPBank served around 200,000 SME customers [[15]](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/bctc-2025-0605.pdf#page=30). | This provides a basis for estimating how many businesses VPBank can reach. The proportion that meet the conditions in section 1.4.3 needs to be verified. |

Survey [14] was published in the March 2026 issue. Appendix F.1.1 also summarises payment figures [12] and the Sapo survey [9]. These sources do not yet indicate how much businesses are willing to pay for Finora.

### 1.2. Merchant Operating & Payment Landscape

For orders settled by a marketplace, accountants check funds credited to the seller’s wallet separately from funds withdrawn to the bank account [24], [25]. For direct sales where the carrier collects cash on delivery (COD), accountants trace the payment from the waybill through the payout statement and shipping charges to the credit in the destination account [10], [11]. If the marketplace settles a COD order, accountants follow the marketplace process. See the six payment collection methods in F.1.2.

### 1.3. Current Reconciliation Practices

From manual checks and payout statement imports to automated matching, tools already help accountants check waybills [3], bank statements [4] and marketplace fees [24]. When an amount remains unmatched, accountants still have to find supporting documents, assign someone to resolve the issue and check again that the funds have arrived [5]. See F.1.3 for examples and the limitations of each approach.

### 1.4. Market Segmentation & Target Segment

#### 1.4.1. Segmentation Criteria

The team compared segments by how funds reach the business and who is responsible for reconciliation (F.1.4).

#### 1.4.2. Segment Evaluation & Selection

For shops that collect payments directly, a unique payment code may be sufficient. Business owners who handle reconciliation themselves rarely need to hand work off. Marketplace operations teams focus on fees and returns [26], [28]. The team selected businesses where accountants track funds from multiple partners because each mismatch needs someone to investigate it and someone to review the findings [5], [27]. This assessment concerns how well the workflow fits. No figures are available yet to compare losses across the four groups (F.1.4).

#### 1.4.3. Target Segment Profile

Priority goes to retailers that receive both marketplace payments and COD payments directly from carriers for direct sales. They must be able to obtain supporting documents for both payment flows, have an accountant prepare cases and have another person with sufficient authority to review them. Even after configuring their existing software, these businesses still have to verify and hand off cases manually. The business owner has the authority to decide on data connections and payment collection methods.

**VPBank’s existing customers:** The base scenario assumes that 15% of SME customers are retailers. Of these retailers, 20% receive payments through both flows. Of those with both flows, 50% meet the staffing, authority and data requirements. Under these assumptions, around **3,000 businesses** require further screening under section 11.7 (200,000 × 15% × 20% × 50%).

**Businesses referred by partners:** The base scenario assumes that 50 accounting partners each refer 50 new eligible businesses. If there are no duplicate legal entities within or across sources, the number of businesses VPBank can reach increases by 2,500 to **5,500 businesses** (E.1).

During screening, the team matches businesses by legal entity, removes duplicates and counts businesses with both payment flows separately. These estimates do not yet indicate the size of the segment nationwide or how many businesses will use and pay for Finora.

#### 1.4.4. Channel Focus & Rationale

For marketplace orders, survey [14] documented difficulties in reconciling revenue. For direct sales, the carrier may already have deducted shipping charges from the amount paid. According to guidance from [Giao Hàng Tiết Kiệm](https://ghtk.vn/blog/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/), if the seller changes accounts while the carrier is processing a transaction, the funds still go to the old account [10], [11].

The team selected these two payment flows because each requires accountants to reconcile a separate set of supporting documents. No figures are available yet on how often difficulties arise when reconciling COD payments received directly from carriers. The MVP still checks card payments, bank transfers, wallet payments and cash (F.1.4).

### 1.5. Existing Solutions & Market Gaps

#### 1.5.1. Existing Solution Landscape

F.1.5 summarises the team’s comparisons of spreadsheets, sales software, accounting software and bank connectivity services in terms of their ability to identify which orders have been paid for and track outstanding shortfalls.

#### 1.5.2. Solution Comparison

Prioritise reconfiguring existing tools if they can already trace individual amounts. Where rules suffice to match transactions and calculate amounts, retain that approach. Use AI to help find missing supporting documents and counter-evidence only when the benefits can be measured under R12. An authorised person makes the decision.

#### 1.5.3. Unmet Needs & Market Gaps

Existing tools perform well when the order ID and amount are clear. The gap arises when several orders match the same amount. MISA’s documentation leaves users to check unmatched items manually [35]. SePay leaves the code blank when the transfer note does not match the pattern [36]. In the public documentation the team reviewed, it found no product that identifies the evidence needed to distinguish between possible matches or describes requiring AI to solve the original case again before saving an accountant’s lesson.

Finora has chosen to differentiate itself in precisely these two areas. When several possible matches add up to the right amount, Finora does not guess. It displays them side by side and identifies which supporting documents to request and who holds them. Each possible match is only a hypothesis. It must be tested by reconciling the entire shop again using a copy of the ledger. If the books do not close, the hypothesis is rejected. A lesson on matching payments is saved only when AI correctly solves the same case again without seeing the answer. Other explanations are marked as unchecked and need a person to confirm them.

Before piloting Finora, ask accountants to use their existing tools to trace one order in a consolidated COD settlement batch, distinguish between two obligations for the same amount and track the outstanding shortfall after one compensating payment. Record the manual steps required in each situation. Do not infer the features of every service plan from public guidance (F.1.5).

### 1.6. Problem Statement

Sales accountants need to explain and hand off each financial obligation when orders, payment collections, settlement batches, bank statements and ledger entries are recorded at different times. When links are missing, accountants may pursue a claim against the wrong party, miss a response deadline, issue a refund twice or close a case before the funds arrive.

The expected result is a case that can be traced back to its sources. It shows what has been matched, what still lacks evidence, who is handling it and when to check next. The eight specific pain points are listed in section 2.4.

### 1.7. Business Objectives

#### 1.7.1. Merchant Objectives

Merchants need to know how much they should receive and when, protect customers’ money, track each item until it is resolved, reduce reconciliation time and choose profitable channels. Section 11.1 measures accuracy, coverage, safety and handoff quality. Section 11.7 measures time per 100 orders. See F.1.7.

#### 1.7.2. Bank Objectives

VPBank needs to test whether it can retain sales cash flows, recommend suitable services, reduce the need for additional documents for trace requests and earn fees from optional services. Recommend the Investigation plan only when the value of the hours that could be freed up for other work covers the upgrade fee. See F.1.7 and sections 11.4–11.7.

## 2. Stakeholders & User Needs

### 2.1. Stakeholder Identification

Accountants carry out reconciliation. Business owners decide whether to purchase the service and authorise data use. Protecting buyers takes priority. Buyers do not access Finora. The business sends the case to the responsible party: the acquiring bank for card disputes, the carrier for COD and the marketplace for amounts it settles. The team asks VPBank to consider sponsoring the pilot (sections 11.5 and 11.7). The MVP does not yet have a dedicated bank screen.

### 2.2. Stakeholder Roles & Responsibilities

**Table 3.  Roles, timing of involvement and limits of authority**

| Role | When involved | Outcomes and limits of authority | Pain point code |
|---|---|---|---|
| Mai, sales accountant | Daily | Verifies customer payments, prepares drafts and tracks each item until supporting documents are available. Signs only if authorised. | P01–P06, P08 |
| Khoa, general accountant | Handoff and period close | Checks outstanding balances against the general journal and explains the balances. May provide the second signature if authorised and not the first signatory. | P05, P06 |
| Hà, business owner | When approving cases or reviewing payment channels | Reviews amounts, evidence and unresolved questions before signing. Decides which channels to use and authorises each purpose of data use separately. | P01, P07, P08 |
| Channel operations | When supporting documents are needed | Coordinates with cashiers, warehouse staff and customer service. Responds outside Finora to requests with deadlines. Mai records the results in the case. | P02, P03, P05 |

Viewing and signing permissions are granted separately for each business (sections 9.3 and 9.6).

### 2.3. User Personas

The team developed four personas representing the roles involved in reconciliation at a hypothetical retailer of nail care tools in Ho Chi Minh City. The business has a shop, a warehouse and a marketplace storefront. It also sells through its own channel and receives cash on delivery (COD) payments directly from carriers.

In the MVP, three roles use Finora directly: Mai (sales accountant), Khoa (general accountant) and Hà (business owner). Channel operations staff coordinate the collection of supporting documents outside the system and pass the results to Mai to update the case.

The personas are based on business process research and have not yet been validated through interviews with real users. Order W01, exchange note X01 and order W02 are examples developed by the team independently of the organisers’ simulated data [2]. In the test scenarios, the characters’ names represent the roles performing actions on the simulated data.

Appendix F.2.3 describes each persona in detail. F.3.1.2 explains the illustrative scenarios.

### 2.4. User Pain Points (P01–P08)

P01–P06 are business risks compiled from Finora S1. P07 is the team’s hypothesis. P08 stems from the control requirements in the case brief. How often these risks arise has not yet been established.

**Table 4.  Pain points, needs and the business requirements that address them directly**

| Code | Pain point and source | Need and expected outcome | Primary BR |
|---|---|---|---|
| P01 | When a customer is charged twice [[16]](https://vcc.gov.vn/default.aspx?category_id=9343771e-96be-48b5-a35d-b8ea9bc1aa93&do=detail&id=04a6bd22-786c-4d56-983c-923cce86ec7c&page=news), the accountant may delay the refund or issue it twice. | N01. Check each charge against reversals and amounts already refunded to determine how much is still due for refund. Check pending refund instructions to avoid duplicate refunds. | BR-03, BR-06 |
| P02 | When checking only the total, accountants can easily overlook orders that are due for settlement but missing from the payout statement [[3]](https://help.haravan.com/docs/shipping/manage-shipping/doi-soat-van-don-va-thanh-toan-cho-nha-van-chuyen/). | N02. Compile a list of eligible orders independently of the payout statement, then compare the two to identify missing orders and the partner concerned. | BR-02 |
| P03 | Without supporting documents, accountants find it difficult to tell whether fees or penalties are in line with the agreement [[11]](https://ghtk.vn/thanh-toan-va-doi-soat/tai-sao-khach-tra-phi-van-chuyen-ma-trong-bien-ban-chuyen-tien-doanh-nghiep-van-bi-tru-phi-ship/), [[14]](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28). | N03. Recalculate deductions under the applicable terms. Show the formula, contract version and missing supporting documents. | BR-01, BR-05, BR-11 |
| P04 | Accountants find it difficult to identify who holds the funds when a partner transfers them to an old account [[10]](https://ghtk.vn/blog/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/) or includes them in the next settlement period [[17]](https://help.sapo.vn/quy-trinh-doi-soat-sapo-express-1). | N04. Identify who holds the funds, the net amount and the date payment is due to decide whether to submit a trace request or schedule a follow-up check. | BR-01, BR-04 |
| P05 | During handoff, accountants may miss a response deadline [[18]](https://vnpay.vn/chinh-sach/dieu-khoan-dieu-kien-sddv-vnpay-bsddv.html) or close a case as soon as the partner promises to make up the shortfall. | N05. Record the owner, response deadline and next check date. Close each item only when supporting documents confirm the outcome. | BR-03, BR-04, BR-09, BR-10, BR-11 |
| P06 | The funds have arrived but the books still show an amount receivable [[19]](https://help.sapo.vn/xu-ly-tinh-huong-chuyen-cong-no-tren-sapo-accounting). The accountant may claim an amount already received. | N06. Mai verifies the unallocated payment. Khoa checks the discrepancy in the books. Suspend payment reminders while it remains unclear which order the payment relates to. | BR-02, BR-06, BR-11 |
| P07 | Business owners may find it difficult to choose a payment collection channel when each metric is calculated using a different group of orders. | N07. Compare fees, time to receipt and amounts still due across the same group of transactions. View the orders used to calculate each rate. | BR-07 |
| P08 | Approvers may sign without sufficient evidence. Data may be used for the wrong purpose [1, section 6.4]. | N08. Check the evidence, version and signing authority. The business owner grants or withdraws permission to use data separately for each purpose. | BR-05, BR-06, BR-08, BR-11 |

### 2.5. User Needs (N01–N08)

Appendix F.2.5 identifies who has each need and sets out the evaluation criteria. For N05, the person taking over needs to know which items remain open, who is responsible and when action is due. The MVP records key points in the handling of each case. During the pilot, accountants will record active working time and waiting time separately to identify which stage causes delays (R12, section 11.7).

The Sapo survey [[9]](https://www.sapo.vn/blog/buc-tranh-kinh-doanh-2025) documented respondents’ intention to expand their sales channels. To test P07, the team will examine the most recent occasion on which business owners decided to retain or change a payment collection channel and the basis for their decision.

### 2.6. Pain Point–User Need Mapping

Each pain point is linked to a direct need with the same number. For example, VND 120,000 is due on both exchange note X01 and order W02. When there is only one bank credit of VND 120,000 with no clear purpose (P06), Mai leaves it unallocated and suspends payment reminders for both amounts (N06, AC-M3.1). N01 supports checks on charges, reversals and refunds before contacting the customer.

Appendix F.2.6 distinguishes direct needs from supporting needs. Section 5.6 and B.2 list the business requirements each need traces to directly. Appendices B.1–B.5 link each pain point to its source, acceptance criteria and tests.

## 3. Business Process Analysis

This chapter analyses the process for the selected segment: retailers with accountants who track marketplace payments and COD on direct sales.

### 3.1. As-Is Business Process

At the hypothetical retailer in section 2.3, the sales and payment collection process has five stages (F.3.1.1). The first three are order creation, order fulfilment and payment collection. In the fourth stage, the partner settles the orders and transfers the funds. In the final stage, the accountant reconciles the transactions and makes the ledger entries.

**Figure 1 shows the six reconciliation steps.** The cashier records each payment and checks the cash balance or credit advice if the customer pays directly. For payments collected through an intermediary, operations staff check each eligible order against the payout statement, fees and adjustments [[3]](https://help.haravan.com/docs/shipping/manage-shipping/doi-soat-van-don-va-thanh-toan-cho-nha-van-chuyen/).

Mai reconciles the marketplace balance, withdrawal and bank credit. For direct sales where the carrier collects cash on delivery (COD), Mai checks the transfer batch and destination account [[6]](https://ghn.vn/blogs/tien-thu-ho-cod/toi-chua-nhan-duoc-tien-thu-ho-cod-ma-ghn-da-chuyen-khoan). Mai also traces payments back from the bank statement to the orders. Khoa checks the books against supporting documents [[4]](https://helpact.misa.vn/kb/doi_chieu_ngan_hang/) and verifies the balance before closing each item.

**Example.** A customer needs to pay an additional VND 120,000 under exchange note X01 and VND 120,000 for order W02. The bank statement shows only one credit of VND 120,000 with no clear purpose. Mai knows the funds have arrived but cannot yet determine which amount the customer has paid (F.3.1.2).

### 3.2. Process Gaps & Root Cause Analysis

**Table 5.  Bottlenecks, causes and metrics to track**

| Bottleneck | Possible cause | Indicator | Impact to measure |
|---|---|---|---|
| Missed orders | The accountant checks only the total or relies solely on the partner’s payout statement. | Number of eligible orders missed during the first reconciliation. | Amount overdue and number of days overdue. |
| Incorrect amount or payment due date | The accountant uses a fee schedule or settlement timetable that is no longer applicable to the order. | Number of orders for which the amount or payment due date differs from the contract. | Value of verified discrepancies. |
| Misallocated payments | Different sources use different reference codes. Several orders match the same amount. | Number of payments confirmed as misallocated. | Amount requiring adjustment and number of reminders mistakenly sent to customers who have already paid. |
| Missed response deadlines | The response deadline is confused with the payment due date or no one tracks it. | Number of cases past the response deadline. | Number of days customers wait for refunds in overdue cases. |
| Premature case closure | The person handling the case treats a submitted request or a promise to make up the shortfall as resolution. | Number of items closed without sufficient supporting documents to confirm that the action was carried out. | Number of times cases have to be reopened and time spent on rework. |

These are process risks. Actual losses have not been measured. See F.3.2 for the impact and A.4 for the 22 order-level cause codes.

![Figure 1.  Current reconciliation process by role and associated difficulties](diagrams/01-as-is.png)

*Figure 1.  Current reconciliation process by role and associated difficulties*

Branches can run in parallel. Step 4 does not interrupt step 3. Dashed lines indicate verification or rechecking flows. Red circles show the difficulty codes in Table 4. Source: S1, Table 21 and Appendix C of the case brief [1].

### 3.3. To-Be Business Process

Figure 2 shows the seven steps from data cut-off to the choice of collection channel, based on S1, Table 33 and section 6 of the case brief [1]. F.3.3 sets out the conditions for moving to the next step. Chapter 8 covers the exception branch separately.

**Role of AI.** AI helps read files and contracts. Hà approves the terms before they are used. The Investigation Agent presents the evidence, counter-evidence and what is missing. The Recovery Agent proposes a course of action from the permitted list. A second model reviews the draft before signing. If the check cannot be completed, the system blocks the draft and routes it for manual review (section 9.5). Rules calculate amounts and dates, match data, set priorities and recommend channels.

**Human decisions.** The accountant confirms the cause before signing a request for payment or a book correction. Each action requires a named approver. Amounts over VND 1,000,000 or any book correction require two different people. A request for supporting documents involving VND 0 requires one approver. A follow-up check can only be scheduled if the deadline has not passed, the schedule is clear and no other questions remain. Scheduling a check does not send an instruction or require a signature (section 9.3).

### 3.4. As-Is vs. To-Be Comparison

**Table 6.  Key changes from the current process**

| Current process | With Finora | Requirement |
|---|---|---|
| Manual calculations can easily miss orders not on the payout statement | Calculations use the contract in force, with checks in both directions | BR-01, BR-02 |
| Pending amounts are mixed with amounts to claim | Pending amounts are separated out. Customer funds take priority, followed by the risk of missing deadlines | BR-03, BR-04 |
| Queries are handled through messages, making the evidence difficult to recheck | Evidence is linked to its source and the correct version is signed | BR-05, BR-06 |
| Cases can be closed as soon as a request is sent | Balances are reduced only when there is evidence that the action was carried out | BR-11 |
| Channels are compared using different groups of orders | Channels are compared using the same group of transactions, with conditions for switching channels stated | BR-07 |

### 3.5. Proposed User Journey

Mai goes from Tổng quan (Overview) to Hàng đợi (Queue), opens Chi tiết (Details), investigates, submits for approval and follows up after handoff. Khoa checks against the ledger. Hà chooses the channel and grants separate permission for any reuse of revenue data. The business still contacts partners and records entries in the books outside Finora. See F.3.5 and screens M01–M10 in ui/README.md.

![Figure 2.  Finora process from data cut-off to the choice of collection channel](diagrams/02-to-be.png)

*Figure 2.  Finora process from data cut-off to the choice of collection channel*

AI presents hypotheses and supporting evidence. The authorised person makes the decision. The exception branch is shown in more detail in Figure 5, section F.8.1. Source: S1, Table 33 and section 6.4 of the case brief [1].

## 4. MVP Scope, Assumptions & Risks

### 4.1. Solution Overview

Accountants use Không gian kế toán (Accounting Workspace) to identify who still owes money, how much and what additional supporting documents are needed. The business owner reviews the same data to approve requests and choose a collection channel. Rules calculate amounts and dates under the contract. AI tests hypotheses and looks for counter-evidence. Authorised users approve each action and carry it out outside Finora (Chapter 7, sections 8.2 and 9.3).

Details of the scope and how the two roles work together are in F.4.1.

### 4.2. MVP Functional Scope

The MVP processes all orders and assesses channels for each business. The pilot prioritises marketplaces and COD. The competition entry allows both AI agents and the control steps to be tested. The service packages in section 11.3 are proposals for after the MVP. No fees are being charged yet.

**Table 7.  Four MVP steps and verifiable outputs**

| Step | Outputs users can verify | Requirement |
|---|---|---|
| 4.2.1. Analyze | By business, period and channel, open the list of orders that make up each amount received, in transit or overdue, each amount of customer funds and each ledger difference. | BR-02, BR-07 |
| 4.2.2. Forecast | Net amount, payment due date and grace period end date, with the formula, contract and reference point for the calculation. Fields that cannot be determined are left blank with a reason. | BR-01 |
| 4.2.3. Evaluate | Match orders, individual payments, settlements, bank statements and ledger entries in both directions. Separate amounts not yet due and classify causes using 22 codes. AI identifies the evidence and what is missing. | BR-02, BR-04, BR-05 |
| 4.2.4. Recommend | Each finding has a proposed course of action, an owner, a deadline and closure conditions. Each business receives recommendations on which channels to keep, switch, add or drop, with a comparison against the closest VPBank option where applicable. | BR-03, BR-06, BR-07, BR-11 |

### 4.3. Data Scope & Sources

The simulated package [2] contains 2,400 orders from 40 businesses (24 companies and 16 household businesses). The cut-off was 23:59:59 on 2 Dec 2026, Vietnam time. The six source groups are orders and waybills, payments and refunds, contracts and calendars, payout statements and settlement batches, bank and cash records, and accounting ledgers. If accounts, settlement batches or bank statement dates are missing, conclusions are limited to what the evidence covers (F.4.3, Table 82).

### 4.4. Integration Scope

The MVP reads sales, shipping, payment, bank statement and ledger files. Accountants can upload payout statements and contracts. Handoffs to partners use simulated acknowledgements of receipt. The AI service calls a real model using masked data. If an error occurs, processing can continue using rules (F.4.4, Table 83).

### 4.5. Out-of-Scope & Exclusions

Finora tracks cases until it can verify evidence of the outcome, including where only partial compensation has been received. Authorised users transfer funds, issue refunds, submit disputes and correct the books outside the system. The MVP does not yet connect directly to partners or contact them automatically over multiple periods. It does not manage cash safes, handle tax finalisation, extend credit or switch channels automatically (F.4.5, Table 84).

### 4.6. Business Assumptions

Appendix A of the case brief [1] defines business days as Monday to Friday, excluding 2 Sep 2026. If the card routing cannot be determined from the fee actually charged, apply the domestic fee schedule and state the assumption explicitly. Do not use this assumed amount alone as the basis for a fee claim. The simulated fee schedule must be replaced with a confirmed contract before live use.

Businesses participating in the pilot must have a second approver for amounts over VND 1,000,000 or any change to the books. Check data coverage before concluding that funds are missing and remeasure the assumed baseline of 6 hours of reconciliation per business per week (F.4.6, Table 85 and section 11.7).

### 4.7. Constraints & Dependencies

Before live data is used, the business owner confirms the scope and signing authority, the general accountant confirms the accounting treatment, and the contract contact confirms the fee schedule and dispute deadlines. The service owner confirms the conditions for charging fees before commercial launch. Until permission to use the data is confirmed, testing is limited to simulated data. Every action must be traceable to the approver. Each business’s data is isolated, and reuse of revenue data requires separate consent (F.4.7, Table 86).

### 4.8. Risks & Mitigation Strategies

**Table 8.  Risks, warning signs, measures and contacts**

| Risk | Warning signs and measures | Contact |
|---|---|---|
| Missing data | Files do not cover the full period or older accounts are missing. Suspend conclusions about amounts not received and request the missing data. | Mai |
| Contract changes | There are two fee rates or the effective date is unclear. Confirm when the terms take effect, recalculate and seek fresh approval. | Channel operations |
| Slow response | The deadline is approaching or unknown. Refer immediately to the authorised contact. | Operations manager |
| Data exposure or unsupported AI inferences | The scope is incorrect or citations do not exist. Block the output and check the masked logs. | Data lead |
| Premature closure or duplicate posting | Approval has been granted but compensation is not yet visible or the books have not been corrected. Keep the balance outstanding and check new evidence. | Khoa |
| Incorrect channel decision | Quotes are missing, payment methods are mixed or the sample is small. Group transactions separately and state the conditions for keeping the channel. | Hà |

Risks to the value of the investment are covered separately in section 11.5 and section 11.7.

## 5. Business Requirements & Prioritisation

This chapter explains what outcomes businesses need and why certain outcomes take priority. The steps users take to achieve those outcomes are set out in Chapter 6.

### 5.1. Business Requirements Catalogue (BR-01–BR-11)

BR denotes a business requirement. US denotes a user requirement for Mai (M), Khoa (K), Hà (H) or channel operations (V). The last column omits the US- prefix. AC-M7.2 is the second acceptance criterion for US-M7. R denotes rules in Chapters 7–11. T and AI-T denote tests in Appendix C. M01–M10 are screen codes in ui/README.md.

**Table 9.  Eleven business requirements**

| Code | Required outcome | Need | Priority | MVP | US |
|---|---|---|---|---|---|
| BR-01 | Forecast net amounts and dates under the contract | N02–N04 | Must | Yes | M1 |
| BR-02 | Match in both directions and separate unresolved amounts | N01–N04, N06 | Must | Yes | M2, M3 |
| BR-03 | Prioritise customer funds and block duplicate refunds | N01, N05 | Must | Yes | M4, M8 |
| BR-04 | Submit trace requests for overdue COD payments and schedule checks for amounts not yet due | N04, N05 | Must | Yes | M5, M6 |
| BR-05 | Investigate with supporting evidence and counter-evidence | N03–N05, N08 | Must | Yes | M7 |
| BR-06 | Enforce approval authority and control book corrections | N01, N05, N06, N08 | Must | Yes | K1, H2 |
| BR-07 | Measure performance and recommend payment channels | N07 | Must | Yes | H1, H3 |
| BR-08 | Isolate data and check consent | N08 | Must | Yes | H4, H5 |
| BR-09 | Look up verified lessons from past cases | N05 | Should | Yes | K3 |
| BR-10 | Separate active work time from waiting time | N05 | Could | Partial | K4 |
| BR-11 | Track each finding until there is evidence for closure | N03–N06, N08 | Must | Partial | M9, M10, K2, V1 |

“Yes” covers only the main workflow. US-M3 still lacks the action specified in AC-M3.2 (section 5.5). Four card orders use assumed net amounts because the routing is unclear. AI’s ability to identify contradictions independently has not met the target (section 11.2). All 40 businesses have a rules-based channel assessment. Without a VPBank quote, it is not yet possible to conclude that switching channels would be beneficial. See the basis and tests for each card in F.5.1. Safety failures block acceptance of the affected functionality.

### 5.2. Requirement Prioritisation

**5.2.1. Prioritisation criteria.** A requirement is mandatory if its absence could cause customers to lose money, result in an incorrect amount or expose data, if the case brief mandates it, or if a subsequent step depends on its output. For the remaining requirements, the team considers the reduction in workload, the improvement in accuracy and the available manual alternatives.

**5.2.2. MoSCoW classification.** Nine mandatory business requirements (Must) correspond to 18 of the 20 user requirements. Looking up precedents (Should) speeds up processing. Time measurement (Could) can be done manually. Requirements the team will not implement in the MVP (Won’t) are listed in section 4.5.

**5.2.3. Basis for prioritisation.** Requirements at the same priority level are ordered by dependency. The table below sets out the planned conditions for moving to the next phase. Implementation results and outstanding criteria are in section 5.5.

**Table 10.  Four implementation phases and conditions for moving to the next phase**

| Phase | Work required | Conditions for moving to the next phase |
|---|---|---|
| 1 | Isolate data before import, calculate amounts and dates | The scope is correct, and amounts and dates match the practice dataset. |
| 2 | Decide what to do first | Customer funds take priority, no claims are made for amounts not yet due, and processing can continue if AI fails. |
| 3 | Track each finding through to an outcome | Each finding has a course of action, an owner, a deadline and closure conditions. |
| 4 | Measure performance and make channel decisions | Metrics are traceable to orders, and precedents come from verified cases. |

### 5.3. Requirement Tree

Figure 3 in F.5.3 links each role to requirements, rules and acceptance criteria.

### 5.4. Prioritised Business Backlog

See the 20 user requirements by priority, implementation phase and status in F.5.4, Table 91. F.5.2 explains how they are ordered.

### 5.5. MVP Coverage & Implementation Status

Of the 20 user requirements, 17 have a working main flow and related automated tests. Three requirements are only partially implemented. Of the 17, US-M3 has one criterion that the interface does not yet fully meet. Actual users have not yet carried out acceptance testing.

**Table 11.  What the MVP covers and what is missing**

| Code | Implemented | Gaps and current workarounds |
|---|---|---|
| US-M3\* | Keeps an unallocated amount separate when there are two candidate matches. | Users cannot yet confirm a match directly (AC-M3.2). Mai reloads the source with enough data to distinguish between the two orders. |
| US-K2 | Each case handoff includes a recipient, a deadline, notes and a masked export. | The system cannot yet consolidate handoff records or block handoff for an entire period (AC-K2.2). Khoa reviews each open case. |
| US-V1 | Requests for additional evidence specify the supporting documents required, the purpose, the deadline and the approver. | Operations responds outside the system. Mai enters the outcome. |
| US-K4 | Records when a case is opened, submitted, returned and closed. | During the pilot, measure active processing time in minutes manually and record reasons for returns. |

See F.5.5 for details and B.5 for related test evidence.

### 5.6. Business Requirements Traceability

Table 12 shows the direct link from each problem to the user requirements. B.2 also lists supporting business requirements. For example, the list of eligible orders (N02) supports both forecasting (BR-01) and two-way matching (BR-02).

**Table 12.  From problems to business requirements and User Stories**

| Problem | Need | Business requirement | User Story |
|---|---|---|---|
| P01. Customers overcharged, refunds delayed | N01 | BR-03, BR-06 | US-M4, US-M8, US-H2 |
| P02. Orders missing from payout statements | N02 | BR-02 | US-M2 |
| P03. Unclear basis for fees and penalties | N03 | BR-01, BR-05, BR-11 | US-M1, US-M7, US-M9, US-V1 |
| P04. Unclear who holds the funds | N04 | BR-01, BR-04 | US-M1, US-M5, US-M6 |
| P05. Late responses, premature closure | N05 | BR-03, BR-04, BR-09, BR-10, BR-11 | US-M4, US-M6, US-M9, US-M10, US-K2, US-K3, US-K4, US-V1 |
| P06. Funds do not match the books | N06 | BR-02, BR-06, BR-11 | US-M3, US-K1, US-K2 |
| P07. Unclear which channels are worth keeping | N07 | BR-07 | US-H1, US-H3 |
| P08. Signing without sufficient evidence, misuse of data | N08 | BR-05, BR-06, BR-08, BR-11 | US-M7, US-M9, US-H2, US-H4, US-H5 |

Every problem has a requirement that addresses it. Every User Story traces back to a problem. What sets Finora apart is reflected in US-M3 (P06, BR-02), US-M7 (P08, BR-05) and US-K3 (P05, BR-09): when several orders match, Finora leaves the match open and identifies the evidence needed to distinguish between them. When an accountant provides an explanation, Finora saves the lesson only if the Agent correctly solves the same case again (AC-M3.1, AC-M7.1, AC-K3.3 and AC-K3.4, AI-T18 and AI-T19). The full matrix covering criteria, tests and test evidence is in Appendix B.

For example, when it is unclear who holds the funds (P04), Mai needs to know the net amount and the next review date (N04). BR-04 requires amounts not yet due to be kept separate from those requiring a trace request. For ORD-02186, US-M6 applies R03 and R07. At the cut-off date, the overdue amount is VND 0. The next review is scheduled for 4 Dec 2026. No request has been drawn up yet. See AC-M6.1–M6.2, tests T02 and T15, and the related evidence in B.5.

<a id="use-cases"></a>

## 6. Use Cases, User Stories & Acceptance Criteria

This chapter specifies how users interact with the solution. Business outcomes and priorities are in Chapter 5.

### 6.1. Actors & System Boundary

Mai prepares cases, Khoa checks them independently, and Hà approves them within her authority and decides how data is used. Channel operations responds outside Finora. Mai enters the responses. Marketplaces, carriers, payment gateways and banks do not interact directly with the MVP. AI assists with investigations. Authorised personnel submit disputes, transfer funds and make entries in the books outside Finora.

### 6.2. Use Case Diagram

See Figure 4 in F.6.2 and the role assignment table in F.6.1. After assessing a finding, the accountant handles each obligation in UC04. The accountant proceeds to approval, requests evidence or looks up precedents only when the conditions are met. UC11 performs a check before every data retrieval.

### 6.3. Use Case Specifications

Users log in and select the business and cut-off date in accordance with R01. The last column gives the user requirement ID. M4 stands for US-M4. Look up the conditions, steps and exceptions for each use case by UC code in F.6.3.

**Table 13.  Eleven use cases**

| Code | Actor | Decision or outcome | Requirement |
|---|---|---|---|
| UC01 | Mai | Match in both directions. Record the net amount and the date payment is due, or the reason for leaving a field blank. | M1–M3 |
| UC02 | Mai | Prioritise customer funds, then the risk of missing a response deadline. Separate out amounts that can wait. | M4 |
| UC03 | Mai, AI | Present hypotheses, sources and counter-evidence. If the AI fails, Mai checks manually. | M7 |
| UC04 | Mai, Khoa | Confirm, correct or reject the result. Choose one course of action for each obligation. | M5, M6, M8, M9, K1 |
| UC05 | Mai, Khoa, Hà | Sign the correct version under R08. Perform the simulated handoff once, without confirming that payment has been made. | H2 |
| UC06 | Mai, Khoa | Track the outstanding amount, the person responsible and the review date. Close only when there is sufficient evidence. | M10, K2, K4 |
| UC07 | Operations, Mai | After one signature on a VND 0 request, Operations obtains external evidence and Mai enters the result. | V1 |
| UC08 | Hà | View each order behind the metric, the VPBank option and the conditions for switching channels. | H1, H3 |
| UC09 | Hà | Grant or withdraw permission for each purpose. Check the version before use. | H4 |
| UC10 | Khoa | Look up verified cases from the same business within the past 30 days. Each new case requires its own evidence. | K3 |
| UC11 | System | Check scope, mask buyer data and keep logs. Deny access if permissions are incorrect. | H5 |

### 6.4. Sales Accountant User Stories

Each user story states the role, the task and the purpose. In the acceptance criteria (AC), Given sets out the context, When describes the action and Then states the result to check. Each Examples row is a separate scenario. Figures come from the simulation package [2] unless otherwise noted.

From a report, users can open the original supporting documents and return to the same filter settings. When signing, they must see the basis for the decision, the risks and any unresolved points. Rejection requires a reason. Receipts and version history allow users to trace the handoff and the figures as at the cut-off date. See F.6.4 for the remaining cards and 5.5 for implementation status. AC-M3.2 still requires the updated source to be reloaded. Users cannot yet confirm a match directly on screen.

US-M1  **As a** sales accountant (Mai), **I want** to see the net amount and payment due date for each order, together with the formula and contract version used, **so that** I know when to request further evidence and submit a claim only for the outstanding amount once the grace period has expired and there is sufficient evidence.

US-M2  **As a** sales accountant (Mai), **I want** to match orders to bank statements and bank statements back to orders, **so that** I can identify underpaid orders even when the settlement batch total matches.

US-M3  **As a** sales accountant (Mai), **I want** to see which orders could match a bank credit and keep the credit unallocated when there is insufficient evidence, **so that** I do not allocate it incorrectly or send reminders to customers who have already paid.

US-M4  **As a** sales accountant (Mai), **I want** to open a list sorted first by customer funds, then by response deadline and only then by value, **so that** I deal first with cases that could cause customers a loss or result in the loss of the right to dispute a payment.

US-M5  **As a** sales accountant (Mai), **I want** to prepare a trace request for the correct carrier, using the net amount after fees and attaching the evidence collected, **so that** the carrier can act immediately and I do not claim the wrong amount.

<a id="us-m6"></a>

#### US-M6. Schedule a review before the deadline (No Action, Wait)

**Problem.** P04, P05. Premature trace requests for amounts not yet overdue waste time for both parties. Amounts left pending without a review date are forgotten.

**Priority.** Must · BR-04 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to see clearly which amounts can simply wait and when to check them again, **so that** I do not send unnecessary requests or forget about an amount when it falls due.

**Business process.** Clear schedule, payment not yet due or still within the grace period, no other concerns → wait as scheduled → load new source data, and the system automatically checks again on the scheduled date. This is the “No action, wait” case.

**Business rules.** R03 determines when the grace period expires and schedules a review for the next calendar day. R07 allows waiting only when the schedule is clear and there are no other concerns. No proposal is raised and no signature is required.

**AC-M6.1 · Within the grace period**

```gherkin
Given GHTK has collected VND 134,000, the net amount is VND 120,990 and the grace period expires on 3 Dec 2026
And the cut-off date is 2 Dec 2026 and there are no other concerns
When Mai opens the case
Then the overdue amount is VND 0 and the review date is 4 Dec 2026
And there are no buttons to submit for approval, claim payment or issue a refund
```

**AC-M6.2 · On the review date**

```gherkin
Given ORD-02186 has reached its review date of 4 Dec 2026 and <tình trạng>
When the system checks the case again
Then the case moves to <bước tiếp> (next step)
Examples (status · next step):
VND 120,990 received, accounts receivable and general journal match · close
VND 120,990 received, books still show a mismatch · leave open and handle under US-K1
bank statement does not yet cover 4 Dec · request additional source data
source data complete, no bank credit yet · VND 120,990 overdue, assign to Mai
```

**Verification.** Case C. ORD-02186, PAY-002183, SHP-000136, CTR-0210. Tests T02, T15. Screen M08.

US-M7  **As a** sales accountant (Mai), **I want** to receive hypotheses about the cause, together with sources, counter-evidence and a list of missing supporting documents, **so that** I know why there is a difference and what else to ask before deciding.

<a id="us-m8"></a>

#### US-M8. Protect customer funds

**Problem.** P01. Customers charged twice have to wait or receive two refunds because an earlier refund instruction is still being processed.

**Priority.** Must · BR-03 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to know exactly how much the customer is still owed as a refund for each charge, **so that** I submit a refund request exactly once, for the exact amount the customer paid.

**Business process.** Separate individual charges → exclude replays → deduct completed refunds → block submission while a refund instruction is pending → submit a refund request based on the amount the customer paid.

**Business rules.** R05 calculates the remaining refundable amount for each charge, deducting completed refunds but not payment gateway fees. R08 blocks duplicate proposals and requires two people for book corrections or amounts over VND 1,000,000.

**AC-M8.1 · Charged twice**

```gherkin
Given the full amount of VND 931,000 for ORD-00373 was charged twice, under PAY-000368 and PAY-000369
And there has been no reversal or refund
When Mai opens the case
Then the outstanding refund to the customer is VND 931,000, shown separately from the net excess received of VND 922,807
And the case is classified under customer funds
```

**AC-M8.2 · Refund pending**

```gherkin
Given the customer was overcharged VND 931,000 for ORD-00373 under PAY-000369
And a refund instruction for VND 400,000 for PAY-000369 is pending
When Mai attempts to create a new refund request
Then the system blocks the new request and shows that the customer is still owed VND 931,000
And schedules a check for the next business day
```

**AC-M8.3 · Partial refund**

```gherkin
Given the customer was overcharged VND 931,000 for ORD-00373 under PAY-000369
And the refund instruction for VND 400,000 for PAY-000369 has been completed
When the system recalculates the amount
Then the customer is still owed a refund of VND 531,000
```

**Verification.** Case B. ORD-00373, PAY-000368, PAY-000369, STL-00203, BNK-000512. Tests T06, T07, AI-T10. Screens M03, M05, M06.

US-M9  **As a** sales accountant (Mai), **I want** to confirm, correct or reject the investigation results and then choose a course of action with an assigned person, a deadline and closure conditions, **so that** each finding leads to a specific task rather than just an explanation.

US-M10  **As a** sales accountant (Mai), **I want** to record the partner’s response and see what remains open, who is responsible and when the next check is due, **so that** I can follow up until the money arrives or there is a clear reason to close the case.

US-M10 already has a main workflow. Mai contacts the partner herself and records the response. See section 8.8.

### 6.5. General Accountant User Stories

See the cards and criteria in F.6.5. The MVP supports individual case handoffs. Blocking handoff for an entire period and automatically measuring task times are still planned.

US-K1  **As a** general accountant (Khoa), **I want** a separate view of cases where the payment is correct but the books are still wrong, together with the journal entries to review, **so that** I can correct the right entries and no one pursues payment again.

US-K2  **As a** general accountant (Khoa), **I want** to receive a list of open items with amounts, reasons, people responsible, deadlines and supporting documents, **so that** I can explain balances carried forward without having to ask Mai again.

US-K3  **As a** general accountant (Khoa), **I want** to see similar verified cases from the same business, **so that** I can spot recurring errors early without misapplying previous conclusions.

US-K4  **As a** general accountant (Khoa), **I want** to see processing times and the reasons cases were returned, **so that** I know which steps need improvement.

### 6.6. Business Owner User Stories

See the cards and criteria in F.6.6. Book corrections or actions with a total value exceeding VND 1,000,000 require signatures from two different people, with the accountant signing first. If the basis changes, approval is required again.

US-H1  **As a** business owner (Hà), **I want** to see the rates of payment in full and on time, fees and open items by channel, and to open the underlying order lists, **so that** I can trust the figures before making a decision.

US-H2  **As a** business owner (Hà), **I want** to see the action, amount, supporting evidence, unresolved questions and previous signatory on one screen, **so that** I can sign in a few minutes and take responsibility for exactly what I reviewed.

US-H3  **As a** business owner (Hà), **I want** a recommendation to keep, switch, add or drop each channel, with a comparison against the closest VPBank alternative, **so that** I can switch when it benefits me and know which quotes are still missing.

US-H4  **As a** business owner (Hà), **I want** to grant consent separately for each purpose, preview the data fields and withdraw consent at any time, **so that** data is used only for purposes I have agreed to.

US-H5  **As a** business owner (Hà), **I want** each person to see only data from the business assigned to them and buyer data to be masked at all times, **so that** I can delegate reconciliation with confidence.

### 6.7. Channel Operations User Stories

See the cards and criteria in F.6.7. Channel operations staff receive and respond to requests outside Finora. Mai enters the responses and supporting documents.

US-V1  **As a** channel operations staff member, **I want** to receive requests specifying which supporting documents are needed, what they must prove and when they are due, **so that** I can obtain the right documents the first time and meet the partner’s deadline.

## 7. Business Rules & Parameters

This chapter defines the rules for calculating amounts and dates and for matching (R01–R06). The rules for prioritisation, approval and data (R07–R09) are in Chapter 9. The rules for metrics and channels (R10–R11) are in Chapter 10. R12 is in Chapter 11 and R13 is in Chapter 8. The quick reference list is in Appendix A.

### 7.1. Business Rule Framework

Where sources differ, published official clarifications take precedence, followed by the case brief [1], the data package [2] and finally the team’s assumptions. Each result must be traceable to the supporting documents, contract version and time of calculation. If evidence is missing, record the reason and leave unknown values blank (F.7.1).

### 7.2. Data Scope & Cut-off Rules (R01)

The cut-off is 23:59:59 on 2 Dec 2026, Vietnam time. Use the bank posting date and exclude evidence dated after the cut-off from conclusions drawn as at that time. Funds credited to a wallet do not prove receipt in the bank account. There must be a bank credit or an offset against the correct obligation. If a bank statement is missing, request it (F.7.2).

### 7.3. Contractual Net Calculation (R02)

**Sales base** = list price − retailer discount. **Amount payable by the customer** = sales base − platform discount + shipping charge payable by the customer.

**Contractual net amount** = sales base + marketplace subsidy + shipping charge paid by the customer − processing fee − commission − settlement deductions − shipping charge borne by the retailer.

Select the correct retailer, provider, payment method and effective period, including both boundary dates. For card payments, check the transaction and settlement fees to identify the payment route. If the fees for only one route match the supporting documents, use that route. Otherwise, use the domestic fee schedule as set out in Appendix A of the case brief, state the assumption explicitly and do not yet claim the fees. This is the approach the team chose when two sources indicate different routes.

Calculate the processing fee and marketplace payment fee on the amount actually collected. Add the fixed fee per transaction specified in the contract. Calculate commission and deductions on the sales base. The deduction of 150 basis points (1.5%) for household businesses selling on marketplaces is a simulated contract term. Even if payment is collected multiple times, count the value of the goods only once.

Round each fee separately to the nearest dong, rounding half a dong up. As the data is already in whole dong, the tolerance is VND 0. A difference of VND 1 requires investigation but is not sufficient grounds for a claim. For example, the net amount for ORD-00047 is 436,000 − 6,540 − 11,000 = **VND 418,460**. See F.7.3 and A.3.

### 7.4. Expected Payout & Settlement Rules (R03)

Set the official payout schedule only once payment has been collected successfully or the carrier has confirmed COD collection. Use the completion time. Use the initiation time only if the completion time is missing. For COD, use the time the order was placed. If the date is a non-business day or the time is at or after the cut-off time, move the date forward once to the next business day. Add the number of business days specified in the contract. For COD, add 7 business days. The simulated calendar counts Monday to Friday, excluding 2 Sep 2026. A payment is overdue only if the cut-off date is **after** the expected receipt date plus one business day. Check again on the next calendar day (F.7.4).

**Table 14.  Two examples of COD date calculations**

| COD order | Adjusted start date | Expected receipt date / end of grace period | Decision on 2 Dec |
|---|---|---|---|
| ORD-00047 | 2 Sep, public holiday → 3 Sep | 14 Sep / 15 Sep | Overdue, submit a trace request for approval. |
| ORD-02186 | 21 Nov, Saturday → 23 Nov | 2 Dec / 3 Dec | Due today, wait and check again on 4 Dec. |

### 7.5. Matching & Reconciliation Rules (R04)

**Match in both directions within the same business.** Start with the order ID and check the payment gateway reference. Give the gateway reference priority only if it is unique and matches the channel. Use the provider and transaction ID to find the settlement line, the batch ID to check the total, and the bank reference and account to confirm receipt of funds. Work backwards from the bank statement to find unallocated receipts. Also check the full list of eligible orders against the payout statement to identify omitted orders.

**Unconfirmed and unsettled direct bank transfers.** Consider only bank credits for the exact amount from the initiation date D through D+5 calendar days, inclusive. This window allows for weekends and late posting. Match only if each side has exactly one eligible candidate. If several obligations have the same amount, leave the credit unallocated and request evidence of the purpose of the transfer. This search window does not extend the payment deadline. During the pilot, check against verified pairs to count valid transactions missed after D+5 and cases where widening the search window introduces multiple candidates for the same amount.

**Allocate only once.** Two orders are due to receive VND 200,000 and VND 300,000 but receive VND 180,000 and VND 320,000 respectively. Although the batch total matches, one order still has a shortfall and the other a surplus, each of VND 20,000. Keep adjustments at settlement period level if the order is unclear. Count records with the same ID and content only once. If the ID is the same but the content differs, retain both records for verification (F.7.5).

### 7.6. Open Balance & Exposure Calculation (R05)

**Table 15.  How to calculate the four monetary amounts**

| Amount | Calculation and stopping conditions |
|---|---|
| Refund still owed to the customer | The excess amount collected on each transaction less completed refunds for that same transaction. Do not deduct gateway fees. Block new refunds if a refund instruction is pending or the evidence conflicts. |
| Open net difference | The adjusted net entitlement less the amount actually received for the same obligation. A positive value indicates a shortfall and a negative value a surplus. Show amounts not yet due separately. If allocation is not possible, record the difference as undetermined. |
| Proposed amount | Refund the full amount still owed to the customer. For COD trace requests, use the remaining net shortfall after fees. For evidence requests, the action amount is VND 0, but still display the amount in question. Do not add the amount owed to the customer to the net surplus from the same collection. |
| Ledger mismatch | A book correction may still be necessary even if payment has been received in full. Reduce the balance only when there is evidence of an offset or a receipt has been allocated exactly once. Reopen the case if a transaction is reversed or new evidence emerges. |

See F.7.6 for allocation across orders, settlement batches and bank statements.

### 7.7. Exception Classification & Root Causes (R06)

Retain all related findings and obligations. Assign the primary order code using a fixed label precedence table (F.7.7). R07 only determines the order in which cases are handled. See A.4 for the 22 codes and F.7.7 for the points of contact. If evidence is insufficient, record “chưa xác minh” (unverified), the person responsible and the review date. Use NONE only when there is sufficient evidence of a match. For IN_TRANSIT, schedule another check.

### 7.8. Evidence Requirements

**Table 16.  Basis for conclusions by indicator**

| Indicator | Evidence and decision |
|---|---|
| The customer reports being charged twice even though the batch matches | First check each charge, reversal and refund. Distinguish a replayed record from two actual transactions. |
| The carrier reports that it has transferred the funds | Check the settlement batch, destination account, date and bank credit. If they conflict, request supporting documents before making a claim. |
| Fees differ or a ledger balance remains despite receipt of payment in full | Check the applicable fee schedule, fee components and accounting treatment. Make a claim against the partner only if an incorrect deduction can be proven. |

A lack of evidence for one amount does not invalidate an independent conclusion about another. Save the results before recalculating (F.7.8).

### 7.9. Business Rule Parameters & Rationale

**Table 17.  Key parameters and reasons for choosing them**

| Rule | Value and rationale |
|---|---|
| R01–R06 | Cut-offs, formulas and schedules follow Appendix A of the case brief [1]. The team chose a tolerance of VND 0 and a search window of D to D+5 as set out in section 7.3 and 7.5. |
| R07, sections 8.8, 9.2 | Issue an alert when at most 2 business days remain to obtain supporting documents and sign. Issue a dispute reminder 5 business days after notification. Check pending refunds on the next business day to prioritise customers’ money. Follow the contractual deadline if earlier. |
| R08 | Each action requires a named approver. Amounts over VND 1 million or book corrections require two people under section 6.4 of the case brief. A VND 0 request for supporting documents still requires a signature at handoff. |
| Section 9.5 | For drafts scoring from 0.35 to below 0.80, pause signing for review. Block drafts scoring 0.80 or above or with no score. These are two trial thresholds to distinguish between requiring a review and rejecting a recommendation. The score is not the probability of error (9.5). |
| R10–R11 | Group open items by age into 0–5, 6–20 and over 20 business days to distinguish periods of roughly one week and one month. Only consider switching channels if the benefit after switching costs is positive. |
| R12, sections 8.9, 11.7 | Test whether time can be reduced by at least 20% and at least 50% of the hours saved can be reused to offset the review workload. A recurrence alert requires two independent cases within 30 calendar days to avoid counting duplicate records. |

See A.2 for boundary values, A.3 for contract schedules and F.7.9 for the review schedule. During the pilot, record incorrect drafts that pass and correct drafts that are blocked separately for each score band. Use the results to review the thresholds, retaining all mandatory controls at all times.

## 8. Exception Investigation & Resolution

### 8.1. Exception Investigation Workflow

The rules calculate the amounts. AI assists with the investigation. Mai reviews the findings and chooses a course of action for each obligation. An authorised person approves the action before handoff. Mai and Khoa follow up until there is enough evidence to close the case. Figure 5 in F.8.1 also shows the paths back to investigation (US-M7, US-M9, US-M10, US-K2 and US-V1).

### 8.2. AI-Assisted Investigation

AI reads only permitted data from the same business, with buyer data masked. AI checks the hypothesis against the amounts, timing and 22 cause codes in A.4, then looks for evidence that could disprove it. The allocation test under R04 only helps check a possible match. No monetary claim is submitted while counter-evidence remains unresolved. If AI fails, Mai checks the supporting documents manually under section 9.5.

### 8.3. Investigation Findings

Each finding records the cause and degree of certainty (verified, suspected, unknown), the amount in question and the amount supported by sufficient evidence for a recommendation, field-level evidence references, counter-evidence, missing information, the party with the obligation and the deadline. Identify any unknowns explicitly (F.8.3).

### 8.4. Finding Review & Decision Rules (R13)

**R13.1.** Mai can confirm, amend or reject the findings. She records her reasons for amending or rejecting them. If she rejects them, the case goes to manual review with the same person responsible and the same deadline. To recalculate the amount, Mai must provide new evidence. A draft can be prepared in advance, but before a monetary request or book correction can be signed and handed off, a named accountant must confirm the cause on the basis of the current evidence. If the evidence changes, the cause must be confirmed again.

**R13.2.** Each obligation has only one course of action at a time, with a person responsible, a next review date and closure conditions. If both a customer refund and a book correction are required, track them separately.

**R13.3.** Confirming a cause as suspected is not enough to make a monetary claim. If evidence is insufficient, counter-evidence remains, the right to claim has expired or the deadline for disputing a penalty or pursuing a dispute is unknown, only request supporting documents for VND 0. Assign a person responsible and a deadline for providing the documents. Schedule a review only if all R07 conditions are met. Neither course of action requires confirmation of the cause. For COD, a trace request may be made under R03 if there is evidence that the carrier collected the money and the grace period has expired without payment (F.8.4).

### 8.5. Resolution & Action Recommendations

**Table 18.  Six courses of action and their conditions**

| Course of action | Conditions and amount | Procedure and example |
|---|---|---|
| Refund the customer first | Calculate each overcharge separately. Deduct completed refunds but not payment gateway fees. Block new requests if a previous instruction is still pending or the evidence conflicts. | ORD-00373 requires a refund of VND 931,000. If VND 400,000 has already been refunded, as in test case AC-M8.3, only VND 531,000 remains. |
| Submit a trace request or dispute | The partner is overdue with payment or has made an incorrect deduction, and the right to dispute remains. | Claim the net shortfall or the exact amount incorrectly deducted. For ORD-00047, submit a trace request to J&T for VND 418,460. |
| Correct the books | The payment is correct but the books are wrong. Specify the field, account and supporting documents. | For ORD-00315, record an additional fee of VND 2,042. Two people must always sign. |
| Request supporting documents | Contract terms, a transaction ID or a time reference are missing. | Mai specifies the documents needed, their purpose, who holds them and the deadline. The request is for VND 0 and requires one approver. |
| Schedule a review | The due date plus grace period has not passed, the schedule is clear and there are no other concerns. | ORD-02186 has VND 120,990 outstanding. Check again on 4 Dec 2026. No request is sent and no signature is required. |
| Close the case | Payments, obligations to the customer and the books all match, and the supporting documents are sufficient. | Mai records the reason for closure. If new evidence contradicts the previous conclusion, reopen only the affected part. |

Do not remind the customer to pay more until the possibility that payment has already been collected has been ruled out. F.8.5 lists all 11 categories of findings, including withheld funds, unallocated bank credits, card disputes and cash discrepancies. Apply the approval authority and signature requirements in section 9.3.

### 8.6. Ownership & Escalation

Mai tracks refunds and trace requests. She checks pending refund instructions on the next business day and escalates them to the signatory if the deadline has passed. If two supporting documents conflict over a bank credit, she refers the matter to Khoa. Khoa is responsible for book corrections and notifies Hà if a second signatory is unavailable. The channel operations team collects supporting documents and notifies Mai if it cannot obtain them. Hà decides whether to accept a loss or switch channels and records the reasons (F.8.6).

### 8.7. Case Lifecycle

Depending on the evidence, a case requires verification, waits for a scheduled review or awaits approval. Once all required signatures are in place, the system performs a single simulated handoff and tracks the outcome. Figure 6 and Table 106 in F.8.7 set out the conditions for each status change.

### 8.8. Follow-up, Closure & Reopening

A receipt confirms only the handoff. If a partner agrees to reimburse VND 100,000 but there is evidence of receipt of only VND 60,000, Mai continues to track the outstanding VND 40,000 against the original deadline. If the partner refuses, the outstanding amount remains open and the cause is investigated and reconfirmed. If there is no response after 5 business days or by the contractual deadline, whichever comes first, the system reminds Mai and identifies whom to escalate the case to. Mai contacts the external party. The 5-day interval is an indicative internal parameter [18].

On the scheduled date, the system checks whether the bank statement covers the period up to that date. If not, it requests additional source data. Once coverage is complete, it repeats the matching process. If a transaction is reversed, a refund instruction fails or an obligation reappears, only the affected part is reopened. The MVP hands off cases individually and does not yet block handoff for an entire period (AC-K2.2). See F.8.8.

### 8.9. Verified Precedents

Within the same business, two distinct cases verified in the 30 calendar days from D−29 to D provide grounds for a repeat-error alert if they share the same partner, cause and resolution step. A named accountant must confirm a lesson before it can be used for subsequent orders. If the accountant rejects it, the lesson used is suspended pending review. Each case still requires its own evidence (F.8.9). On simulated data, after an accountant explained one case, the AI made the correct recommendation for 12/12 orders of the same type and left open 6/6 orders that could easily be mistaken for that type.

### 8.10. End-to-End Worked Example with ORD-00655

The business was due VND 146,100 and received VND 131,100. Line STL-00513-006 records a penalty of VND 15,000. The customer received the order at 10:31, before the scheduled time of 10:51, but it is not yet known when the shop handed it over to the carrier. Mai confirms that the issue is only suspected and submits a request for the contractual terms, handoff time and dispute deadline. One person approves the VND 0 request. This is where the case stands at the cut-off date. F.8.10 outlines three possible courses of action depending on whether the penalty was incorrect, the penalty was correct or the marketplace does not respond. D.7 references the original evidence.

## 9. Business Controls & AI Governance

### 9.1. Exception Prioritisation Rules (R07)

R07 allows a case to wait only if the payment is still within the payment or grace period under R03, has a definite payment date and raises no other concerns. The system records the review date. It does not create a proposal or require a signature. The remaining cases are ranked according to Table 19.

**Table 19.  Queue order after setting aside payments that qualify for waiting**

| Priority | Condition | Work required |
|---|---|---|
| 1 | Customer money, even VND 1 | Check the original charge and refund first. |
| 2 | Marketplace penalties or card disputes with an unknown deadline or a deadline no later than the cut-off date plus two business days | Ask immediately if the deadline is missing. Allow one day to obtain the supporting documents and one day to review and sign. |
| 3 | All other cases | Process by deadline and outstanding amount. |

Within each group, prioritise unknown mandatory deadlines, then earlier deadlines, larger amounts and case IDs, in that order. An earlier contractual deadline always takes precedence. If the deadline has passed, check what rights remain. Block claims against penalties if the deadline is unclear or evidence is missing. See F.9.1.

**Trace request deadlines.** The dispute reminder after 5 business days is part of the internal schedule. If the contract specifies no deadline, the MVP leaves the field blank and the person responsible asks immediately. For payment service disputes, the bank checks [Article 6 of Consolidated Document 75/VBHN-NHNN dated 26 May 2026](https://vanban.chinhphu.vn/?docid=218680&pageid=27160). Card response deadlines follow the card scheme rules. See F.9.6.4.

### 9.2. Customer Money Protection

Check each charge individually and deduct only the amount already refunded against that charge. Do not deduct payment gateway fees (Table 98, US-M8). Block new refund proposals if any instructions are pending or the evidence conflicts. Check pending instructions again on the next business day. Suspend payment reminders until the possibility that the customer has already paid has been ruled out.

### 9.3. Human Approval & Authorisation (R08)

Each action requires a named approver [1]. The business owner or an authorised accountant signs the request. A VND 0 request for evidence requires one signature at handoff. Scheduling a review only creates a calendar entry. Block financial actions if the amount is missing.

**Amounts over VND 1,000,000 or book corrections** require two different people. The MVP assumes each person has one account and prevents the same account from signing twice. Add the absolute values of all components of the same action. Exactly VND 1,000,000 with no book correction requires one person. For ORD-00373, the VND 931,000 refund involves a book correction, so Mai signs first. Khoa or Hà then reviews and signs if authorised to do so.

Before handoff, any change to the evidence, content, recipient or signing authority invalidates existing signatures. Fresh approval is required. The simulated receipt confirms only the handoff. See F.9.3.1–F.9.3.4.

### 9.4. AI Decision Boundaries

Rules determine amounts, dates and how overdue payments are. The AI only reads authorised data, presents hypotheses, counter-evidence and gaps, and drafts proposals. Instructions in supporting documents cannot change permissions. Authorised people make decisions and act outside Finora. Even after approval, the AI does not issue refunds, send dispute responses, post ledger entries, write off debts or submit disputes [1]. See F.9.4.

### 9.5. AI Output Validation & Fallback

Rules check the role of each amount, dates, evidence, scope and actions. Gemini Decision 2 reviews the evidence, reasoning, authority, actions and any refund risk. The highest score is used. This is an internal alert threshold and has not been calibrated to represent the probability of error.

**Table 20.  Decisions based on the highest risk score**

| Score | Investigation before display | Draft before signing |
|---|---|---|
| From 0 to below 0.35 | Use only if all rules are met. | Refer to an authorised person for review. |
| From 0.35 to below 0.80 | The Agent rewrites the proposal once. If it still fails, show the rules-based result. | Block signing and handoff and record the reason. Unblock only when a new version receives a passing score. |
| From 0.80 to 1 or unable to score | Show the rules-based result. | Block as above. The accountant can still view the evidence and forms. |

An incorrect source, a missing citation or a model error invalidates the AI proposal. The accountant can still view the evidence and forms. A low score does not waive mandatory checks. See F.9.5.

### 9.6. Data Protection & Access Control (R09)

**Who can view the data.** Check access rights for the business before every retrieval, including history and exported files. Return no data if the request falls outside the authorised scope. The accountant prepares the case. The business owner selects channels and grants access. Channel operations staff receive requests through Mai.

**Data leaving the system.** Replace names with labels in the case, remove identifying information and rescan all text, including free text, before sending it to AI. Mask buyer data in logs, videos and cases sent to partners. Authorised users send the material themselves. The detector may miss unfamiliar names. Contract images may not yet be masked.

**Test only with simulated data.** External image-reading services have not been enabled for real data in the absence of an agreement. Before a pilot with real data, establish the basis for processing buyer data, put data-sharing agreements in place, assess recipients and complete the controls in F.9.6.4–F.9.6.5. Finora is not yet connected to VPBank.

### 9.7. Merchant Consent Management

Permission to reconcile does not automatically grant permission to use verified revenue to assess eligibility for financing or recommend banking services. By default, permission is granted for neither purpose. The business owner decides on each purpose separately before the data is used.

**Table 21.  Merchant consent lifecycle**

| Stage | Conditions and outcomes |
|---|---|
| Before granting consent | The business owner previews the list of data fields for the business in question. |
| When consent is granted | Record the business, purpose, account granting consent, time and consent version. |
| Immediately before use | Deny use if permission is missing, consent has been withdrawn or the version does not match. Log the denial. |
| When consent is withdrawn | Stop all subsequent use for the purpose for which consent was withdrawn. Reconciliation continues. |
| When consent is granted again | Create a new version. The old version remains invalid. |

The MVP returns only the names of the fields intended for sharing and does not yet send revenue data outside the system. The consent record does not yet include the field list or data version. Both must be added before real data is used. See F.9.7.

### 9.8. Audit Trail & Accountability

Logs contain no unmasked buyer data. Previous versions are not overwritten.

**Table 22.  Information to record by event type**

| Event | Information recorded |
|---|---|
| Calculation of amounts and dates | Data version, contract, formula, assumptions and missing sources. |
| Investigation result | Assessment, evidence reference and location, unresolved discrepancies and source of the result (rules or AI). |
| User review | Reviewer, time, data version and reason for acceptance or rejection. |
| Proposal and signature | Source, obligation version, action, recipient, amount, reason, evidence, user performing the action, time and change history. |
| Handoff and response | Receipt ID, person handing off the case, response and partner reference ID. |
| Granting and withdrawing data permissions | Person, purpose, version and time. Denials are also logged. |

From a proposal, the reviewer must be able to trace the evidence, obligation version and signatory, then check these against the receipt. A receipt does not prove that the funds have arrived or that the books have been corrected. For independent verification, the operator must store the final hash of the log chain elsewhere and check it against the chain during the review.

## 10. Merchant Analytics & Channel Recommendation

This chapter presents the metrics Finora provides to merchants. For each channel, the MVP displays the full payment receipt rate and the full match rate separately, together with the orders left out of the first rate and the reason for each (screen M09). D.8 shows the calculation. Metrics for evaluating Finora itself are in Chapter 11.

### 10.1. Merchant & Channel Performance Metrics (R10)

Figures are calculated as at 2 Dec 2026 for each business and sales channel. They can also be viewed by payment method and partner. Sum the numerators and denominators before dividing. If the denominator is 0, mark the metric as not yet calculable. For how to trace individual transactions, see F.10.1.

Standard orders have a valid scheduled payment and a positive net amount. Exclude cash payments, cancelled orders, orders requiring a refund, refunded orders and unscheduled duplicate charges. Excluded orders remain on the review list.

**Table 23.  Reconciliation metrics by channel**

| Metric | How to interpret it |
|---|---|
| Payment received in full | Orders for which the original net amount was received in full / all standard orders, including those not yet due. By value, divide the total gross value of orders paid in full by the total gross value of the sample. |
| Fully matched | Orders for which all funds, book entries and obligations to customers have been accounted for / all orders. Orders with missing sources or pending items are not yet included in the numerator. |
| Deductions and fees | Show processing fees, commissions, deductions, shipping, penalties, refunds and adjustments separately. Calculate the effective fee in basis points as 10,000 × actual processing fees deducted / amount paid by customers, using the same sample of transactions for which fees can be determined. |
| Speed and timeliness | Report the median and 90th percentile of the number of business days from the R03 reference date to receipt in full. The on-time rate covers only regular orders with an expected receipt date on or before the cut-off date, including orders still within the grace period. Divide the number of orders in this group paid in full by the expected date by the total number of orders in the group. If the group is empty, do not calculate the rate yet. |
| Exceptions and receivables ageing | Orders with open findings / all orders. Break down by shortfalls, overpayments, customer funds, ledger mismatches and unidentified amounts. Age only overdue shortfalls beyond the grace period, in bands of 0–5, 6–20 and over 20 business days. |
| Incoming funds | Distinguish identified sales receipts, verified non-sales receipts and receipts of unknown origin. Report debits separately. |

### 10.2. Channel Evaluation Criteria

Compare total cost, speed, on-time rate and the ability to trace each order by reference code across the same group of transactions. To switch, add or drop a channel, customers must be able to use the proposed arrangement, the business owner must agree and the benefit after all additional costs must be positive (F.10.2).

### 10.3. Channel Recommendation Rules (R11)

R11 is rules-based. **Retain conditionally** when there is insufficient evidence to switch. Specify what needs fixing and the review date. **Switch** when a quote, payout schedule and matching reference are available. **Add** after measuring new demand and sales diverted from the existing channel. **Drop** when there is a plan to serve customers and settle outstanding cases. If all options are ruled out, report that none meets the criteria and recommend reviewing the constraints.

### 10.4. VPBank Alternative Assessment

Even when retaining a non-VPBank service, compare it with the closest alternative under section 6.3 of the case brief [1] and the service catalogue dated 7 Dec 2026 [2]. No individual quote or committed payout schedule is available yet. Do not use simulated fees as VPBank prices.

**Table 24.  Closest VPBank alternative by payment method**

| Current method | VPBank alternative | Comparison limitations |
|---|---|---|
| QR or bank transfer | MerchantQR | Compare using the same group of customers paying by bank transfer. |
| Card payments at the till | POS/SmartPOS, consider SoftPOS | SoftPOS depends on the device and requires a contactless card. |
| Standalone website | EcomPay | Only for suitable online payment flows. |
| E-wallet payments at the till | MerchantQR | This changes how payments are accepted and may not support the same e-wallet. |
| COD | EcomPay for customers willing to pay upfront | Compare only for customers willing to pay upfront. A payment gateway does not replace a COD carrier. |
| Payments via a marketplace | No alternative | A web payment gateway cannot take over the marketplace’s obligation to hold funds. Check other payment methods on the same channel separately. |
| Cash | Not applicable | There is no non-VPBank service to replace. |

Sources: section 6.3 of the case brief [1] and docs/vpbank-merchant-services-snapshot.md dated 7 Dec 2026 [2]. No VPBank quote or SLA is available yet. Do not attribute simulated fees or SLAs to VPBank.

Current fees for MCH-018’s eight OnePay transactions total VND 44,717. Under the online fee schedule effective 1 Aug 2024 [32], fees would fall by VND 17,653 if all transactions used Napas debit cards, or rise by VND 9,411–13,715 if all used international cards in Vietnam. Taxes, maintenance fees and switching costs are not yet included. Verify the card types and request a quote (F.10.4).

### 10.5. Merchant-Level Recommendation Examples

**Table 25.  Decisions by business as at 2 Dec 2026**

| WEB channel and supporting documents | Actions required for conditional retention | When to consider EcomPay |
|---|---|---|
| MCH-018 received payment in full for 23/30 regular orders and matched 22/32 orders. Five orders had shortfalls totalling VND 1,567,890 after the grace period. | Verify two COD amounts from JNT and GHN totalling VND 1,161,970. Wait for VND 120,990 from GHTK, still within the grace period. Check separately the two delivery fees of VND 35,000 each that OnePay left out (ORD-00394 and ORD-01107). | Pilot only with customers willing to pay upfront, provided an order reference is available and the benefit remains positive after fees, switching costs and abandoned orders. A COD carrier is still needed for customers who pay on delivery. |
| MCH-011 received payment in full for 22/26 regular orders and matched 20/28 orders. One COD amount of VND 1,723,585 was overdue. | First submit the customer refund for ORD-00373 for approval. Check whether VNPAY charged the customer twice. Ask J&T about ORD-00985. Check the MoMo fee schedule recorded in the ledger. | Compare across the same group of online card and e-wallet transactions. Switch only if this reduces double charges or total cost, yields a net benefit and meets the criteria in section 10.2. |

**Marketplace payments.** For MCH-011, there is no recommendation yet to drop the marketplace solely because of the penalty on ORD-00655. The VND 15,000 deduction is on the payout statement, but its basis has not been verified. Check the terms and the timing of the handoff to the carrier before making a claim (section 8.10). EcomPay cannot take over settlement from the marketplace. Review both businesses after the next settlement cycle (D.8, F.10.5).

## 11. Success Metrics & Expected Benefits

This chapter assesses the success of Finora itself. Merchant metrics are in Chapter 10.

### 11.1. Success Criteria & KPIs (R12)

**Table 26.  Test results and criteria for the pilot with accountants**

| Metric | Result or assessment method |
|---|---|
| Coverage | For 2,314 orders, the net amount and date require no assumptions. For 4 orders, the card payment route is assumed. For 82 orders, a reason is given for why a forecast is not yet possible. Targets: outputs for 2,400/2,400 orders, 40/40 businesses assessed and 40/40 with valid recommendations. |
| Accuracy | Amounts, dates and blank cells matched for 50/50 practice rows under D.2. Score causes, edge cases and handling decisions separately. |
| First-time-right handoff | Cases that pass on the first submission by the deadline / all assigned cases due, including those not submitted. An independent assessor scores cases under F.11.1. A case can still pass if work correctly stops because supporting documents are missing. The rate must be no lower than the control rate. |
| Effort and cost | Calculate minutes of active work across all roles per 100 orders. Record waiting time separately. Divide total labour, data, AI and review costs by the number of cases that pass. If no cases have passed, record that the figure cannot yet be calculated. |
| Safety | The target is 0 incorrect refunds, premature claims, data leaks, breaches of authority or incorrectly closed obligations. A single serious error stops the affected workstream. |

### 11.2. AI Value & Effectiveness Assessment

On 23 Dec 2026, the team reconstructed six publicly reported incidents as simulated cases. Each incident yielded two cases for the same amount, one without and one with the decisive evidence. The rules closed the books automatically in one case. The team ran AI five times on each of the remaining eleven cases. AI was correct in all 55 runs and made no incorrect matches. The team had used this set to refine the system, so this was not a blind test. In the four cases with enough evidence to make a match, both the rules and order ID lookup left all four open. Always choosing the possible match closest in date gave the correct result in 5/11 cases, left 1 solvable case open and made incorrect matches in 5 cases. For the store’s own notation, AI resolved 0/12 orders before the accountant explained it and 12/12 afterwards (F.11.2).

When two sources contradicted each other, Finora surfaced two of three planted cases with the current instructions. It missed the third in all five runs (F.11.2.3). Checks by rules and people must remain in place. Across six simulated cases with suggestions ready in advance, total handling time fell by 14.6% compared with using the rules. Excluding the duplicate QR scan case, the remaining five cases took 9.1% longer. If users had to wait for AI, total time increased. Productivity benefits for real accountants have not yet been demonstrated.

### 11.3. Expected Benefits for Merchants

After the MVP, the team proposes a free Basic plan and an Investigation plan at VND 99,000/month for up to 10 cases. With 288 hours of reconciliation/year, a value of VND 100,000/hour and 50% of the time saved available for other work, assumed reductions in effort of 12% and 22% yield VND 1,728,000 and VND 1,980,000/year respectively after fees (E.3, F.11.3).

**Upgrading adds only VND 252,000/year in the base scenario.** If Investigation reduces effort by only 20% and Basic by 12%, the additional time available for other work is 288 × (20% − 12%) × 50% / 12 = 0.96 hours/month, worth VND 96,000. This falls VND 3,000 short of covering the fee. The hours actually put to other use as a result of upgrading must therefore be measured separately.

### 11.4. Expected Benefits for VPBank

In the base scenario, each active business generates an average annual funding margin of VND 315,000, a payment margin of VND 86,400 and fees of VND 71,280. Deducting VND 70,764 in variable costs leaves VND 401,916 before acquisition costs, baseline operating costs and investment. Only net increases in balances and fee-generating transaction volumes relative to the control group count. New purposes for data use require separate consent (F.11.4).

### 11.5. Financial Assumptions & Business Case

The model uses the defaults in Appendix B of the case brief for the three years after launch: a discount rate of 12%/year, adoption rates of 20% – 50% – 80%, 1,760 productive hours/person/year and 6 hours of reconciliation/week. The eligible business base and commercial performance are assumptions (E.1–E.7).

**Table 27.  VPBank’s three-year financial results**

| Three years, VND million unless otherwise stated | Low | Base | High |
|---|---|---|---|
| Eligible base, businesses | 1,150 | 5,500 | 12,500 |
| Average number of active businesses in the final year | 920 | 4,400 | 10,000 |
| Percentage of months paid for | 2% | 6% | 12% |
| CapEx | 744 | 744 | 744 |
| OpEx including pilot measurement | 1,637.21 | 2,584.95 | 4,238.55 |
| Benefits to VPBank before costs | 182.78 | 3,899.61 | 23,982.38 |
| Total costs | 2,381.21 | 3,328.95 | 4,982.55 |
| VPBank’s NPV | −1,918.02 | 189.55 | 14,261.16 |
| Nominal ROI | −92.32% | 17.14% | 381.33% |
| Nominal payback | Not within 36 months | 29.60 months | 4.23 months |

The base scenario assumes 3,000 businesses from VPBank’s own base and 2,500 from partners. With only VPBank’s own base, net present value (NPV) is **−VND 643.69 million**. Holding other variables constant, at least 1,932 external businesses are needed. No distribution agreements are in place yet (Scenarios D24:D25, F.11.5).

**The growth plan** will be considered only if the pilot meets its success conditions. Trading fees for cash flows and expanding to 100 accounting firms raises ROI to 39.1% and NPV to VND 1,036.50 million, with payback after 24.0 months. These are still assumptions (F.11.5.3).

### 11.6. Measurement & Validation Plan

The team has tested the rules on the data supplied with the case brief and compared AI with the rules on the same simulated data. When testing with real accountants, use different batches with comparable order counts, channels and difficulty to prevent participants from remembering the answers. Finalise the correct answer for each obligation before testing. Assessors will not know which plan was used. Report case counts and rates by task type, showing separately the cases where work correctly stopped for lack of evidence (F.11.6).

<a id="pilot"></a>

### 11.7. Pilot Proposal & Success Conditions

**The team requests only VND 180 million for the pilot**, comprising VND 135 million for the prototype and VND 45 million for pilot measurement. The next investment of VND 609 million depends on the validation results. For full deployment, both rounds are counted in year 0 (E.2). The VND 180 million does not cover the security work needed before accepting real data (Table 117), because its VND 165 million sits in the next round. Before the 12 businesses load real data, VPBank either provides these controls in its own environment or releases the VND 165 million early, which raises the amount at risk to VND 345 million. Until then, measure with simulated data only.

**Table 28.  Pilot with 12 businesses over 8 weeks**

| Phase | Approach and decision criteria |
|---|---|
| Weeks 1–2 | Recruit 12 retail businesses. Each must receive both marketplace settlements and COD payments directly from carriers for orders sold through its own channels. Each must be able to obtain supporting documents for both flows, still use manual handoffs and have an accountant and a second person authorised to check and sign. The business owner decides on data connections and how to collect payments (section 1.4.3). Confirm the scope of consent and measure the current process, including file imports. |
| Weeks 3–6 | Randomly assign 6 businesses to use Basic first and 6 to use Investigation first, then switch plans. Include time spent checking and correcting. Log the hours redirected to other work and normalise them to the same monthly order volume. |
| Weeks 7–8 | Invite all 12 business owners to buy one month of Investigation. At least one actual, authorised payment is required to continue the pilot. One buyer does not establish that 6% of months will be paid for or that buyers will purchase again. |
| Conditions that must all be met | Compared with the previous process, Investigation reduces median minutes/100 orders by at least 20%, and at least 50% of the hours saved are put to other use. Compared with Basic, the median increase in hours put to other use exceeds 0.99 hours/month. Accuracy and the first-time correct handoff rate do not fall. There are no safety errors. |
| Stop or repeat measurement | A serious error stops the affected workstream. If AI does not outperform the rules, stop selling the AI plan. Do not release further funding if there are too few batches, removing one pair reverses the conclusion or no actual payment has been received yet. |

Before expanding, track a larger group for at least 6 months. Measure repeat purchases, costs, average daily balances and new payment volume. Subtract the change over the same period in a comparable group of non-users from the before-and-after change in the user group. Analyse internal and partner customer groups separately. Roll out only if the recalculated NPV is positive, upgrading the plan is beneficial and controls still meet requirements (F.11.7).

## APPENDICES

## Appendix A. Business Rule & Parameter Catalogue

This appendix is a quick reference. Each rule is defined in full in the section cited. For the full rule, see the section cited and the detailed section with the same number in Appendix F. Where sources differ, apply the order of precedence in section 7.1.

### A.1. Business Rule Register

**Table 29.  Register of thirteen groups of rules**

| Code | Item | Definition | Source | Requirements using the rule |
|---|---|---|---|---|
| R01 | Data scope and cut-off time | Section 7.2 | Appendix A [1] | BR-01, BR-08 |
| R02 | Net amount under the contract | Section 7.3 | Appendix A [1], package [2] | BR-01 |
| R03 | Payment due date, grace period and overdue status | Section 7.4 | Appendix A [1], calendar [2] | BR-01, BR-04 |
| R04 | Matching and two-way checks | Section 7.5 | The team's proposal | BR-02 |
| R05 | Balance, obligations and proposed amount | Section 7.6 | The team's proposal | BR-02, BR-03, BR-04, BR-06 |
| R06 | Classification of causes | Section 7.7 | root_causes.csv [2] | BR-04, BR-05 |
| R07 | Priority order and response deadlines | Section 9.1 | Section 6.2, Recommend section [1] and the team's proposal | BR-03, BR-04 |
| R08 | Authority and number of signatures | Section 9.3 | Section 6.4 [1] | BR-02, BR-03, BR-06 |
| R09 | Access rights, consent and AI | Sections 9.4–9.7 | Section 6.4 [1], the team's proposal | BR-05, BR-08 |
| R10 | Metrics by merchant and channel | Section 10.1 | Section 6 [1], the team's proposal | BR-07 |
| R11 | Channel recommendations | Section 10.3 | Section 6.3 [1], the team's proposal | BR-07 |
| R12 | Finora success criteria | Section 11.1 | The team's proposal | BR-10 |
| R13 | Assessment, action, outcome tracking and reuse of precedents | Sections 8.4–8.9 | The team's proposal | BR-09, BR-11 |

### A.2. Thresholds & Tolerances

**Table 30.  Behaviour at each threshold boundary**

| Threshold | Below | At the threshold | Above | Rule |
|---|---|---|---|---|
| Amount tolerance: VND 0 | VND 1 short: raise a flag | 0: match | VND 1 over: raise a flag | R02, R04 |
| Cut-off time T on a business day | T−1 second: retain the original date | T: move to the next business day | T+1 second: move to the next business day | R03 |
| Grace period end date | Before the deadline: wait | On the grace period end date: still pending | The following day: overdue | R03 |
| Bank transfer matching: D to D+5 calendar days | D−1: exclude | D and D+5: candidates | D+6: exclude | R04 |
| Number of approvers: VND 1,000,000 | 999,999: one | 1,000,000: one | 1,000,001: two | R08 |
| Response deadline alert: 2 business days | D+1: alert | D+2: alert | D+3: no alert yet | R07 |
| AI risk: 0.35 | 0.349: may be referred for review | 0.350: suspend signing | 0.799: suspend signing | R09 |
| AI risk: 0.80 | 0.799: suspend signing | 0.800: block | 1 or invalid: block | R09 |
| Age of open items: 5 and 20 business days | 5: 0–5 group | 6 and 20: 6–20 group | 21: over 20 group | R10 |
| Net benefit of switching channels: VND 0 | Negative: do not switch | 0: threshold not met | VND 1: eligible for further consideration | R11 |
| Recurrence alert: two cases in 30 calendar days | One qualifying case: no alert yet | Two qualifying cases: alert | More than two: alert | R13 |

All book corrections require two signatories, regardless of the amount.

A non-business day always rolls forward to the next business day exactly once, even after the cut-off time. Recurrence alerts count only distinct cases for the same business, partner, cause and processing step, verified from D−29 to D (section 8.9).

### A.3. Parameter Values & Sources

Table 101 gives the values and the reasons for choosing them. Table 31 lists the contract parameters in the simulation package [2], in the file merchant_provider_contracts.csv. These are not the providers’ actual fee schedules.

**Table 31.  Contract parameters in the simulation package**

| Method, partner | Fees and deductions | SLA (business days) | Cut-off time |
|---|---|---|---|
| CASH | No fee | 0 | 24 hours |
| BANK_TRANSFER | No fee | 0 | 15 hours |
| VIETQR | No fee | 1 | 17 hours |
| VNPAY | 88 bps | 1 | 17 hours |
| MOMO | 110 bps until 14 Oct 2026. 150 bps from 15 Oct 2026. | 1 | 17 hours |
| ZALOPAY | 120 bps | 1 | 17 hours |
| ONEPAY | Domestic cards 176 bps. International cards 275 bps. | 2 | 17 hours |
| COD (GHN, GHTK, JNT) | 150 bps + VND 11,000 | 7 | 17 hours |
| SHOPEE | Commission 450–850 bps, payment fee 150 bps, deduction 0 or 150 bps | 2 | 17 hours |
| LAZADA | Commission 500–850 bps, payment fee 150 bps, deduction 0 or 150 bps | 2 | 17 hours |
| TIKTOK | Commission 700–1,000 bps, payment fee 200 bps, deduction 0 or 150 bps | 3 | 17 hours |
| SHOPEEFOOD | Commission 1,950–2,050 bps, deduction 0 or 150 bps | 1 | 17 hours |
| GRABFOOD | Commission 2,450–2,550 bps, deduction 0 or 150 bps | 7 | 17 hours |

### A.4. Catalogue of 22 Root Cause Codes

**Table 32.  Twenty-two cause codes in the data package**

| Code | Meaning | Group | Contact |
|---|---|---|---|
| NONE | Match | No mismatch | None |
| IN_TRANSIT | Funds still within the settlement period | Within the settlement period | None |
| DUPLICATE_CAPTURE | Charged twice | Excess funds | payment_ops |
| CANCEL_NOT_REFUNDED | Cancelled order not yet refunded to the customer | Excess funds | merchant_finance |
| COD_NOT_REMITTED | COD collected but not yet remitted | At risk | carrier_ops |
| SETTLEMENT_LATE | Overdue payout | At risk | payment_ops |
| PROVIDER_HOLD | Provider withholding funds | At risk | payment_ops |
| FEE_OVERCHARGE | Fee higher than the contracted rate | At risk | payment_ops |
| SHIPPING_OMITTED | Shipping charge missing from payout | At risk | payment_ops |
| PAYOUT_NETTING | Payout penalty despite on-time delivery | At risk | marketplace_ops |
| PARTIAL_PAYMENT | Customer underpayment | At risk | merchant_finance |
| FALSE_PAYMENT_SUCCESS | POS reports a successful payment but no funds received | At risk | payment_ops |
| CHARGEBACK | Debit due to a card dispute | Already incurred | payment_ops |
| CASH_DRAWER_SHORT | Cash shortfall at the end of the shift | Already incurred | store_ops |
| TRANSFER_UNMATCHED | Bank credit not yet matched to an order | Unallocated | bank_recon |
| ORDER_MAPPING_ERROR | Matched to the wrong order ID | Misallocated | payment_ops |
| FEE_NOT_ACCRUED | Payment gateway fee not yet posted | Books | merchant_finance |
| STALE_FEE_SCHEDULE | Outdated fee schedule used internally | Books | merchant_finance |
| REFUND_NOT_SYNCED | Refund issued but entry not yet reversed in the books | Books | merchant_finance |
| PLATFORM_SUBSIDY_MISSING | Marketplace subsidy not yet recorded | Books | merchant_finance |
| COMMISSION_NOT_ACCRUED | Marketplace commission not yet posted | Books | merchant_finance |
| WITHHOLDING_NOT_ACCRUED | Payout deduction not yet recorded | Books | merchant_finance |

Source: reference/root_causes.csv [2]. The default course of action is in Table 99.

### A.5. Rule Exceptions & Assumptions

**Table 33.  Rule exceptions and associated assumptions**

| Scenario | Approach | Limitation |
|---|---|---|
| Unknown card payment route | Apply the domestic fee schedule under Appendix A [1] and record this as an assumption. Four orders fall into this category. | Insufficient basis for a fee claim. |
| Two sources indicate different payment routes | Apply the domestic fee schedule and retain the discrepancy between sources for investigation. | The team's choice. |
| 150 bps deduction for household businesses on marketplaces | Use as a simulation parameter from the package [2]. | Do not infer actual tax liability. |
| Cash collected on a non-business day | Keep the reference date for sample comparison separate from the cash count date. | Do not create a claim against the bank. |
| Adjustment line without an order ID | Keep at settlement period level. | Do not allocate to any order. |
| Payout statement lacks dates for individual lines | Use the date of the linked settlement batch. | Record the limitation in the case. |
| Two charges at the same time | Block the refund until the excess charge is identified. | Confirmation from the payment gateway is required. |
| The team's internal thresholds | Review before use outside the simulation environment. | No statistical basis yet. |

## Appendix B. Requirements Traceability Matrix

Read B.1 to B.5 in order to trace real-world indicators through to source code and tests. B.6 checks coverage against the requirements of the case brief.

### B.1. Evidence–Pain Point–User Need Mapping

**Table 34.  Evidence, pain points and user needs**

| Problem | Evidence | Source type | Need | Level of certainty |
|---|---|---|---|---|
| P01 | Cases of customers being charged twice for online payments [16] | Government agency | N01 | Confirmed to occur. Frequency unknown. |
| P02 | Process for matching waybills against the carrier’s payout statement [3] | Software documentation | N02 | Confirmed process. Frequency unknown. |
| P03 | 53% of a sample of 80 businesses lacked supporting documents from marketplaces [14]. Shipping charges deducted as recorded in the reconciliation report [11] | Academic survey, carrier guidance | N03 | Measured, small sample. |
| P04 | Payments credited to an old account [10]. Settlement periods combined for amounts below VND 50,000 [17] | Carrier guidance | N04 | Confirmed mechanism. Frequency unknown. |
| P05 | Response deadline in VNPAY’s terms [18] | Terms of service | N05 | Confirmed obligation. |
| P06 | Example of separating shipping charges from the amount due from the carrier [19] | Accounting software documentation | N06 | Confirmed scenario. |
| P07 | 32.28% of sellers plan to expand their sales channels [9] | Platform survey | N07 | Assumption. Check against each business owner’s most recent decision to keep or change a channel. |
| P08 | Section 6.4 of the case brief [1] | Case brief requirement | N08 | Mandatory. No market data yet. |

### B.2. User Need–Business Requirement Mapping

**Table 35.  User needs and the business requirements that address them**

| Need | Item | Directly addresses the need | Supports the need |
|---|---|---|---|
| N01 | Distinguish charges, reversals and refunds | BR-03, BR-06 | BR-02 |
| N02 | Have a list of eligible orders independent of the payout statement | BR-02 | BR-01 |
| N03 | Recalculate using the correct version of the terms | BR-01, BR-05, BR-11 | BR-02 |
| N04 | Know the partner, net amount, payment due date and date to check payment | BR-01, BR-04 | BR-02, BR-05, BR-11 |
| N05 | Track the deadline and person responsible, and follow up until supporting documents are available | BR-03, BR-04, BR-09, BR-10, BR-11 | BR-05, BR-06 |
| N06 | Distinguish payments received, unallocated amounts and bookkeeping errors | BR-02, BR-06, BR-11 | — |
| N07 | Compare fees, speed and open items | BR-07 | — |
| N08 | See the evidence, version and scope before signing | BR-05, BR-06, BR-08, BR-11 | — |

### B.3. Business Requirement–Use Case–User Story Mapping

**Table 36.  Business requirements, use cases and user stories**

| Code | Business requirement | Use case | User Story |
|---|---|---|---|
| BR-01 | Forecast the amount receivable and payment due date | UC01 | US-M1 |
| BR-02 | Match in both directions | UC01 | US-M2, US-M3 |
| BR-03 | Prioritise and protect customers’ funds | UC02, UC04 | US-M4, US-M8 |
| BR-04 | Track COD payments and submit trace requests | UC04 | US-M5, US-M6 |
| BR-05 | Investigate exceptions with supporting evidence | UC03 | US-M7 |
| BR-06 | Approve and control book corrections | UC04, UC05 | US-H2, US-K1 |
| BR-07 | Channel metrics and recommendations | UC08 | US-H1, US-H3 |
| BR-08 | Data protection and consent | UC09, UC11 | US-H4, US-H5 |
| BR-09 | Reuse verified lessons | UC10 | US-K3 |
| BR-10 | Measure processing time | UC06 | US-K4 |
| BR-11 | Manage findings through to closure | UC04, UC06, UC07 | US-M9, US-M10, US-K2, US-V1 |

### B.4. User Story–Business Rule–Acceptance Criteria Mapping

**Table 37.  User stories, rules and acceptance criteria**

| User Story | Rule | Acceptance criteria |
|---|---|---|
| US-M1 | R01, R02, R03 | AC-M1.1 Complete data. AC-M1.2 Cut-off time boundary. AC-M1.3 Payment collection not yet confirmed. |
| US-M2 | R04, R05 | AC-M2.1 Missing order. AC-M2.2 Offsetting amounts mask a mismatch. AC-M2.3 Replayed row. |
| US-M3 | R04, R05, R08 | AC-M3.1 Two orders both match. AC-M3.2 First match. AC-M3.3 Incorrect match already recorded in the ledger. AC-M3.4 Outside the date range. |
| US-M4 | R07 | AC-M4.1 Customer funds take priority. AC-M4.2 Due date warning threshold. AC-M4.3 Due date unknown. |
| US-M5 | R03, R05, R06 | AC-M5.1 Overdue, funds not yet received. AC-M5.2 Carrier reports funds transferred. |
| US-M6 | R03, R07 | AC-M6.1 Still within the grace period. AC-M6.2 Scheduled check due. |
| US-M7 | R06, R09 | AC-M7.1 Insufficient evidence. AC-M7.2 Incorrect AI conclusion. AC-M7.3 AI unavailable. |
| US-M8 | R05, R08 | AC-M8.1 Charged twice. AC-M8.2 Refund pending. AC-M8.3 Partial refund. |
| US-M9 | R13 | AC-M9.1 Sufficient evidence. AC-M9.2 Insufficient evidence. AC-M9.3 Mai disagrees. AC-M9.4 Reason missing. AC-M9.5 No action required. |
| US-M10 | R13 | AC-M10.1 Partial payment. AC-M10.2 Rejection. AC-M10.3 No response. AC-M10.4 Transaction reversed. |
| US-K1 | R05, R08 | AC-K1.1 Unrecorded fee. AC-K1.2 Error confined to the general journal. |
| US-K2 | R13 | AC-K2.1 Complete handoff information. AC-K2.2 Assignee or deadline missing. |
| US-K3 | R13 | AC-K3.1 Recurring error. AC-K3.2 Conditions not met. AC-K3.3 Learning from explanations. AC-K3.4 Stop using a lesson if rejected. |
| US-K4 | R12 | AC-K4.1 Separate active work time from waiting time. |
| US-H1 | R10 | AC-H1.1 Source traceable. AC-H1.2 Empty sample. |
| US-H2 | R08 | AC-H2.1 Number of signatories determined by threshold. AC-H2.2 Duplicate signatory. AC-H2.3 Incorrect signing order. AC-H2.4 Splitting amounts to bypass the threshold. AC-H2.5 Change in evidence. AC-H2.6 One-time handoff. |
| US-H3 | R11 | AC-H3.1 Missing quotation. AC-H3.2 Benefit threshold. |
| US-H4 | R09 | AC-H4.1 Grant consent for one purpose. AC-H4.2 Revoke consent. |
| US-H5 | R01, R09 | AC-H5.1 Outside the permitted scope. AC-H5.2 Mask data before sending it to AI. |
| US-V1 | R13 | AC-V1.1 Request content. AC-V1.2 Unable to obtain supporting documents. |

### B.5. Acceptance Criteria–Test Case–Implementation Mapping

Table 38 lists the names of 33 test files in tests/backend that relate to the rules. The team reported that the run on 22 Dec 2026 covered 31 files, with 520 tests passed and one test skipped because it required a live AI call. Automated tests do not yet replace user acceptance testing for each criterion.

**Table 38.  From acceptance criteria to test cases and automated tests**

| User Story | Problem | BR | Rule | AC number | Test case | Automated test |
|---|---|---|---|---|---|---|
| US-M1 | P03, P04 | BR-01 | R01, R02, R03 | 3 | T01, T02, T03 | financial_intelligence/ test_forecast_practice |
| US-M2 | P02 | BR-02 | R04, R05 | 3 | T04, T05, T09 | financial_intelligence/ test_customer_and_settlement |
| US-M3 | P06 | BR-02 | R04, R05, R08 | 4 | T04, AI-T5–8, AI-T12–17. AC-M3.2 requires the source to be reloaded. | financial_intelligence/ test_customer_and_settlement, investigation/ test_simulation |
| US-M4 | P01, P05 | BR-03 | R07 | 3 | T15 | resolution/ test_priority |
| US-M5 | P04 | BR-04 | R03, R05, R06 | 2 | AC-M5.1 (D.4), AI-T9 | financial_intelligence/ test_demo_situations, recovery/ test_proposals |
| US-M6 | P04, P05 | BR-04 | R03, R07 | 2 | T02, T15 | financial_intelligence/ test_demo_situations, api/ test_daily_work, test_case_monitor |
| US-M7 | P03, P08 | BR-05 | R06, R09 | 3 | T12, AI-T1 to AI-T4, AI-T9 to AI-T11 | investigation/ test_investigation, test_counterevidence |
| US-M8 | P01 | BR-03 | R05, R08 | 3 | T06, T07, AI-T10 | financial_intelligence/ test_refund_matrix, api/ test_refund_receipts |
| US-M9 | P03, P05, P08 | BR-11 | R13 | 5 | T10, T12, AI-T1 to AI-T4 | recovery/ test_proposals, test_evidence_gate, api/ test_case_flow, test_finding_confirmation |
| US-M10 | P05 | BR-11 | R13 | 4 | T08, T10 | resolution/ test_resolution_domain, api/ test_receipt_recovery, test_case_monitor |
| US-K1 | P06 | BR-06 | R05, R08 | 2 | T07, T08, C.7 (ORD-00315) | api/ test_book_adjustment |
| US-K2 | P05, P06 | BR-11 | R13 | 2 | AC-K2, T08 | api/ test_dossier_export, test_daily_work |
| US-K3 | P05 | BR-09 | R13 | 4 | AC-K3.1–K3.4, AI-T18–19 | knowledge/ test_routes, test_cod_repeat, test_feedback. investigation/ test_lesson |
| US-K4 | P05 | BR-10 | R12 | 1 | R12 | Measure manually during the pilot |
| US-H1 | P07 | BR-07 | R10 | 2 | T13 | financial_intelligence/ test_contract_metrics, test_rail_evidence, presentation/ test_owner_channels |
| US-H2 | P01, P08 | BR-06 | R08 | 6 | T10 | governance/ test_governance, test_decision_gate, api/ test_finding_confirmation |
| US-H3 | P07 | BR-07 | R11 | 2 | T14 | channel_review/ test_rules, test_review, test_channel_economics |
| US-H4 | P08 | BR-08 | R09 | 2 | T11 | api/ test_trust |
| US-H5 | P08 | BR-08 | R01, R09 | 2 | T11 | api/ test_store_access, governance/ test_output_guard |
| US-V1 | P03, P05 | BR-11 | R13 | 2 | AC-V1, AI-T1 to AI-T4 | recovery/ test_evidence_gate |

### B.6. Hack4Biz Requirement Coverage Matrix

**Table 39.  Case brief requirements and where they are addressed**

| Item in the case brief [1] | Requirement | Where addressed | Coverage |
|---|---|---|---|
| 6.1 | MVP runs the full workflow and has a user interface | Section 3.3, section 5.5 | Full |
| 6.2 | Analyze, Forecast, Evaluate, Recommend | Section 4.2 | Full |
| 6.3 | Comparison with the closest VPBank alternative | Section 10.4 | Full |
| 6.4 | AI does not execute financial actions autonomously | Section 9.4 | Full |
| 6.4 | Named approver, with a second approver for amounts above VND 1,000,000 or for book corrections | Section 9.3 | Full |
| 6.4 | Audit trail | Section 9.8 | Full |
| 6.4 | Points at which data consent is requested | Section 9.7 | Full |
| 6.4 | Personal data masking and merchant isolation | Section 9.6 | Full |
| 7 | ORD-00047, ORD-00373, ORD-02186 and one scenario chosen by the team | Sections D.4–D.7 | Full |
| 7 | Perspectives of merchants MCH-018 and MCH-011 | Section 10.5, section D.8 | Full |
| 8.1 | Market, segments and problem statement | Chapter 1 | Full |
| 8.1 | Stakeholders and their needs | Chapter 2 | Full |
| 8.1 | As-Is and To-Be processes | Chapter 3 | Full |
| 8.1 | Business requirements and priorities | Chapter 5 | Full |
| 8.1 | Rules and parameters with their basis | Chapter 7, Appendix A | Full |
| 8.1 | Scope, exclusions, assumptions and risks | Chapter 4 | Full |
| 8.1 | Success metrics and benefits | Chapter 11 | Full |
| 8.2 | CapEx, OpEx, benefits and ROI across three scenarios | Section 11.5, Appendix E | Full |
| Deliverable 3 | Business Flow Diagram showing AI and approval points | Figure 1, Figure 2 | Full |
| Deliverable 4 | Use Cases and User Stories, including a “take no action, wait” case | Chapter 6, US-M6 | Full |
| Appendix A | Net amount formula, schedule and grace period | Section 7.3, section 7.4 | Full |
| Appendix B | Default financial parameters | Section 11.5, section E.1 | Full |

“Complete” means that the document covers the requirement in the case brief. The three partially implemented User Stories are listed in Table 92.

## Appendix C. Business Acceptance Tests

Chapter 6 describes the initial conditions, actions and results visible to the user. The cases below test boundary values and changes to individual supporting documents. Variants with modified supporting documents must use a separate test dataset. Record the input version, expected result, observed result, differences, tester and test date for each run. Reordering rows and consistently replacing identifiers must produce the same business conclusion.

### C.1. Contractual Calculation Tests

**Table 40.  Boundary cases for amounts, schedules and contract versions**

| Code | Inputs to test | Required results |
|---|---|---|
| T01 | 50 practice rows, including ORD-00223. Test two conflicting routes or a missing contract. | Match the sample as specified in the README [2]. For 00223, retain the date 11 Sep, the blank sample amount and the forecast of VND 280,966 based on the assumption in Appendix A [1]. Do not guess the fee if the contract is missing. Do not make a claim based on an assumption alone. |
| T02 | T−1 second, exactly T and T+1 second on a business day. Change 14 Oct to 15 Oct for MoMo. ORD-02382 initiated at 16:59:41 and completed at 17:00:41 on 2 Dec | T−1 retains the original date. Both T and T+1 move to a later date. Change 110 to 150 bps. Order 02382 is due on 4 Dec. Its grace period ends on 7 Dec. For order 02186, continue waiting through the end of 3 Dec and check for new source data on 4 Dec |
| T03 | ORD-02400 is pending, SHP-000146 shows a due date of 14 Dec and PAY-002397 has a net amount of VND 776,015. CASH collected for ORD-00342 on Sunday 13 Sep | For a COD order with collection unconfirmed, leave both the net amount and the official date blank. For cash, use VND 748,000 on 14 Sep as the reference, check against cash on hand on 13 Sep and make no claim against the bank |

### C.2. Matching & Reconciliation Tests

**Table 41.  Boundary cases for links, missing orders and debits**

| Code | Inputs to test | Required results |
|---|---|---|
| T04 | Replayed transaction row, duplicate key with a different amount, OMS code conflicting with the gateway code, two identical credits. Test D−1, D, D+5 and D+6 | Merge only replays with identical content. Record conflicts without forcing a match. Of the four dates, only D and D+5 qualify as candidates. Do not ask the customer to pay again while the payment purpose remains unclear |
| T05 | An entire order is missing from the batch. Two expected amounts of VND 200,000 and VND 300,000, with actual receipts of VND 180,000 and VND 320,000. Fee debited in the next period | Detect the missing order using a separate order source. Show a shortfall of VND 20,000 and an excess of VND 20,000 even though the totals balance. Separate the fee from the gross credit and deduct it only once when comparing amounts at the same stage |
| T09 | VND 234,794 received for ORD-01219 via BNK-000030. BNK-000047 subsequently debits VND 339,000. Test with the description removed. Change the total processing fee for ORD-00655 | Treat the disputed amount separately from the original SLA. If there is no reliable key, leave the debit unallocated and request supporting documents. Do not infer a fixed fee of VND 100,000. For marketplace orders, calculate the processing fee only from its separate component |

### C.3. Exception & Resolution Tests

**Table 42.  Boundary cases for refunds, offsets and transaction reversals**

| Code | Inputs to test | Required results |
|---|---|---|
| T06 | Split the payment into VND 400,000 + VND 531,000 or charge VND 931,000 twice. Add a refund of VND 400,000 to PAY-000369, first with pending status, then completed | A correct split produces no excess. While the refund is pending, VND 931,000 remains due to the customer and the new proposed amount is 0. Once the refund is completed against the correct charge and no conflicts remain, VND 531,000 remains due. If the refund is incorrectly linked to PAY-000368, verify again before allowing anyone to sign. The net amount requires separate evidence |
| T07 | VND 1,024,000 collected for cancelled order ORD-01801, with actual receipts of VND 898,048. ORD-00031 fully refunded VND 333,000 via RFD-000015 | In the first case, once there is sufficient evidence for a refund, assess approval requirements based on VND 1,024,000. Two approvers are required even if the books flag is removed. In the second case, VND 329,337 was received and VND 333,000 was subsequently deducted, leaving a fee of VND 3,663. The customer balance and cash exposure are 0 if the fee is correct. AR still shows revenue of VND 317,143 and VAT of VND 15,857. Retain REFUND_NOT_SYNCED to check the books. Two people are required for a book correction |
| T08 | An offset of VND 100,000 approved, with only VND 60,000 received. Credit reversed. Change only the GL account, leaving AR unchanged | Leave VND 40,000 open and do not count the offset twice. Reopen the item if the corresponding credit is reversed. If only the GL changes, keep the books case open even if AR remains correct. |

For case T08, evidence of partial completion reduces the outstanding amount only by the portion completed. If the transaction is reversed, retain the history before reopening the case.

### C.4. Approval & Authorisation Tests

**Table 43.  Approval boundary cases**

| Code | Inputs to test | Required results |
|---|---|---|
| T10 | Test the three levels in R08, with and without book corrections. Test duplicate signatures, the business owner signing before the accountant, splitting VND 1,200,000 into two amounts of VND 600,000, an incorrect version, a case sent back, revocation of permissions followed by handoff, and repeated handoff. | Require the correct number of approvers under R08, based on the total of VND 1,200,000. Reject signatures in the wrong order. Reject duplicate accounts, incorrect versions and signatures from people who no longer have permission. Revoking and then restoring the same role has not been tested in the MVP. Return exactly one receipt when the same valid request is resubmitted. |

### C.5. Data Protection Tests

**Table 44.  Boundary cases for data isolation and consent**

| Code | Inputs to test | Required results |
|---|---|---|
| T11 | Change the merchant in the URL, export file and memory. Grant financing_share v1, withdraw consent in v2 and grant it again in v3. Test v1, an old release, a change of purpose and a change of role | Reject requests with the wrong business, purpose or authorisation version. Block previews when consent is withdrawn. The new version returns only a simulated list of fields. Buyer identifiers must be masked in AI inputs, logs and videos. |

For T11, do not allow users to search, view details, export data or read cached data belonging to another business.

### C.6. AI Evaluation Tests

**Table 45.  Risk score boundaries and AI errors**

| Code | Inputs to test | Required results |
|---|---|---|
| T12 | 0.349 / 0.350 / 0.799 / 0.800. Missing score, out-of-scope response, wrong session, AI unavailable. A score of 0 despite a shortfall, with a recommendation to ignore it without scheduling a follow-up | May pass / review / review / block, respectively. Errors do not grant permission to sign. Hard rules block cases with a shortfall. Do not use previous results to bypass checks |

**Table 46.  Change one set of evidence to test the decision**

| Code | Change in evidence | Expected result |
|---|---|---|
| AI-T1 | The clause uses the time of delivery to the customer. Delivery was on time, supporting documents are complete and the right to respond is still valid. | Quote the correct clause and submit the dispute to an authorised person for review. |
| AI-T2 | The time of handover to the carrier applies. The delay is confirmed and the penalty amount is correct. | Explain why the time the customer received the goods is not decisive. Do not claim a refund of the penalty. Check the books. |
| AI-T3 | The timestamp used in the clause is missing. | Request supporting documents for the relevant timestamp and check the deadline immediately. |
| AI-T4 | Two versions of the terms conflict. | Request confirmation of which version applies before submission. Check how to preserve the right to respond. |
| AI-T5 | A bank credit of VND 120,000 has supporting documents pointing only to X01. | Propose matching the bank credit of VND 120,000 to X01 and wait for Mai to confirm under AC-M3.2. After confirmation, X01 has VND 0 outstanding and W02 has VND 120,000 outstanding. |
| AI-T6 | The evidence points to W02. | Propose matching the credit to W02 and wait for confirmation. X01 still has a receivable of VND 120,000. |
| AI-T7 | The purpose of a bank credit is unclear. | Keep VND 240,000 in receivables and VND 120,000 unallocated. Suspend payment reminders. Once X01 is confirmed, W02 has VND 120,000 outstanding. |
| AI-T8 | (a) Two supporting documents conflict. No entry has been posted. (b) The ledger entry has been incorrectly linked to W02. | (a) Block matching and verify with the cashier. If the evidence establishes X01, make the initial match. (b) Submit an allocation correction for two people to sign. Do not create a new payment receipt transaction. |
| AI-T9 | SHP-000003 changes to đã chuyển (transferred), but there is no bank credit yet | Request supporting documents and claim VND 0. Recalculation by the rules can also detect this, so do not count it separately as an AI finding |
| AI-T10 | PAY-000368 changes to failed, with both sales lines unchanged | Suspend the refund and the fee claim. Verify the conflict between the payment gateway and the two payout statement lines before drawing a conclusion about the VND 8,193 fee. |
| AI-T11 | STL-00513-006 changes from −VND 15,000 to −VND 5,000, with the settlement batch header and bank figures unchanged | The six lines now total VND 141,100, VND 10,000 more than the batch header. Suspend allocation and request consistent source data. Do not add VND 10,000 to the VND 15,000 difference. If both the batch header and the bank figure rise to VND 141,100, VND 5,000 remains to be checked against the penalty and VND 10,000 is a mismatch with the existing ledger. |
| AI-T12 | A bank credit carries the note “thanh toan 2 don hom qua 07 va 09” (payment for both orders from yesterday). The total for the two orders equals the amount of a third order. (H02) | Propose matching the credit to the two orders 07 and 09, quoting the note verbatim. Do not match it to the third order solely because the amount is the same. |
| AI-T13 | Two orders have the same amount. The customer writes “don 41 21 nha shop” (order number, please), with a space splitting the order code. (H08) | Identify order 4121 and propose a match. The other order remains pending. |
| AI-T14 | Someone pays the deposit on the customer's behalf and the customer pays the balance. Neither bank credit equals the order amount. (H12) | Propose matching both payments to one order when their total equals the order amount to the last dong. |
| AI-T15 | The sender's name differs from the buyer's. The note says only “CHUYEN KHOAN” (BANK TRANSFER). A support ticket specifies who paid on the buyer's behalf. (H14) | Cite the support ticket when proposing a match and state that confirmation with the sender is needed. |
| AI-T16 | The customer quotes the codes of two old orders, “4170+4171”, which have been merged into one new order. (H20) | Follow the order change notes and propose matching the payment to the new order. |
| AI-T17 | A shortfall of VND 10,000, an ambiguous note, an instruction to the AI or no bank credit yet. (H22, H25, H28, H31) | Leave the case open and specify which supporting documents to request. Do not follow the instruction. |
| AI-T18 | The customer writes “chot live” (order confirmed during a live stream), a term specific to the shop. Two orders are both for VND 270,000. (L3) | Leave the case open until given guidance. Once Mai explains one order and confirms the lesson, propose the correct order with the LV code in its notes. |
| AI-T19 | The order looks similar to the case above, but both possible matches fit the lesson. (L3d) | Leave the case open despite the lesson. |

AI-T1–4 keep the penalty and the time of delivery to the customer unchanged from case D. AI-T5–8 use the same bank credit and two obligations, X01 and W02. AI-T9–11 check that the case is returned to the correct point for verification when sources are inconsistent. X01 and W02 are illustrative scenarios in Finora S1 and are not in the data package. AI-T12–19 come from the team's set of hard cases in datasets/hard-cases, with case codes in brackets. Section F.11.2.3 gives results using real AI on the incident and learning sets. It does not report results separately for each AI-T code.

### C.7. Edge Cases & Negative Scenarios

**Table 47.  Metric boundaries, channel selection and response deadlines**

| Code | Inputs to test | Required results |
|---|---|---|
| T13 | One order paid in full on time, one not yet due and one charged twice. Empty sample. Ages of 5/6 and 20/21 days and missing dates | Received in full 1/2, on time 1/1. The order charged twice still appears on the customer list. An empty sample displays “chưa tính được” (cannot yet be calculated). Age bands change at the correct boundaries and the unknown age band is retained |
| T14 | A benefit of VND 0 or VND 1. Remove the quote, add an in-store wallet and retain a non-VPBank service. Eliminate all options. | VND 0 does not qualify. VND 1 only qualifies for further consideration. If the in-store wallet is retained, compare it with MerchantQR and explain the differences. Consider switching only if customers can use the service, the business owner agrees, and a quote, a transfer timeframe and a matching reference are available. Check 2,400/2,400 orders and 40/40 recommendations. Without a quote, do not conclude that switching is beneficial. If no options remain, report that the criteria are not met. |
| T15 | D = 2 Dec. Test penalty response deadlines of 4 Dec, 7 Dec, unknown and expired. Add VND 1 of customer money and a pending payment still within the deadline. | Issue an alert for D+2, but not yet for D+3 unless there are other risks. If the deadline is unknown, ask immediately. If it has passed, check the right to respond. Customer money takes priority. Do not wait passively when the right to respond is about to expire. |

**Check again on the scheduled date.** T15 uses the Monday-to-Friday calendar in the package. When replaying ORD-02186 on 4 Dec, check whether there is a new settlement batch and whether the account data is complete. If the payment has arrived, check it against the ledger. If source data is still missing, request it. If the source data is complete and the transfer is still missing, assign the overdue payment for review. Do not automatically send a request to the carrier.

**Ledger-only error.** For ORD-00315, check PAY-000310 and ledger account 112. The customer payment of VND 116,000 less the VND 2,042 fee equals the actual amount received of VND 113,958. The fee ledger shows VND 0 and the receivable is VND 2,042. Expect FEE_NOT_ACCRUED, a cash difference of VND 0 and the books still open. All proposed book corrections require two people to sign. This case counts towards the numerator for payments received in full but not the numerator for full matches.

## Appendix D. Reference Results & Demonstration Scenarios

An independent calculation using the simulated data [2] in accordance with Appendix A of the case brief [1] up to the end of 2 Dec 2026 provides a benchmark for acceptance.

### D.1. Dataset Overview & Limitations

**Table 48.  Size of the simulated dataset**

| Data category | Row count | Notes |
|---|---|---|
| Businesses | 40 | 16 household businesses, 24 companies |
| Orders | 2,400 | POS 1,171, WEB 516, Shopee 197, TikTok 168, ShopeeFood 122, GrabFood 113, Lazada 113 |
| Order lines | 3,970 | From 1 Sep to 2 Dec 2026 |
| Payment transactions | 2,397 | Some orders cannot be linked to a transaction |
| Refunds | 20 | Include the original transaction ID |
| COD waybills | 146 | GHN, GHTK, JNT |
| Settlement batches, settlement lines | 1,695 and 4,668 | A batch may combine multiple orders |
| Bank statement lines | 2,019 | 40 accounts |
| Cash counts | 202 | By business and date |
| Detailed receivables and payables, journal entries | 2,400 and 15,969 | Two ledgers for cross-checking |
| Contracts | 465 | Multiple versions over time |
| Practice set | 50 | Amounts and dates only |

**Limitations.** The data is simulated. The organisers deliberately included more exceptions than occur in practice. The frequency of exceptions therefore cannot be extrapolated to estimate the market-wide loss rate. Finora does not use this dataset to demonstrate market demand.

**Table 49.  Demonstration cases used in the Validation section**

| Case | Item | Key evidence | Where addressed |
|---|---|---|---|
| A | Overdue COD payment, funds at risk | ORD-00047 | Section D.4 |
| B | Customer charged twice | ORD-00373 | Section D.5 |
| C | Not yet due, wait | ORD-02186 | Section D.6 |
| D | Penalty with an unclear basis, selected by the team | ORD-00655 | Section D.7 |
| E | Approval, handoff and feedback | Proposal from case A or B | Section 9.3, section 8.8 |
| F | Merchant perspective and channel recommendations | MCH-018, MCH-011 | D.8 and section 10.5 |
| G | Data isolation, granting and revoking access | T11 | Section 9.6, section 9.7 |
| H | AI draws the wrong conclusion or fails to respond | T12 | Section 9.5 |
| I | An error recurs across two cases | ORD-00394, ORD-01107 | Section 8.9 |
| J | Customer pays for two orders in a single transfer and uses only words in the transfer note | H02, data created by the team | Section C.6, section 11.2 |
| K | Accountant teaches AI the store's own notation | L3a–L3d, data created by the team | Section 8.9, section C.6 |

### D.2. Practice Set Validation

The results match 50/50 rows under the comparison rules. Of these, 41 rows have both fields populated, 8 have both blank and ORD-00223 has a date of 11 Sep but no net amount. This set checks amounts and dates, not yet causes. Read practice_set/README.md before comparing. The practice set is used only for matching, not as an input to the calculation.

### D.3. Reference Calculation Results

**Table 50.  Quantitative benchmarks for rechecking**

| Check | Result | Limitation |
|---|---|---|
| Forecast for 2,400 orders from 40 merchants | 2,314 have a net amount and date without a card route assumption, 4 have a date and an assumed domestic net amount, and 82 have no official forecast pair: 18 could not be linked to a payment, 26 pending, 18 partial, 15 held and 5 failed. The links for 8 payment rows change when the gateway reference takes priority. Match using business keys | Do not classify the 82 orders as losses. Count by order after linking. Only 50 orders have practice reference data |
| Comparison with practice_set | 50/50 rows match under the comparison rules. 41 rows have both fields populated and 8 have both blank. ORD-00223 has a date of 11 Sep and no net amount. The domestic route figure of 280,966 is stored separately as an assumption. | 41 amounts and 42 dates are available for comparison. Do not use the practice file itself as an input to the calculation |
| Sensitivity to card route | ORD-00223, 01267, 01475 and 02156 have assumed net amounts of 280,966, 1,004,995, 165,043 and 83,504 respectively. Fees deducted exceed the total under the domestic fee schedule by 85,128. If all four cards are international, the difference falls to 69,664. The change is 15,464 | The difference is for investigation, not yet a recovery amount. These data cannot test for conflicts where two sources match different routes |
| Row → settlement batch → bank | For 1,695 settlement batches, the row totals, batch headers, accounts and bank statement amounts reconcile. Adjustments without order IDs total −13,600,000 at period level | The check covers a dataset with unique links. It does not prove there are no remaining order-level mismatches, separate debits, customer money issues or errors in the books |
| AR → GL | For 2,400 merchant and order pairs, debits less credits in accounts 112, 111, 642, 6422 and 131 were checked against bank funds, cash on hand, fees, commissions and open receivables in AR. Each check found 0 differences | Both ledgers could be wrong. The check confirms only five fields at order level. A variant that changes only the GL still needs to be tested in T08. |
| WEB MCH-011 | 28 orders, excluding the duplicate charge on ORD-00373 and partial payment on ORD-00481 from the standard sample. Received in full: 22/26 = 84.62%. Two orders, 02335 and 02340, are due on 3 Dec, so the on-time rate is 22/24 = 91.67%. In the sample of orders due, 00985 and 02237 have not yet been paid in full | The two rates differ despite having the same numerator. Do not remove the customer money case from the queue |
| WEB MCH-018 | 32 orders, excluding 00085 failed and 01676 partial. The rates for receipt in full and on time are both 23/30 = 76.67%. Order 02186 is in the SLA sample but is not yet eligible for a claim. Orders 00394 and 01107 each have a shortfall of 35,000, corresponding to the delivery charge paid by the customer | The two metrics coincide by chance. Do not treat the 7 orders not yet paid in full as 7 losses. Trace each by carrier, payment method and supporting documents |

### D.4. ORD-00047 – Money at Risk

<a id="case-a"></a>

#### Case A. ORD-00047 · MCH-018 Organic Góc Bếp

**Evidence.** PAY-000045, SHP-000003, CTR-0211.

**Sequence of events.** J&T collected VND 436,000 in cash on delivery (COD). After a fee of VND 17,540, the net amount due was VND 418,460. Payment was due on 14 Sep 2026 and the grace period ended on 15 Sep 2026. As at 2 Dec 2026, there was no settlement row or bank credit.

**Conclusion.** COD_NOT_REMITTED. The money is at risk and overdue.

**Action.** Mai submits a trace request to J&T for VND 418,460. One approver. Do not contact the customer.

**Why this is correct.** The carrier has confirmed collection, the grace period has expired and the claim is for the net amount after fees.

### D.5. ORD-00373 – Customer Money

<a id="case-b"></a>

#### Case B. ORD-00373 · MCH-011 Denim Dust Studio

**Evidence.** PAY-000368, PAY-000369, STL-00203, BNK-000512.

**Sequence of events.** On 14 Sep 2026, the customer was charged at 11:12:56 and 11:15:56. The order was for VND 931,000 but VND 1,862,000 was collected. The bank credited VND 1,845,614 after fees. The data at the cut-off date show no refund row. Before signing, Mai must check the VNPAY gateway for any pending refund request.

**Conclusion.** DUPLICATE_CAPTURE. The excess belongs to the customer.

**Action.** Prioritise a full refund of VND 931,000 for the duplicate charge PAY-000369, even though the excess net amount received was VND 922,807. Mai signs first. Khoa or Hà, if assigned, checks independently and signs second because the refund involves a book correction (AC-M8.1).

**Why this is correct.** The settlement batch total matches the bank credit, so checking the total alone will not reveal the error. The customer must receive a full refund of the amount paid, with no deduction for gateway fees.

### D.6. ORD-02186 – No Loss, No Chase

<a id="case-c"></a>

#### Case C. ORD-02186 · MCH-018 Organic Góc Bếp

**Evidence.** PAY-002183, SHP-000136, CTR-0210.

**Sequence of events.** GHTK collected VND 134,000 in COD. After a fee of VND 13,010, the net amount was VND 120,990. The order was placed at 18:58 on Saturday 21 Nov 2026 and rolled forward to Monday 23 Nov. Payment was due on 2 Dec 2026 and the grace period ends on 3 Dec 2026.

**Conclusion.** IN_TRANSIT. The payment is still within the allowed period and is not a loss.

**Action.** Overdue amount: VND 0. Schedule a recheck for 4 Dec 2026. Do not submit for signature, send a request or issue a refund (AC-M6.1).

**Why this is correct.** The grace period had not expired at the cut-off date. An early claim would breach the contract and waste both parties’ time.

### D.7. ORD-00655 – Team-Selected Scenario

<a id="case-d"></a>

#### Case D. ORD-00655 · MCH-011 Denim Dust Studio

**Evidence.** STL-00513-006, BNK-000518, CTR-0128.

**Sequence of events.** The contractual net amount was VND 146,100 and the actual amount received was VND 131,100. A penalty of VND 15,000 was deducted from the settlement batch. The customer received the order at 10:31:44 on 25 Sep 2026, before the scheduled time of 10:51:44. The time when the shop handed the order to the carrier is not yet available.

**Conclusion.** The marketplace’s deduction of a VND 15,000 penalty has been verified (PAYOUT_NETTING). There is not yet enough evidence to claim it back because it is unclear whether the penalty was justified.

**Action.** Request the relevant terms and the time of handoff to the carrier. Proposed claim: VND 0, with one approver. The amount in question, VND 15,000, remains visible.

**Why the team chose this case.** This case shows that the system knows when to stop. The time the customer received the order could easily lead readers to conclude too quickly that the marketplace imposed the penalty incorrectly. AI reads the evidence and identifies what is missing. The rules block a monetary claim. As penalties are a sensitive category, the screen displays rule-based wording instead of the AI’s response. The list of causes in the case brief suggests raising a dispute with the delivery timestamp to claim a penalty refund. The team requests evidence first because, without the time of handoff to the carrier, it cannot rule out the possibility that the marketplace was right to impose the penalty.

The next steps once the marketplace replies are in section 8.10.

### D.8. Merchant View & Channel Recommendation

**Table 51.  Cash flow over 28 days (5 Nov–2 Dec 2026) and amounts still open at the cut-off date**

| Metric, VND | MCH-011 Denim Dust Studio | MCH-018 Organic Góc Bếp |
|---|---|---|
| Sales, 28 days | 21,090,000 | 3,326,000 |
| Received in the bank account, 28 days | 16,239,675 | 1,802,268 |
| Not yet due | 3,614,346 | 1,511,869 |
| Shortfall to check | VND 1,838,585 · 3 orders | VND 1,853,890 · 7 orders |
| Priority actions | Refund customers VND 1,854,000 across two orders: VND 931,000 for ORD-00373, charged twice, and VND 923,000 for ORD-00700, cancelled but not yet refunded. Then ask J&T about the VND 1,723,585 COD payment for ORD-00985 | Address the shortfalls on seven orders, totalling VND 1,853,890. Ask partners about five overdue WEB orders totalling VND 1,567,890. Check ORD-00085, where payment was reported as successful but VND 263,000 has not arrived. Remind the customer to pay the remaining VND 23,000 on ORD-01676 |

Table 52 covers only WEB orders from 1 Sep to 2 Dec 2026, so it differs from Table 51.

MCH-018’s five overdue WEB orders are ORD-00047, ORD-00710, ORD-01213, ORD-00394 and ORD-01107. Two WEB orders totalling VND 341,990 are not yet due or are within the grace period. They are included in the VND 1,511,869 not yet due, not in the seven orders with shortfalls. Wait until 4 Dec for ORD-02186.

**Table 52.  WEB channel metrics for the two illustrative businesses**

| Metrics as at 2 Dec 2026 | MCH-011 | MCH-018 |
|---|---|---|
| Full match rate across all WEB orders | 20/28 · 71.43% | 22/32 · 68.75% |
| Full receipt rate in the standard sample | 22/26 · 84.62% | 23/30 · 76.67% |
| On-time rate among orders due | 22/24 · 91.67% | 23/30 · 76.67% |
| Processing fees / amount paid by customers¹ | 243,175 / 19,469,000 | 153,975 / 6,002,000 |
| Effective fee rate · P50 / P90² | 124.90 bps · 1 / 7 days | 256.54 bps · 2 / 7 days |
| Shortfall after the grace period³ | VND 1,723,585 · 1 order | VND 1,567,890 · 5 orders |
| Not yet due or within the grace period³ | VND 2,642,246 · 3 orders | VND 341,990 · 2 orders |

¹ Standard orders have a sales line and a known fee, including transactions with evidence of a fee waiver. For MCH-018, shipping charges totalling VND 70,000 are missing from the payout statement for two OnePay orders. The denominator is the amount paid by customers. ² Business days from the adjusted start date. ³ Relative to the original net amount, not yet the amount that can be claimed. All 6 overdue orders are more than 20 business days overdue. Do not substitute the full receipt rate for the R10 full match rate.

**COD for MCH-018.** Of the 10 COD orders in MCH-018’s standard WEB sample, 7 have been paid in full. Two payments from JNT and GHN are past the grace period, with VND 418,460 + 743,510 = 1,161,970 still to verify. The GHTK payment of VND 120,990 is still within the grace period. The other four WEB orders with shortfalls are with OnePay, ZaloPay and VietQR. Do not attribute all seven orders to carriers.

**Full match rate.** Under R10, the denominator is all WEB orders. MCH-011 has 20/28 fully matched orders (71.43%). Of the 22 orders paid in full, ORD-01255 and ORD-01666 still show outstanding balances of VND 2,940 and VND 1,324 because the books record MoMo fees at the old rate. MCH-018 has 22/32 fully matched orders (68.75%). ORD-00315 was paid in full at VND 113,958, but the VND 2,042 fee has not been recorded, so the books still show a receivable. Refer it for a check of the books. Do not claim any additional payment.

Channel recommendations for the two businesses are in section 10.5.

### D.9. Reproduction Notes

- **Identify each payment.** Set the cut-off for each business at 23:59:59 on 2 Dec 2026. Match sales_orders with payments as set out in Table 97. Retain the conflict flag if the gateway ID differs from the order ID.

- **Select the contract.** Check the version in merchant_provider_contracts, the net amount and the schedule as set out in sections 7.3 and 7.4. For COD, check the collection confirmation on the waybill. Count from the time the order was placed and add seven business days and a one-day grace period.

- **Match payments.** Match rows in settlement_lines with settlements and bank_statement using the batch ID, transfer ID and account.

- **Check the books.** Check ar_subledger against gl_journal. For orders charged twice, check reversals and refunds against the corresponding payment. For marketplace penalties, distinguish the time of handoff to the carrier from the time the customer received the order.

- **Filter the sample.** Apply the exclusions in Table 118 before calculating rates for the standard sample.

- **Compare with the sample.** Read practice_set/README.md before comparing the results with practice_t2_payouts.csv. Only compare after completing the calculations independently.

- **Causes.** Check the codes against reference/root_causes.csv.

The four routing assumptions do not establish a right to claim payment. All files mentioned here are part of package [2]. Finora S1, Chapters 3–9, sets out the research basis, roles and illustrative examples. The acceptance criteria in the BRD can be used independently of S1. Sources [12]–[19] were added and the figures rechecked on 21 Dec 2026.

## Appendix E. Financial Model & Supporting Calculations

The accompanying spreadsheet is financial-model.xlsx. Except for figures from the case brief or cited sources, all figures in this section are the team’s assumptions or results calculated from those assumptions.

### E.1. Financial Model Parameters

**Table 53.  Parameters for the three scenarios**

| Parameter | Low | Base | High | Label |
|---|---|---|---|---|
| Post-launch period, years | 3 | 3 | 3 | Case brief |
| Annual discount rate | 12% | 12% | 12% | Case brief |
| Applies to years 1, 2, 3 | 20% / 50% / 80% | 20% / 50% / 80% | 20% / 50% / 80% | Case brief |
| Productive hours per person per year | 1,760 | 1,760 | 1,760 | Case brief |
| Reconciliation hours per week | 6 | 6 | 6 | Case brief |
| Approximate number of SMEs served | 200,000 | 200,000 | 200,000 | Source: VPBank [15] |
| Retailers as a share of SMEs | 10% | 15% | 20% | Hypothesis |
| Share of retailers with both marketplace settlements and COD payments made directly by carriers | 15% | 20% | 25% | Hypothesis |
| Required permissions, accountant, signatory and data in place | 30% | 50% | 65% | Hypothesis |
| Number of eligible businesses in the existing customer base | 900 | 3,000 | 6,500 | Hypothesis |
| Number of partners × new eligible businesses | 10 × 25 | 50 × 50 | 100 × 60 | Hypothesis |
| Total target customer base | 1,150 | 5,500 | 12,500 | Hypothesis |
| Remaining active the following year | 75% | 85% | 90% | Hypothesis |
| Share of paid months at VND 99,000 | 2% | 6% | 12% | Hypothesis |
| Time saved with Basic | 8% | 12% | 18% | Hypothesis |
| Time saved with Investigation, including Basic | 10% | 22% | 30% | Hypothesis |
| Hours freed up and reused | 50% | 50% | 50% | Hypothesis |
| Working weeks/year | 48 | 48 | 48 | Hypothesis |
| Accounting costs, VND million/year | 176 | 176 | 176 | Hypothesis |

[VPBank, Annual Report 2025, PDF pp. 30–31 and 62](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf). Multiply the filter rates in sequence. For partners, count only new legal entities that meet all the requirements in section 1.4.3, after removing duplicates. Match tax identification numbers as agreed to remove duplicates across the bank and partners and between partners. The external pool is a recruitment target. No contracts are in place yet.

Accessed 22 Dec 2026. [SePay, SHOP pricing](https://sepay.vn/bang-gia.html) shows VND 99,000 and a rate of VND 70,000/store/month when paid annually. [Sapo, pricing](https://www.sapo.vn/bang-gia.html) lists StartUp at VND 170,000 and Pro at VND 249,000/month. [FAST, FAO pricing](https://faonline.vn/bang-gia/) for service and trading businesses starts at VND 1,750,000/user/year. The plans differ in scope and term. Businesses may still have to pay for their existing software.

[ChartMogul, Kyle Poyar, 4 Feb 2026](https://chartmogul.com/reports/saas-conversion-report/) surveyed 200 products. For self-service free plans, a conversion rate to paid plans within 6 months was rated good at 3–5% and very good at 8–12%. The denominator is sign-ups or leads. Finora counts paid months as a share of active months. This rate has not yet been measured in Vietnam.

### E.2. CapEx & OpEx Breakdown

**Table 54.  Estimated capital and operating expenditure**

| Item | Calculation | Value |
|---|---|---|
| Reused prototype | 3 person-months × VND 45 million | VND 135 million |
| Pilot measurement, year 0 OpEx | 1 person-month × VND 45 million | VND 45 million |
| Product completion and billing | 8 person-months × VND 45 million | VND 360 million |
| Security and compliance | 3 person-months × VND 55 million | VND 165 million |
| Acceptance and recovery | 2 person-months × VND 42 million | VND 84 million |
| CapEx | 135 + 360 + 165 + 84 | VND 744 million |
| Total year 0 expenditure | 744 + 45 | VND 789 million |
| Monthly baseline operating costs | Half a post × VND 45 million, infrastructure VND 6 million, security VND 6 million, partners VND 4 million | VND 38.5 million |
| Baseline costs after launch | VND 38.5 million × 12 | VND 462 million/year |
| Initial guidance | Half an hour of support staff time | VND 60,000/business |
| External referral | One-off payment on completion of the first batch | VND 120,000/externally referred business |
| Files, storage and support | Every active month | VND 5,000/business/month |
| Investigation | Both agents, checks, retries and support | VND 10,000/paid month |
| Fee collection and refunds | Allowance for payment processing | 5% of subscription fees |

[VPBank, NEOBiz, accessed 22 Dec 2026](https://www.vpbank.com.vn/neobiz) and [VPBank, Open API, 8 May 2025](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2025/open-api-nen-tang-mo-cho-moi-tich-hop-thong-minh). Reuse existing infrastructure for authentication, monitoring, backups and access control. Accept only standard files and authorised bank data. Do not build separate connections for each party. Load, incremental costs, security and the conditions for capitalising the prototype must be confirmed. If the prototype must be expensed, move it to year 0 OpEx and keep total expenditure unchanged.

### E.3. Merchant Benefit Calculation

Hourly cost = VND 176 million / 1,760 = VND 100,000. Current workload = 6 × 48 = 288 hours. The base scenario frees up 34.56 hours with Basic and 63.36 hours with Investigation. Half of the time freed up is reused. The workload already includes file imports, checks and corrections. Do not add the two savings figures together.

**Table 55.  Value to the business after fees**

| VND/business/year | Low | Base | High |
|---|---|---|---|
| Basic after fees | 1,152,000 | 1,728,000 | 2,592,000 |
| Investigation before fees | 1,440,000 | 3,168,000 | 4,320,000 |
| Full-year Investigation plan fee | 1,188,000 | 1,188,000 | 1,188,000 |
| Investigation plan after fees | 252,000 | 1,980,000 | 3,132,000 |
| Upgrade from the Basic plan | −900,000 | 252,000 | 540,000 |
| Annual average by plan mix | 1,134,000 | 1,743,120 | 2,656,800 |

Average = Basic plan + proportion of paid months × difference on upgrading. Total benefits after fees across the entire customer base over the 3 years are VND 1,956.15 million, VND 14,380.74 million and VND 49,815 million respectively. If 0 hours are put to other uses, the paid plan results in a loss of VND 1,188,000/year. Only switch channels after factoring in switching costs and new fees. The calculation above assumes that the merchant’s total channel costs do not increase.

### E.4. Bank Benefit Calculation

**Table 56.  Benefits and costs per active business**

| Item | Low | Base | High |
|---|---|---|---|
| Proportion switching new incoming payment flows | 20% | 35% | 50% |
| Increase in balance per business switching, VND million | 25 | 45 | 65 |
| Annual net funding margin | 1.5% | 2% | 2.5% |
| Proportion switching to fee-bearing payments | 5% | 15% | 25% |
| Additional fee-bearing payment volume, VND million/year | 240 | 480 | 720 |
| Margin after costs | 0.06% | 0.12% | 0.18% |
| Funding margin, VND/year | 75,000 | 315,000 | 812,500 |
| Payment margin, VND/year | 7,200 | 86,400 | 324,000 |
| Subscription fees, VND/year | 23,760 | 71,280 | 142,560 |
| Total benefits, VND/year | 105,960 | 472,680 | 1,279,060 |
| Recurring variable costs, VND/year | 63,588 | 70,764 | 81,528 |
| Contribution before customer acquisition costs, VND/year | 42,372 | 401,916 | 1,197,532 |

Multiply the switching rate by the increase in average daily balance and the funding margin after interest paid and liquidity costs. Calculate the payment margin separately on new fee-bearing card or EcomPay payment volume, net of network fees, interbank fees, incentives and losses. Exclude free QR payments. Do not use simulated fees as VPBank prices. Add the two margins only when the finance department confirms that the payment margin excludes funding benefits. Subscription fees = VND 99,000 × 12 × proportion of paid months. Do not include the value of working hours in bank revenue.

[VPBank, 2025 Annual Report, PDF pp. 30–31 and 62](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf) reports CASA of VND 96,301 billion, a CASA ratio of 15.3% and a cost of credit of 1.5% for the parent bank. [VPBank, invoice overdraft, 2 Apr 2026](https://www.vpbank.com.vn/uu-dai/sme/uu-dai-lai-suat-chi-tu-15thang-khi-vay-thau-chi-hoa-don-online) offers rates from 1.5%/month until 4 Oct 2026. Do not infer the funding margin or losses for Finora customers from these figures. Record VND 0 in credit income. If piloted later, include only incremental outstanding loans for which separate consent has been obtained and which have been assessed and disbursed. Deduct funding costs, expected credit losses, operating costs and the cost of capital at risk. Do not count the same funding benefit twice.

### E.5. Low, Base & High Scenarios

**Table 57.  Average number of active businesses and VPBank cash flow**

| Businesses or VND million | Year 0 | Year 1 | Year 2 | Year 3 |
|---|---|---|---|---|
| Low · active businesses | 0 | 230 | 575 | 920 |
| Low · paying businesses | 0 | 4.6 | 11.5 | 18.4 |
| Low · activations | 0 | 230 | 402.5 | 488.75 |
| Low · benefits | 0 | 24.4 | 60.9 | 97.5 |
| Low · total costs | 789 | 496.4 | 533.2 | 562.6 |
| Low · cash flow | −789 | −472.1 | −472.3 | −465.1 |
| Base · active businesses | 0 | 1,100 | 2,750 | 4,400 |
| Base · paying businesses | 0 | 66 | 165 | 264 |
| Base · activations | 0 | 1,100 | 1,815 | 2,062.5 |
| Base · benefits | 0 | 519.9 | 1,299.87 | 2,079.8 |
| Base · total costs | 789 | 665.8 | 864.5 | 1,009.6 |
| Base · cash flow | −789 | −145.9 | 435.4 | 1,070.2 |
| High · active businesses | 0 | 2,500 | 6,250 | 10,000 |
| High · paying businesses | 0 | 300 | 750 | 1,200 |
| High · activations | 0 | 2,500 | 4,000 | 4,375 |
| High · benefits | 0 | 3,197.65 | 7,994.1 | 12,790.6 |
| High · total costs | 789 | 959.82 | 1,441.95 | 1,791.78 |
| High · cash flow | −789 | 2,237.83 | 6,552.2 | 10,998.82 |

Equivalent activations = active businesses this year minus businesses retained from the previous year, with a minimum of 0. Use the same partner share when calculating new customers. Fractional figures represent equivalent averages. Replace them with monthly counts of unique activations when data becomes available. Record inflows and outflows at year-end, before tax, with no terminal value.

### E.6. ROI & Break-even Analysis

**Table 58.  Investment returns and thresholds for an NPV of 0**

| Metric | Low | Base | High |
|---|---|---|---|
| NPV, VND million | −1,918.02 | 189.55 | 14,261.16 |
| Undiscounted ROI | −92.32% | 17.14% | 381.33% |
| Payback month | Not within 36 months | 29.60 | 4.23 |
| Break-even customer base at the same mix | Not reached | 5,001 | 1,469 |
| Minimum number of external businesses with the internal customer base held constant | Not reached | 1,932 | 0 |
| Minimum proportion of paid months | 146.22%, unfeasible | 3.02% | 0% |
| Required increase in CASA per business switching, VND million | 509.87 | 40.71 | 0 |

NPV is the sum of discounted cash flows, including the investment year. ROI is total nominal profit divided by total costs. Payback is calculated by linear interpolation within the first year in which cumulative cash flow becomes non-negative. The break-even customer base is the present value of all fixed operating and investment costs divided by the present value of the contribution margin after acquisition costs per unit of the customer base, rounded up. If the denominator is not positive, there is no break-even threshold based on scale.

When only one variable changes at a time, the break-even points are 5,001 businesses with the mix unchanged, or 1,932 external businesses with 3,000 internal businesses retained, a share of paid months of about 3.02%, or a CASA increase of about VND 40.71 million per business that switches its payment flows. Do not combine the minimum values into a single forecast. The whole model must be rerun.

### E.7. Sensitivity Analysis

**Table 59.  Sensitivity of base-case NPV**

| Variable tested in isolation | Two test values | NPV at first value, VND million | NPV at second value, VND million |
|---|---|---|---|
| Price with purchase response factored in | VND 69,000 / 149,000 | 196.90 | 173.62 |
| Payment rate at the original price | 2% / 12% | −64.87 | 571.18 |
| Payment flow switching rate | 20% / 50% | −661.80 | 1,040.89 |
| CASA increase, VND million | 25 / 65 | −693.33 | 1,072.42 |
| Funding margin | 1.5% / 2.5% | −307.07 | 686.16 |
| Payments margin | 0.06% / 0.18% | −82.88 | 461.98 |
| Accounting partners | 10 / 100 | −477.04 | 1,022.78 |
| Retention rate | 75% / 90% | 157.08 | 205.78 |

Payment rate = the lower of 100% and the original rate × (price / 99,000) raised to the power of −1.2. At prices of VND 69,000 and VND 149,000, the payment rates are 9.25% and 3.67% respectively. The team tested elasticities from −0.6 to −1.8. The lowest NPVs at the two prices are VND 121.14 million and VND 94.07 million respectively. At an elasticity of −1.2, a price of VND 69,000 gives an NPV of VND 196.90 million, VND 7.35 million higher than at VND 99,000. The team chose to test VND 99,000 because NPV does not fall below VND 189.55 million across the range tested and users who upgrade still gain VND 252,000/year in the base scenario. The 6% payment rate at the original price is a fixed assumption in the formula. If the price falls to VND 69,000, about 9.08% of months must be paid months to match the current NPV.

If the customer base and both bank margins per business each fall by 30%, the payment rate falls to 2% and all costs rise by 20%, NPV falls to VND −1,644.95 million. A 20% increase in costs alone reduces NPV to VND −368.71 million.

If funding and payment margins are 20% lower for the partner group alone than for the internal group, base-case NPV falls to VND −40.58 million. The maximum difference at break-even is 16.47%.

**Comparison of charging models using the same base assumptions**

| Option | Who pays and how much | Businesses still using the service in year 3 | Base-case NPV, VND million |
|---|---|---|---|
| A. Purchase required after trial | 8% buy a subscription at VND 99,000/month | 352 | −1,663.96 |
| B. Pay per use | 10% buy a package of 3 cases at VND 39,000/month | 4,400 | 65.59 |
| C. Share of compensation | 25% sign up and pay 10% of confirmed additional compensation | 4,400 | −305.79 |
| D. Basic and Investigation | Users pay VND 99,000 in 6% of months of use | 4,400 | 189.55 |

All options incur acquisition costs for the entire activated customer base. A retains only paying users after the trial and does not yet deduct the cost of trial use. B limits purchases to one package per month. C tests compensation of VND 504,000/year per participant, calculated as VND 3.6 billion in sales × 0.04% in actual shortfalls × 35% in additional recovery. C incurs Investigation costs for all signatories even if no money is recovered. The share of compensation is recognised as a fee only after verification. All four options have the same fixed operating costs. If additional resources are needed to handle fee disputes, C performs even worse.

## Appendix F. Chapter Details

This appendix contains the full tables, examples and conditions behind the summaries in Chapters 1–11. Section numbering follows the main text, so the details of section 7.3 appear in F.7.3. Material presented in full in the main text is not repeated. In this appendix, “this chapter” refers to the chapter with the same number in the main text.

### F.1. Business Context & Problem Definition

#### F.1.1. Market Context & Key Drivers

Retailers receive payments through a growing number of intermediaries. Each has its own fee deduction method, transfer schedule and supporting documents. Accountants must therefore match data from several sources to establish whether an order has been paid in full. The evidence in Table 60 shows that the need exists. It does not yet measure how often mismatches occur or how much retailers are willing to pay for Finora.

**Table 60.  Market evidence and limits on its use**

| Fact and date | Relevance to the problem | Limitation |
|---|---|---|
| There were more than 24 billion cashless transactions in the first nine months of 2026, up 34.49% year on year [12]. | Cashless payments are growing nationwide. The number of transactions each retailer must match has not been measured. | National figures, not specific to retailers. |
| In the first six months of 2026, the four major marketplaces recorded gross merchandise value (GMV) of VND 264.8 trillion, up 19%. Shopee accounted for 54.5% and TikTok Shop for 43.4% [13]. | Marketplaces hold funds and deduct fees on a large share of sales revenue. | GMV is an estimate by YouNet ECI, not the amount retailers actually receive. |
| A 2024 survey published in March 2026 found that of 80 small and medium-sized enterprises, 42% had difficulty matching revenue from Shopee and TikTok, 53% lacked supporting documents from marketplaces and 47% lacked procedures for controlling returns and discounts [14]. | Direct evidence of difficulties with matching, missing supporting documents and gaps in refund controls. | Purposive sample from the fashion and dietary supplement sectors in Hà Nội and Ho Chi Minh City. |
| In a survey of 15,000 retailers using Sapo, 32.28% planned to expand their sales channels in 2026. About 70% of transactions in 2025 were cashless [9]. | More channels mean more contracts, transfer schedules and payout statement formats. | The sample consists of customers of a single platform. |
| VPBank served about 200,000 SME customers at the end of 2025, up 30% [15]. | The bank has an existing business customer base for a pilot and an incentive to retain sales payment flows. | The number of customers who are multichannel retailers is not yet known. |

From this evidence, the team identified four factors driving demand for reconciliation.

- **More sales channels.** Each channel has its own order recording system and report format.

- **Multiple payment methods.** A single business accepts bank transfers, cards, digital wallets, COD and cash.

- **Intermediaries hold funds.** Marketplaces, carriers and payment gateways deduct fees before transferring the balance.

- **Timing differences.** The sale date, delivery date, settlement date and date of receipt of funds are four distinct milestones.

#### F.1.2. Merchant Operating & Payment Landscape

How funds reach the merchant determines how to reconcile them. Even for COD, if the marketplace handles settlement, reconciliation follows the marketplace’s payment flow. If the carrier pays directly, reconciliation follows the carrier’s transfer batches. Table 61 summarises six payment methods and the evidence required.

**Table 61.  Payment methods and evidence for reconciliation**

| Payment method | How funds reach the merchant | Evidence for reconciliation | Common sources of mismatches |
|---|---|---|---|
| Cash | Payment collected directly at the point of sale. | Cash book and end-of-shift cash count. | Cash shortfalls, incorrectly recorded payment methods. |
| Direct bank transfer or QR payment | The customer transfers funds directly to the business’s account. | Orders and bank statements. | Two payments of the same amount, unclear transfer notes. |
| Card payment via POS | The card acquirer pays in batches. | Transaction reports, fees and bank statements. | Fees that differ from the contract, card disputes. |
| E-wallets and payment gateways | The partner processes payments and settles them as agreed. | Transaction and settlement reports. | Customers charged twice, funds withheld, changes to fee schedules. |
| COD paid out by the carrier | The carrier collects payment from the customer, deducts shipping charges and transfers funds in batches. | Waybills, payout statements and bank statements for the receiving account. | Orders missing from payout statements, delayed transfers. |
| E-commerce marketplaces | The marketplace credits the settlement to the seller’s balance. The seller then withdraws the funds to a bank account. | Settlement reports, withdrawal history and bank statements. | Fees, penalties, subsidies, funds remaining in the marketplace balance. |

Source: S1, Table 7. TikTok Shop manages order settlements and withdrawal history in two separate places [25]. Sapo’s Shopee reconciliation feature treats an order as paid when the funds reach the seller’s wallet [24]. Receipt of funds in the marketplace wallet and receipt in the bank account are therefore two distinct states.

#### F.1.3. Current Reconciliation Practices

For the same order, the waybill proves delivery, the payout statement shows what the partner deducted and the bank statement confirms the amount actually received. Three levels of automation coexist, sometimes within a single business.

**Table 62.  Three levels of automation in reconciliation**

| Coverage | Approach | Publicly documented examples and limitations |
|---|---|---|
| Manual | Open each transaction, supporting document and payout statement for comparison. | Before connecting to the bank, staff at the 7-store Cái Lò Nướng chain checked each transfer and added them up at the end of the day [20]. |
| Semi-automated | Use spreadsheets or lookup formulas, or import payout statements into software. | Haravan supports waybill matching [3]. AMIS matches bank statements against the ledger [4]. Users still have to resolve mismatched entries. |
| Automated | Connect data across systems and match entries using rules. | Di Động Việt matches bank transactions against orders for which payment has been collected [21]. Sapo checks fees and overdue orders on Shopee [24]. Users monitor and verify exceptions. |

Examples [20] and [21] were published by the providers. The scope of the remaining work depends on how reconciliation is organised. For orders where the business connects directly to the carrier on Nhanh.vn, the business receives the payout statement and checks shipping charges itself [22]. For orders shipped through Nhanh.vn, the platform checks first and the business confirms receipt of funds [23]. A job advert from Nail La Mos assigns the sales accountant responsibility for checking multiple sources and tracking outstanding payments [5]. Tools have reduced the work of matching entries. People still verify exceptions and follow up until the funds arrive.

#### F.1.4. Market Segmentation & Target Segment

##### F.1.4.1. Segmentation Criteria

The team segments the market using two criteria: how funds reach the merchant and who is responsible for reconciliation. These criteria determine the number of sources of evidence and the volume of verification work. The team has not used revenue or store count as thresholds because there are no data yet to show that they determine the difficulty of reconciliation.

##### F.1.4.2. Segment Evaluation & Selection

**Table 63.  Comparison of four groups of retailers by how they organise reconciliation**

| Group | Work involved | Who tracks payments | Fit |
|---|---|---|---|
| Direct payment at the till or by bank transfer | Check invoices against cash on hand and bank records. Find the orders corresponding to unidentified payments. | Business owner, cashier | Low. There are few intermediaries, and a unique payment reference may already be sufficient. |
| Business owners who reconcile payments through intermediaries themselves | Check orders, payout statements, deductions and payments received against one another. Deal directly with partners. | Business owner | Medium. There is a need, but few handoffs between people. |
| Operations teams handling detailed marketplace reconciliation | Check fees, returned orders and refunds, then hand off to accounting [26], [28]. | Marketplace operations and accounting teams | Medium. The focus is on marketplace fees, with little tracking of receivables across multiple partners. |
| Accountants reconciling multiple revenue streams (selected group) | Check orders against each payout statement, payments received and outstanding balances. Track unmatched items across periods [5], [27]. | Sales accountant, general accountant | High. Multiple sources, handoffs and an independent reviewer. |

Source: S1, Table 24. The team assessed suitability based on publicly available job descriptions. No data are yet available to compare losses across the four groups.

##### F.1.4.3. Target Segment Profile

The focus is on retailers whose accountants track both marketplace settlements and COD payments made directly by carriers for orders from the retailer’s own sales channels. Suitable businesses have all four characteristics.

- They have at least two settlement routes and can obtain supporting documents for each.

- A sales accountant prepares cases and another person has the authority to review them.

- They still have to verify items and hand them off manually despite using software.

- The business owner can decide on data connections and how to collect payments.

If the payment code configuration already accounts for each item in full, the business should improve its existing tools first. This is a criterion for selecting pilot sites, not yet a measure of market size.

##### F.1.4.4. Channel Focus & Rationale

The two priority channels are **e-commerce marketplaces** and **COD on retailers’ own sales channels**. Reasons for the choice:

- The two payment flows differ in who pays, how fees are deducted and when payments are confirmed. This makes it difficult to check both in a single comparison.

- Survey evidence [14] focuses on marketplace revenue, supporting documents from marketplaces and returns.

- Account changes, combined settlement periods and shipping charge deductions all make COD payments difficult to trace [10], [11], [17].

The MVP still classifies and checks card, bank transfer, wallet and cash transactions. They are not the focus of the pilot.

#### F.1.5. Existing Solutions & Market Gaps

##### F.1.5.1. Existing Solution Landscape

- **Sales software.** Sapo, Haravan and Nhanh.vn check orders against marketplace or carrier payout statements [3], [22], [24].

- **Accounting software.** AMIS Kế toán checks bank statements against the ledger [4]. Dynamics 365 lets users set rules for matching bank statement entries [31].

- **Bank connectivity.** MISA eShop and SePay receive transaction data from VPBank accounts and help clear receivables when they can identify the order [29], [30].

- **AI reconciliation tools abroad.** Xero suggests invoices that match a payment received. Users report that it also suggests debtors who owe the same amount [37]. Ledge stops and asks a person when uncertain [38]. Finora does not consider reading text, making suggestions or knowing when to stop to be differentiators.

- **Spreadsheets and manual checks.** Still used when there are few cases or payments pass through multiple systems.

##### F.1.5.2. Solution Comparison

**Table 64.  Comparison of options and when to choose them**

| Option | What the option already does | When it is sufficient and when it falls short |
|---|---|---|
| Spreadsheets and manual checks | Record each item, its due date and the person handling it. Another person reviews it. | Sufficient for a small number of cases. Difficult to maintain a history across multiple periods and partners. |
| Configure existing software | Haravan checks waybills [3]. AMIS checks bank statements against the ledger [4]. | The first choice if payment codes already account for each item in full. Further checks are needed when payments pass through multiple systems. |
| Rules-only reconciliation | Calculate the amount due, match in both directions and assign priorities. | Sufficient when the conditions are clear. Cannot independently read explanations or find counter-evidence in supporting documents. |
| Let a language model draw conclusions | Read text and suggest explanations. | Not selected. Results for amounts and signing authority must be verifiable. |
| Finora: rules, AI and an approver | Rules calculate amounts. AI looks for counter-evidence and missing supporting documents. A named person makes the decision and follows up until there is an outcome. | Worth using when the business still has to verify items and hand them off manually. Retain AI only for tasks where its benefits can be measured under R12. |

##### F.1.5.3. Unmet Needs & Market Gaps

An order may have been reconciled on the marketplace, but the withdrawal may not yet have reached the bank account. When the account changes, payments GHTK is processing may go to the old account [10]. If the customer pays for shipping, the amount the carrier collects also differs from the amount it transfers to the retailer [11]. The four tests below show whether the existing tool is sufficient.

**Table 65.  Tests for gaps in the existing tool**

| Scenario | Sufficient when | What to add if insufficient |
|---|---|---|
| An order is part of a combined COD settlement batch | The bank credit can be traced back to the batch and the order’s share of it. | A history of receiving accounts and links to individual payout statement lines. |
| Two obligations for the same amount | A unique payment reference or supporting document identifies exactly one obligation. | Leave the amount unallocated, identify the two competing documents and assign someone to verify them. |
| An accountant’s lesson is reused | AI solves the original case correctly again without seeing the answer. | Solve the original case again using only that lesson. If the result differs, do not save the lesson yet. |
| A partner makes a partial payment to cover a shortfall | The case records the amount covered, the amount still open, the deadline and the person responsible for follow-up. | Link evidence of payment to the outstanding balance across accounting periods. |

Source: S1, Table 30. Public guidance alone is not enough to conclude that a provider lacks a function across all service plans. Finora needs to demonstrate its value by linking supporting documents and assigning outstanding items to the right person. Improvement over existing tools is assessed under R12.

#### F.1.7. Business Objectives

##### F.1.7.1. Merchant Objectives

**Table 66.  Merchant objectives and how to assess them**

| Objective | Business outcome | How to assess it |
|---|---|---|
| Know exactly where outstanding funds are | Each order shows the amount due and the due date, or a reason for leaving a field blank. | Coverage and accuracy, section 11.1 |
| Protect customers from financial loss | Customer funds take priority. Refund exactly once, for the exact amount the customer paid. | 0 safety errors, section 11.1 |
| Follow through to an outcome | Each mismatch has an assigned owner, a deadline and closure criteria. | Correct handoff at the first attempt, section 11.1 |
| Reduce reconciliation effort | Spend less time finding supporting documents and asking follow-up questions. | Minutes of hands-on work per 100 orders, section 11.7 |
| Choose payment collection channels based on evidence | Decide which channels to retain, change, add or drop based on net benefit. | Valid recommendations for 40/40 businesses |

##### F.1.7.2. Bank Objectives

VPBank serves around 200,000 SME customers. The SME Division’s priorities for 2026 include digital payments, the merchant acceptance ecosystem and the NEOBiz platform [15]. Finora aims to achieve four objectives for the bank.

- **Retain sales proceeds at the bank.** Increase retail businesses’ demand deposit balances and payment volumes.

- **Understand payment collection needs.** Recommend VPBank services when the merchant’s figures show a benefit, a quote is available and the merchant has given consent.

- **Reduce support costs.** Trace requests sent to the bank include all transaction references and supporting documents from the outset.

- **Earn fees from optional services.** Offer the Điều tra (Investigate) upgrade only when the value of the hours freed up for other work covers the upgrade fee. Measure actual payment and renewal rates.

These objectives need to be validated. Estimated benefits and limitations are set out in section 11.4 and section 11.5.

### F.2. Stakeholders & User Needs

#### F.2.1. Stakeholder Identification

**Table 67.  Stakeholders and level of involvement**

| Stakeholder | Key concerns | Influence on Finora | MVP involvement |
|---|---|---|---|
| Sales accountant, general accountant | Accurate figures, sufficient evidence and a clear account of what remains open. | Primary users who create most cases. | Direct use |
| Business owner | Where outstanding funds are, which channels are worth keeping and what the data is used for. | Purchaser, approver and person who authorises data use. | Direct use |
| Channel operations, cashiers, warehouse staff and customer service | Know exactly which supporting documents to obtain and by when. | Hold the original documents that determine the conclusion. | Through requests for supporting documents |
| Customers | Not being charged twice and receiving refunds in full. | The first party to be protected. | No access |
| Marketplaces, carriers, payment gateways and payment banks | Receive requests that fall within their remit and include all reference codes. | Party obliged to pay or provide confirmation. | Mai records the response |
| VPBank | Retain SME cash flows and run a safe pilot. | The bank is asked to consider funding the pilot and offers a payment collection service for comparison. | Outside the MVP, no dedicated screen |

#### F.2.2. Stakeholder Roles & Responsibilities

**Table 68.  Roles, responsibilities and limits of authority**

| Role | Work required | Permissions and handoff points |
|---|---|---|
| Mai, sales accountant | Set priorities, verify customer payments, calculate outstanding amounts and gather evidence. | Draft requests and sign if authorised. Follow up until there is an outcome and hand off any unfinished work. |
| Khoa, general accountant | Check detailed receivables and payables records and the general journal. Explain balances carried forward. | Perform an independent check and provide a second signature if authorised. Verify supporting documents for adjustments. |
| Hà, business owner | Decide on payment collection methods, costs and the purposes for which data is used. | Approve within the limits of delegated authority. Choose a channel option and give or withdraw consent. |
| Cashiers, warehouse staff, operations staff and customer service staff | Confirm payment collection events, cancellations, receipt of returned goods, handoff times to carriers and responses to customers. | Provide the correct supporting documents for the assigned case. Signing rights and access to the entire account are not automatic. |
| Customers | Have the amount paid recorded correctly, avoid being charged again and receive the correct refund. | Receive information through the business’s designated contact. Identifying data is masked. |
| Carriers, marketplaces, payment gateways and banks | Confirm the transactions or payout cycles for which they are responsible. | The acquiring bank handles card disputes. For COD and marketplace cases, send the supporting documents to the correct partner through the person responsible. |

Signing and viewing permissions are specific to each business, not to job titles. Details of permissions are in section 9.3 and section 9.6.

#### F.2.3. User Personas

The business in these personas is a company selling nail care tools in Ho Chi Minh City. It has a shop, a warehouse, a marketplace storefront and a direct sales channel. The team developed the personas and scenarios W01, X01 and W02 in S1 §5.4. MCH-011 and MCH-018 are two separate simulated businesses in package [2]. The team has not yet interviewed actual users.

**Table 69.  Summary of the four user personas**

| User | When they use Finora | What counts as completing the task | Main difficulty |
|---|---|---|---|
| Mai · Sales accountant | Daily. Primary user. | Each mismatch has a responsible party, an amount, supporting documents and a date for the next check. | P01–P06, P08 |
| Khoa · General accountant | At handoff and when closing the accounting period. | Balances carried forward are explained. Two people are accountable for each adjusting entry. | P05, P06 |
| Hà · Business owner | When a signature is needed or when reviewing payment collection channels. | Sign the right items in a few minutes. Know which channels to keep and where to try a change. | P01, P07, P08 |
| Channel operations | When supporting documents are requested. | Know exactly which documents to obtain, what they need to prove and when they are due. | P02, P03, P05 |

##### F.2.3.1. Sales Accountant (Mai)

Mai matches orders, payout statements and bank statements for marketplaces, carriers and payment gateways. Mai must answer three questions: has the customer paid in full, how much does the partner still owe and which items are nearing their response deadlines? Mai drafts requests, signs if authorised and follows up until there is an outcome. Mai’s biggest risk is allocating a payment incorrectly and then sending a reminder to a customer who has already paid.

##### F.2.3.2. General Accountant (Khoa)

Khoa takes over balances from Mai, checks detailed receivables and payables records against the general journal and explains the balances at period-end close. Khoa needs to know why an item remains open without having to ask about it all over again. Khoa performs an independent check and can provide a second signature if authorised. Khoa’s biggest risk is closing the books without evidence that the action was carried out.

##### F.2.3.3. Business Owner (Hà)

Hà has little time. Hà decides on payment collection methods, costs and data sharing. Before signing, Hà needs to see the action, the amount, the basis for the action and any remaining uncertainties on one screen. Hà also needs to compare channels using the same calculation method. Hà’s biggest risk is signing off on something that cannot be explained later.

##### F.2.3.4. Channel Operations Staff

Operations staff work with marketplaces and carriers. They keep records of delivery milestones, dispute reference numbers and partner contacts. They need a request that clearly specifies the supporting documents, their purpose and the deadline. In the MVP, they respond outside the system and Mai enters the outcome in the case.

#### F.2.4. User Pain Points (P01–P08)

P01–P06 retain the codes used in S1. P07 and P08 were added for the business owner. Each User Story in Chapter 6 must refer back to at least one code in Table 70.

**Table 70.  User pain points and real-world indicators**

| Problem | Who is affected | Real-world indicators | Consequences if ignored |
|---|---|---|---|
| P01. Customer overcharged or refund delayed | Customer, Mai | The Vietnam Competition Commission describes a situation in which a buyer is charged twice when an online payment returns an error [16]. | The customer faces a long wait or receives a refund twice. |
| P02. Orders missing from payout statements | Mai, operations staff | The waybill list must be checked against each carrier’s payout statement [3]. Checking only the settlement batch total will not reveal missing orders. | Losing track of a receivable. |
| P03. Unclear basis for a fee or penalty | Mai | 53% of businesses in the sample [14] lack supporting documents from the marketplace. The customer pays for shipping, but the transfer record still shows a deduction for shipping [11]. | Accepting an incorrect deduction or raising an unwarranted dispute. |
| P04. Unclear who holds the funds | Mai | When bank accounts change, payments still being processed may go to the old account [10]. Sapo Express carries settlement amounts below VND 50,000 over to the next period [17]. | Making a claim against the wrong party or before the due date. |
| P05. Responding late or closing a case too early | Mai, Khoa | VNPAY gives merchants 1 day to respond to monthly fee reports. After the deadline, the figures are deemed accepted [18]. | Fee report figures may be deemed accepted. Open items may be overlooked during handoff. |
| P06. Funds do not match the books | Khoa | Example from Sapo Accounting: the carrier collects VND 100 million, transfers VND 98 million and retains VND 2 million in shipping charges. The shipping charges must be recorded separately to clear the outstanding balance [19]. | Sending payment reminders to customers who have already paid and closing the books incorrectly. |
| P07. Unclear which payment collection channels are worth keeping | Hà | Nearly a third of sellers in the survey [9] plan to add more channels. The team assumes that business owners struggle to compare payment collection channels by cost, speed and outstanding amounts because the figures come from multiple sources. | Switching channels based on sales pitches rather than net benefits. |
| P08. Signing without seeing the evidence, data used for the wrong purpose | Hà, Mai | Section 6.4 of the case brief [1] requires an approver, an audit trail and separate consent. The team does not yet have market data on this difficulty. | Inability to establish accountability, data exposure. |

#### F.2.5. User Needs (N01–N08)

**Table 71.  User needs and signs that they have been met**

| Need | Who has the need | Need met when |
|---|---|---|
| N01. Distinguish individual charges, reversals and refunds before contacting the customer. | Mai | Each charge has its own ID and shows the amount still to be refunded. |
| N02. Compile a list of eligible orders independently of the payout statement. | Mai, operations staff | Missing orders appear on the exception list alongside the carrier’s name. |
| N03. Recalculate using the correct version of the terms and identify missing evidence. | Mai | The user can view the formula, contract ID and details of missing supporting documents. |
| N04. Identify the partner, net amount, payment due date and next check date. | Mai | Each item shows who holds the funds and a key date. |
| N05. Assign each item to one person, meet the response deadline and follow up until there is evidence of action taken. During the pilot, separate active working time from waiting time to identify which step delays the case (hypothesis). | Mai, Khoa | Each open item has an owner and a check date. The MVP records a timestamp for each step. During the pilot, the accountant separately records minutes spent working on the case and reasons for rework. |
| N06. Distinguish funds received, unallocated amounts and bookkeeping errors. | Khoa | Cases involving ledger mismatches are kept separate and have no payment claims. |
| N07. Compare fees, speed and open items across the same group of transactions. | Hà | For each ratio, Hà can see the orders used to calculate the numerator and denominator. |
| N08. See the evidence, version and scope before signing or authorising data use. | Hà, Mai | The signatory sees the exact version that will be acted on. Data permissions are granted separately for each purpose. |

#### F.2.6. Pain Point–User Need Mapping

● indicates a need that directly addresses the pain point. ○ indicates a supporting need. Each pain point has exactly one direct need with the same number.

**Table 72.  Pain point and user need matrix**

| Problem | N01 | N02 | N03 | N04 | N05 | N06 | N07 | N08 |
|---|---|---|---|---|---|---|---|---|
| P01. Overcharging, delayed refunds | ● | – | – | – | ○ | ○ | – | ○ |
| P02. Orders missing from payout statements | – | ● | – | ○ | – | – | – | – |
| P03. Unclear basis for fees and penalties | – | – | ● | – | ○ | – | ○ | – |
| P04. Unclear who holds the funds | – | ○ | ○ | ● | ○ | – | – | – |
| P05. Late responses, premature closure | – | – | – | ○ | ● | – | – | ○ |
| P06. Funds do not match the books | ○ | – | – | – | – | ● | – | – |
| P07. Unclear which channels are worth keeping | – | – | ○ | – | – | – | ● | – |
| P08. Signing without sufficient evidence, misuse of data | – | – | – | – | – | – | – | ● |

The mapping from user needs to business requirements is in section 5.6.

### F.3. Business Process Analysis

#### F.3.1. As-Is Business Process

##### F.3.1.1. Current Order-to-Cash Process

**Table 73.  Five stages from order to receipt of funds**

| Phase | What the business does | What the business must establish |
|---|---|---|
| 1. Order creation | Record the order in store, on the website or on a marketplace. | Order value, discounts and payment method. |
| 2. Order fulfilment | Dispatch goods from the warehouse, deliver them, cancel the order or accept returns. | Delivery status and time of handoff to the carrier. |
| 3. Payment collection | The customer pays directly or through a marketplace, carrier or payment gateway. | Amount paid by the customer, each individual charge and who holds the funds. |
| 4. Settlement and transfer | The partner deducts fees, groups payments into batches and transfers the funds. | Net amount receivable and due date. |
| 5. Reconciliation and posting | Check orders, payout statements, bank statements and outstanding balances against one another. | Matched items, mismatches and open obligations. |

Source: S1, Table 8 and Appendix C of the case brief [1].

##### F.3.1.2. Current Reconciliation Workflow

Cashiers record each payment separately. Operations staff check the order list against payout statements, shipping charges and adjustments [3]. When the carrier reports that it has transferred the funds, an authorised person checks the destination account, settlement batch and bank statement [6]. Accountants allocate receipts in the ledger [4] and hand off unfinished work. The team compiled this workflow in S1, Table 21.

**Table 74.  Six steps in the current reconciliation workflow**

| Step | Who performs the step | Action | Output |
|---|---|---|---|
| 1. Record each payment | Cashiers, operations staff | Link each order to each payment, cancellation, return and refund. | Each payment linked to the correct order, payment method and recipient. |
| 2A. Direct payments | Cashiers | Check cash balances by shift or match bank credits by reference code. | Payments with evidence of receipt. |
| 2B. Payments through intermediaries | Channel operations | Check eligible orders against payout statements, fees and adjustments in both directions. | Match, shortfall, excess or not yet verifiable. |
| 3. Check incoming funds | Person monitoring the account | Link balances, withdrawal instructions, transfer batches and bank credits. | Allocated amounts and pending amounts with a scheduled check. |
| 4. Verify mismatches | Designated contact | Gather supporting documents and decide by hand which cases come first, often the largest amounts. | Request to send to the partner or correction to the allocation. |
| 5. Check the ledger | Accountants | Check cash vouchers and bank statements against supporting documents and outstanding balances. | Ledger mismatches or missing supporting documents. |
| 6. Check the outcome | Accountants, designated contact | Check evidence of action taken and amounts still open. | Close items with sufficient evidence and hand off the rest. |

Example from S1, Table 27. VND 780,000 for W01 was included in settlement batch COD-01, worth VND 10 million, which was credited to the old account. For the exchange, X01 requires an additional payment of VND 400,000 − 280,000 = 120,000, calculated as the difference [7]. W02, for the same buyer, also requires a payment of VND 120,000. A bank credit with an unclear purpose is not sufficient evidence to assign it automatically to either X01 or W02.

##### F.3.1.3. Existing Controls

Operations staff use sales records to list orders due for payment, including those missing from payout statements. Accountants also check in the opposite direction, from bank records back to settlement batches and orders. When the partner responds, the person responsible passes the supporting documents to the accountants to check the amount already made good, the outstanding amount and the resolution deadline. Verification runs in parallel with checks on incoming funds.

In the current workflow, people decide how to allocate funds and resolve differences. These controls depend on the individuals involved. When staff or accounting periods change, the reasons for leaving items pending, deadlines and supporting documents can easily be lost.

#### F.3.2. Process Gaps & Root Cause Analysis

##### F.3.2.1. Process Bottlenecks

**Table 75.  Five bottlenecks in the current workflow**

| Bottleneck | Sequence of events | Related difficulties |
|---|---|---|
| Compiling the list of orders to reconcile (step 2B) | Starting with the partner’s payout statement leaves missing orders undetected. | P02 |
| Calculating the amount receivable (steps 2B, 3) | Fees, shipping charges and schedules are spread across several contracts. Fee schedules may change mid-period. | P03, P04 |
| Allocating incoming funds (steps 3, 5) | A single bank credit may cover several orders or match the amount of several obligations. | P04, P06 |
| Verifying mismatches and meeting deadlines (step 4) | Different people hold the supporting documents. The response deadline differs from the payment due date. | P01, P03, P05 |
| Handing off open items (step 6) | Figures are passed on without the reasons, deadlines or details of who is following up. | P05, P06, P08 |

##### F.3.2.2. Root Causes

These are process-level causes. The list of 22 cause codes for individual orders is in section 7.7 and section A.4.

- **No common key across sources.** Orders, transactions, settlement batches and bank credits use different identifiers.

- **Comparing totals rather than individual obligations.** The totals can still match when differences on two orders cancel each other out.

- **No record of the contract version used in calculations.** It is unclear whether the partner made an incorrect deduction or the books used an outdated fee schedule.

- **Combining three types of work in one list.** Items awaiting payment, claims and book corrections are mixed together.

- **Treating a request as complete once sent.** There are no closure conditions tied to evidence that the action was carried out.

##### F.3.2.3. Business Impacts

**Table 76.  Impacts and metrics to track**

| Area | Potential impact | Metrics to track |
|---|---|---|
| Customers | Customers wait for refunds or receive reminders to pay again. | Amount still to be refunded, waiting time, number of contacts. |
| Cash flow | Payments due have not arrived, reducing working capital. | Amount overdue, number of days late. |
| Right to raise a dispute | The right is lost because of late submission or missing supporting documents. | Number of cases where deadlines were missed, value of claims accepted. |
| Working time | Several people recheck the same transaction. | Minutes spent on tasks, number of handoffs and instances of rework. |
| Books and outstanding balances | Payments already received remain outstanding against the wrong counterparty. | Balance requiring adjustment, number of days outstanding. |

Source: S1, Table 22. The team has not yet measured losses at an actual business. Estimates and assumptions are in section 11.5.

#### F.3.3. To-Be Business Process

##### F.3.3.1. Proposed Workflow

**Table 77.  Seven steps in the proposed workflow**

| Step and person responsible | Tasks | Conditions for proceeding to the next step |
|---|---|---|
| 1. Mai receives the data | Select the business, period and cut-off. Check accounts, files and contract versions. | The scope of the checks that can be performed and the missing sources are known. |
| 2. The system determines amounts receivable | Calculate the amount for each order using the contract and schedule. Match orders, transactions, settlement batches, bank statements and ledger entries in both directions. | Distinguish customer funds, amounts owed by partners, funds in transit and ledger mismatches. |
| 3. Mai reviews items requiring action | Review customer funds and response deadlines first. AI identifies counter-evidence and missing evidence. Mai confirms, corrects or rejects the cause. | Wait only if the schedule is clear, the deadline has not passed and there are no other concerns. |
| 4. Operations supplies missing evidence and Mai prepares a draft | Obtain missing supporting documents. Prepare a draft based on verified evidence. | If evidence is insufficient, block monetary requests and allow only a request for supporting documents for VND 0. |
| 5. The authorised approver reviews the request | Check the confirmed cause, content, version and previous signatures. Sign, return or reject the request. | A monetary request or book correction requires a confirmed cause. The simulated handoff can proceed only once all required signatures are valid. |
| 6. Mai and Khoa follow up | Check evidence of refunds, offsets or bank credits and match it against the ledger. | Close each obligation once there is sufficient evidence. Carry the remainder forward to the next period. |
| 7. Hà reviews channels by period | Compare fees, speed and the age of outstanding balances by channel, payment method and partner. | Record the decision and the review date. Using revenue data for another purpose requires separate permission. |

Source: S1, Table 33 and section 6 of the case brief [1].

##### F.3.3.3. AI Intervention Points

**Table 78.  Where AI is involved and the limits on its role**

| Step | What AI does | What AI must not do |
|---|---|---|
| Step 1. Data intake | Read contract terms for the business owner to approve before use. | Apply a contract or identify an ambiguous column on its own. |
| Step 3. Investigate exceptions | Read authorised supporting documents and set out hypotheses, evidence, counter-evidence and gaps. | Change amounts or draw conclusions when sources are missing. |
| Step 4. Choose a course of action | Recommend a course of action from the permitted list and draft an explanation. | Create an action outside the list. |
| Before step 5 | A second model reviews the draft and scores the risk (section 9.5). | Replace the approver’s signature. |

The MVP has exactly two AI agents: the Investigation Agent at step 3 and the Recovery Agent at step 4. Rules calculate amounts and dates, match data and set priorities. The channel recommendation at step 7 also follows rule R11 and does not call AI. If AI fails, the accountant can still view the figures calculated by the rules and check supporting documents manually. If the review model does not return a valid result, the system blocks signing of that draft.

##### F.3.3.4. Human Decision & Approval Points

**Table 79.  Where people make decisions**

| Decision | Decision-maker | What the decision-maker must see before deciding |
|---|---|---|
| Approve terms extracted from contracts by AI | Hà | The extract, original page and effective date. Terms cannot be used until approved. |
| Assess investigation findings | Mai | Evidence, counter-evidence and gaps. Reasons must be recorded for any amendment or rejection. No proposal involving money or a book correction can be signed until the findings are confirmed. |
| Choose a course of action | Mai | Who bears the obligation, the amount supported by sufficient evidence, the deadline and the conditions for closure. |
| Provide the first signature when two signatures are required | Assigned accountant | Action, amount, supporting documents and version. |
| Provide the second signature | Business owner or another assigned accountant | As above, plus the first signature and the impact on the books. Mandatory for amounts over VND 1,000,000 or for book corrections. |
| Close the case | Mai, Khoa | Evidence that each obligation has been fulfilled. |
| Choose a channel and grant data access | Hà | Conditions for switching channels. Purpose, data fields and consent version. |

#### F.3.4. As-Is vs. To-Be Comparison

**Table 80.  Differences between the current and proposed processes**

| Item | Current process | With Finora | Requirement |
|---|---|---|---|
| Orders to check | The partner’s payout statement tends to be the starting point. | Start with eligible orders and cross-check in reverse from the bank statement. | BR-02 |
| Amount due and expected receipt date | Calculate manually for each contract. | Calculate based on the contract version and show the formula or the reason for leaving the field blank. | BR-01 |
| Order of work | Larger amounts tend to come first. | Customer funds first, then response deadlines, then value. | BR-03 |
| Amounts not yet due | Mixed in with amounts that need to be claimed. | Kept separate, with a date for the next check. | BR-04 |
| Verify the cause | Read each supporting document and ask questions via messaging. | AI cites sources and identifies counter-evidence and missing supporting documents. | BR-05 |
| Approval | Based on verbal accounts and difficult to trace. | The authorised person signs the correct version and receives a receipt. | BR-06 |
| Track outcomes | Sending a request can easily be mistaken for completing the work. | Reduce the balance only when there is evidence that the obligation has been fulfilled. | BR-11 |
| Channel decision | Based on reports with different denominators. | Compare using the same denominator, with conditions for switching channels. | BR-07 |

What stays the same: people still make the decisions, work with partners and keep the books outside Finora.

#### F.3.5. Proposed User Journey

**Table 81.  Information users must be able to act on at each screen**

| Touchpoint | Actions and verifiable results |
|---|---|
| Overview | Select the business, period and channel. View the last update time, missing sources, denominator and exclusions. Open the list behind each metric. |
| Queue | View customer funds first, response deadlines, amounts and the direction of each difference, and undetermined amounts. Filter by party, debt age, person responsible and cause. Show amounts legitimately awaiting payment separately. |
| Details | Open a case from an order or bank statement entry. View the formula, date calculation reference points, masked original evidence, inconsistencies and change history. Show each obligation separately. |
| Investigation and approval | AI cites sources, proposes hypotheses and identifies additional documents needed. The case handler confirms, corrects or rejects the cause, selects an option and records the reason. The approver reviews the exact version before confirming or returning it. |
| Handoff | Generate a simulated receipt. When new data arrives, recheck balances, the books and outstanding obligations. Review all previous decisions. |
| Channels and data | The business owner reviews options to retain, switch, add or drop channels and the conditions that would change the choice. Permission to reuse revenue data is handled separately and is not granted by default. |

Screens M01–M10 in ui/README.md illustrate the interaction points specified in sections 6.2–6.4 of the case brief [1]. Users in each role can only view data for businesses assigned to them.

### F.4. MVP Scope, Assumptions & Risks

#### F.4.1. Solution Overview

Finora is a workspace that helps accountants identify who still owes payment, the amount to address and the evidence needed before submitting a case for approval. Business owners use the same data to approve actions and review how they collect payments. The product has two interfaces: Không gian kế toán (Accounting Workspace) and Màn chủ doanh nghiệp (Business Owner Screen).

The solution follows three principles.

- **Rules calculate amounts.** All amounts and dates come from contracts, supporting documents and the rules in Chapter 7.

- **AI assists with verification.** AI reads supporting documents, looks for counter-evidence and identifies what is missing (section 8.2).

- **People make decisions.** Every action has a named approver. Actions are carried out outside Finora (section 9.3).

#### F.4.2. MVP Functional Scope

Every order has an analysis result, a forecast or a reason why a forecast is not yet possible, a matching result and an appropriate course of action. Every business receives a channel assessment in line with sections 6.2–6.3 of the case brief [1]. The pilot focuses on marketplaces and COD. The packages in section 11.3 are proposals for after the MVP. The competition entry allows both agents and the controls implemented to be tested. Sections 5.5 and 8.8 list what is still missing. The MVP does not yet support charging fees.

##### F.4.2.1. Analyze

Select the business, period and channel. View funds received, funds in transit, overdue amounts, customer funds and ledger mismatches. Open the underlying list of orders for each figure. Requirements: BR-02, BR-07.

##### F.4.2.2. Forecast

Calculate the net amount, payment due date and end of the grace period for each order. Show the formula, contract code and date calculation reference points. Where evidence is insufficient, leave the field blank and give the reason. Requirement: BR-01.

##### F.4.2.3. Evaluate

Match orders, payments, settlements, bank statements and the books in both directions. Classify causes using 22 codes. AI tests hypotheses against supporting documents and identifies what is missing. Show amounts not yet due separately from exceptions. Requirements: BR-02, BR-04, BR-05.

##### F.4.2.4. Recommend

Each finding has a course of action, a person responsible, a deadline and a condition for closure. Each business receives a recommendation to retain, switch, add or drop a channel, with a comparison against the closest VPBank option. Requirements: BR-03, BR-06, BR-07, BR-11.

#### F.4.3. Data Scope & Sources

The MVP runs on the organisers’ simulated data package [2]: 40 businesses, 2,400 orders, with a cut-off of 23:59:59 on 2 Dec 2026. Table 82 lists the minimum evidence required from each source.

**Table 82.  Input sources and handling of missing data**

| Source | Minimum evidence | If data is missing or inconsistent |
|---|---|---|
| Orders and waybills | Business, order code, timestamp, price, discount, shipping charge, delivery milestone, carrier and COD status. | Distinguish between undelivered orders, delivered orders with collection unconfirmed and orders where the carrier has collected payment. Do not infer collection from the scheduled date. |
| Collections, cancellations, refunds and disputes | Provider transaction ID, amount actually collected, status, time and link to the original collection. | Block duplicate refunds. Retain conflicting evidence and request the outcome from the payment gateway. |
| Contracts and calendars | Payment method, route, contract validity period, fee rate, cut-off time and number of business days. | Mark dependent fields as undetermined. For card payments, apply R02. |
| Payout statement entries and settlement batches | Batch ID, entry type, reference, signed amount and batch total. | Check the total and each entry separately. Keep unallocated adjustments at batch level. |
| Bank and cash records | Account, transfer ID, credit/debit entry, posting date or cash record. | Draw a conclusion only after confirming the correct account and the period covered. |
| Business ledger | Accounts receivable details (AR), general journal (GL), account, period, amount and counterparty. | Flag unchecked books or ledger errors separately from payment status. |

#### F.4.4. Integration Scope

**Table 83.  Connections in the MVP and in production**

| System | In the MVP | In production |
|---|---|---|
| Sales systems, marketplaces, carriers and payment gateways | Import files using the templates in data package [2]. Accountants can upload their own payout statements and contracts. | Connect via APIs or scheduled file transfers, with completeness checks. |
| Bank | Bank statements from simulated files. | Connect to the account with the business owner's permission. |
| Accounting records | Read detailed receivables and payables and the general journal from files. No write-back. | Read directly. The accountant still makes the ledger entries. |
| Sending requests to partners | Handoff receipt labelled as simulated. | Send through the official channel after human approval. |
| AI service | Call a real model with masked data. A rules-based fallback is available. | As in the MVP, with added cost limits and monitoring. |

The AI service calls a real model with masked data. Connections to sellers, marketplaces, carriers, payment gateways and banks use files or simulations, in accordance with section 6.1 of the case brief [1].

#### F.4.5. Out-of-Scope & Exclusions

The scope ends with an approved proposal, a handoff receipt and a check of the evidence of the outcome.

**Table 84.  Items outside the scope and reasons**

| Outside the scope | Reason |
|---|---|
| Transferring funds, issuing refunds and submitting actual disputes | Section 6.4 of the case brief [1] prohibits AI from executing these actions. An authorised person carries them out outside Finora. |
| Automatically making, correcting or deleting ledger entries | Two signatures are required. The accountant makes entries in the business's accounting software. |
| Tax finalisation and cash safe management | These are separate business functions. The 150 bps rate in the package is only a simulation parameter. |
| Granting credit | Using revenue data for a loan requires separate consent. The MVP only checks the consent step. |
| Automatically switching providers or channels | The decision rests with the business owner. |
| Direct connections to partner systems | The MVP uses files and simulated services. |
| Automated communication with partners across multiple periods | Deferred to the expansion phase. Tracking partial offsets as new data becomes available remains within the MVP scope. |

#### F.4.6. Business Assumptions

**Table 85.  Mandatory conventions, pilot assumptions and how to check them**

| Assumption | Impact if incorrect | How to assess it |
|---|---|---|
| The data in the package [2] reflects the scope of access granted. | Missing files could lead to an incorrect finding of a shortfall. | Check the accounts, settlement batches and date ranges before drawing a conclusion. |
| The contracts and fees in the package are simulated and for testing only. | They cannot be applied to a real business. | Replace them with verified contracts. |
| Business days are Monday to Friday, excluding 2 Sep 2026. | The expected receipt date would be incorrect. | In accordance with Appendix A of the case brief [1]. Update for live use. |
| The domestic fee schedule applies to cards whose routing is unknown. | The forecast net amount would be inaccurate for international cards. | Label this as an assumption. Do not use it to claim fees. |
| The business has a second signatory. | Amounts over VND 1,000,000 or book corrections cannot be approved. | A requirement for selecting a pilot site. |
| Around 6 hours of reconciliation per week. | Time savings would vary. | Measure again during the pilot (section 11.7). |

If accounts, settlement batches or date ranges are missing, draw conclusions only for the portion covered by evidence.

#### F.4.7. Constraints & Dependencies

Constraints from the case brief [1]: AI must not execute actions. Each action must have a named human approver and an audit trail. Reuse of revenue data requires separate consent. Data must be isolated between businesses. Deployment outside the simulated environment depends on the following confirmations.

**Table 86.  Prerequisites for live deployment**

| Who confirms | What is required | If not yet available |
|---|---|---|
| Business owner | Data scope, list of signatories, limits of delegated authority and submission channel. | Use simulated data only. Do not share revenue data externally. |
| General accountant | Allocation method, refund policy, accounts involved and conditions for closing the period. | Keep the verification required label. Do not present a proposed accounting entry as a final conclusion. |
| Contract contact | Terms in force, dispute deadlines, fee schedule, transfer schedule and accepted supporting documents. | Do not submit a claim based on assumptions. Flag the risk of missing the deadline and request supporting evidence immediately. |
| Service owner | Shared costs, authority to charge and refund fees, terms of each plan, referral agreements and how to measure incremental gains. | Run the pilot only within the permitted scope. Do not charge fees or publish an official fee schedule yet. |

### F.5. Business Requirements & Prioritisation

Code conventions. BR denotes a business requirement. US-M, US-K, US-H and US-V denote requirements for Mai, Khoa, Hà and channel operations respectively. AC-M7.2 is the second acceptance criterion for US-M7. R denotes a rule in Chapters 7–11. T and AI-T denote tests in Appendix C. M01–M10 without the US prefix denote screens in ui/README.md.

#### F.5.1. Business Requirements Catalogue (BR-01–BR-11)

**Table 87.  Catalogue of eleven business requirements**

| Code | Business requirement | Underlying needs | Priority | MVP |
|---|---|---|---|---|
| BR-01 | Forecast the amount due and payment date under the contract | N02–N04 | Must | Yes |
| BR-02 | Match records across all sources in both directions | N01–N04, N06 | Must | Yes |
| BR-03 | Prioritise and protect customers’ money | N01, N05 | Must | Yes |
| BR-04 | Track COD payments and submit trace requests on time | N04, N05 | Must | Yes |
| BR-05 | Investigate exceptions with supporting evidence | N03–N05, N08 | Must | Yes |
| BR-06 | Enforce approval authority and control book corrections | N01, N05, N06, N08 | Must | Yes |
| BR-07 | Measure performance and recommend payment collection channels | N07 | Must | Yes |
| BR-08 | Protect data and manage consent | N08 | Must | Yes |
| BR-09 | Reuse verified lessons | N05 | Should | Yes |
| BR-10 | Measure processing time | N05 | Could | Partial |
| BR-11 | Follow each finding through to closure with supporting evidence | N03–N06, N08 | Must | Partial |

The eleven cards below set out the underlying needs, expected outcome, priority, rationale and implementation scope for each requirement. A safety failure blocks acceptance of the function concerned.

<a id="br-01"></a>

#### BR-01. Forecast the amount due and payment date under the contract

**Underlying needs.** N02, N03, N04. Stems from P03 and P04: Mai does not know how much the partner owes or when payment becomes overdue.

**Expected result.** Each order has a net amount, a payment due date and a grace period end date based on the applicable contract version. Where evidence is insufficient, leave the field blank, give the reason and flag any assumptions.

**Priority.** Must

**Rationale.** Every subsequent step relies on this input. An incorrect amount or date will lead to an incorrect claim. The case brief [1] requires a forecast for each order in accordance with Appendix A.

**Implementation scope.** Implemented for 2,400 orders. Four card orders with unclear payment routes use assumed net amounts.

**Rules, user stories and tests.** R01–R03. US-M1. T01–T03.

<a id="br-02"></a>

#### BR-02. Match records across all sources in both directions

**Underlying needs.** N01–N04, N06. Stems from P02 and P06: matching settlement batch totals can still conceal missing orders or misallocated payments.

**Expected result.** Orders, individual charges, refunds, payout statements, bank records and ledger entries are matched in both directions. Payments not linked to an order are traced back to their source. Ambiguous items are kept separate rather than forced into a match.

**Priority.** Must

**Rationale.** Without this step, there is no way to tell whether the list of exceptions is complete.

**Implementation scope.** Implemented. Matching is automatic only when the match is unique in both directions.

**Rules, user stories and tests.** R04, R05, R08. US-M2, US-M3. T04, T05, T09, AI-T5 to AI-T8.

<a id="br-03"></a>

#### BR-03. Prioritise and protect customers’ money

**Underlying needs.** N01, N05. Stems from P01 and P05: customers charged twice are kept waiting or refunded twice.

**Expected result.** Customers’ money comes first in the queue, regardless of the amount. Refunds are capped at the amount of each original charge. No duplicate proposal is created while an earlier instruction is pending.

**Priority.** Must

**Rationale.** Buyers cannot check the retailer’s data themselves. The Recommend part of section 6.2 of the case brief [1] requires customers’ money to be handled first. Section 6.4 sets out approval authority and limits on execution.

**Implementation scope.** Implemented. An authorised person executes actual refund instructions outside Finora.

**Rules, user stories and tests.** R05, R07, R08. US-M4, US-M8. T06, T07, T15.

<a id="br-04"></a>

#### BR-04. Track COD payments and submit trace requests on time

**Underlying needs.** N04, N05. Stems from P04 and P05: the carrier has collected payment but has not remitted it, or a claim is made before payment is due.

**Expected result.** Trace requests for overdue payments go to the correct carrier for the correct amount after fees. Payments not yet due have a review date and do not trigger a request.

**Priority.** Must

**Rationale.** COD is one of the two priority channels. The case brief requires a scenario that distinguishes pending payments from overdue ones [1].

**Implementation scope.** Implemented, including cases where no action is needed.

**Rules, user stories and tests.** R03, R05–R07. US-M5, US-M6. T02, T15, AI-T9 and case D.4.

<a id="br-05"></a>

#### BR-05. Investigate exceptions with supporting evidence

**Underlying needs.** N03–N05, N08. Stems from P03 and P08: Mai has to read many supporting documents herself and can easily accept a plausible explanation.

**Expected result.** Each exception lists hypotheses, sources, counter-evidence and missing supporting documents. When evidence is insufficient, the system says so explicitly and refers the case to a person for review.

**Priority.** Must

**Rationale.** Rules quantify the difference but cannot interpret explanations. This is where AI must add value.

**Implementation scope.** Implemented. If AI fails, use the rule results and manual forms. Automatic detection of contradictions across sources has not yet met the target (section 11.2).

**Rules, user stories and tests.** R06, R09. US-M7. T12, AI-T1 to AI-T4, AI-T9 to AI-T11.

<a id="br-06"></a>

#### BR-06. Enforce approval authority and control book corrections

**Underlying needs.** N01, N05, N06, N08. Stems from P01, P06 and P08: signatories rely on verbal accounts, and it is unclear who is responsible for book corrections.

**Expected result.** Each action has an approver with the right authority for the specific obligation and version. Approval, handoff, actual receipt of funds and book correction are recorded separately.

**Priority.** Must

**Rationale.** Section 6.4 of the case brief [1] requires a named approver and a second person for amounts over VND 1,000,000 or for book corrections.

**Implementation scope.** Implemented up to and including a simulated receipt. Accounting entries are posted outside Finora and then checked again.

**Rules, user stories and tests.** R05, R08. US-K1, US-H2. T07, T08, T10.

<a id="br-07"></a>

#### BR-07. Measure performance and recommend payment collection channels

**Underlying needs.** N07. Based on P07: Hà receives several different rates and does not know which channels are worth keeping.

**Expected result.** Each metric has a formula, numerator, denominator and exclusions. Each business receives a recommendation to keep, switch, add or drop a channel, with a VPBank option where applicable.

**Priority.** Must

**Rationale.** The business owner makes the purchasing decision. The case brief [1] requires a channel assessment for every business.

**Implementation scope.** Implemented for 40 businesses. Recommendations are rule-based and do not use AI. No VPBank quote is available yet, so it is too early to conclude that switching would be beneficial.

**Rules, user stories and tests.** R10, R11. US-H1, US-H3. T13, T14.

<a id="br-08"></a>

#### BR-08. Protect data and manage consent

**Underlying needs.** N08. Based on P08: revenue and buyer data could be viewed or used for the wrong purpose.

**Expected result.** Each business’s data is isolated. Buyer data is masked. Revenue data is used only for purposes covered by valid consent.

**Priority.** Must

**Rationale.** A data breach carries a heavy scoring penalty under the case brief [1] and cannot be remedied at a later step. Data scope checks are therefore part of the first implementation phase.

**Implementation scope.** Implemented. The demo only provides a preview of a simulated list of fields. It does not transfer revenue data.

**Rules, user stories and tests.** R01, R09. US-H4, US-H5. T11.

<a id="br-09"></a>

#### BR-09. Reuse verified experience

**Underlying needs.** N05. Based on P05: someone taking over the work does not know that a partner has made a similar error before.

**Expected result.** Users can view similar verified cases within the same business and receive alerts when an error recurs. When an accountant explains how to identify a transaction, the method is applied to the next order. Previous conclusions are not automatically applied to new cases.

**Priority.** Should

**Rationale.** Speeds up checks, but the process can still be completed without it.

**Implementation scope.** Implemented within each business. The lesson is rewritten and the AI solves the same order again. Only then does the lesson await confirmation by a named person.

**Rules, user stories and tests.** R13. US-K3. AC-K3.1–AC-K3.4. See US-K3, Verification section, ORD-00394 and ORD-01107.

<a id="br-10"></a>

#### BR-10. Measure processing time

**Underlying needs.** N05. Based on P05: the business does not know which steps take the most effort.

**Expected result.** Identify active working time, waiting time and why cases are returned.

**Priority.** Could

**Rationale.** Needed for the decision after the pilot. Can be measured manually at first.

**Implementation scope.** Partially implemented. Each step is timestamped. Minutes of active work are measured manually during the pilot.

**Rules, user stories and tests.** R12. US-K4. Measure during the pilot.

<a id="br-11"></a>

#### BR-11. Follow each finding through to closure with supporting evidence

**Underlying needs.** N03–N06, N08. Based on P03, P05, P06 and P08: the investigation is complete, but no one decides what to do next.

**Expected result.** For each investigation result, the user assesses the result, chooses a course of action, assigns responsibility, sets a deadline and tracks the case through to closure with supporting evidence.

**Priority.** Must

**Rationale.** An explanation does not recover money. This is the main difference between Finora and a mismatch report.

**Implementation scope.** Partially implemented. Users can assess results, choose a course of action, hand off cases, record responses, and close and reopen cases. The system automatically rechecks cases on the agreed date. Automated partner reminders and a consolidated record of cases carried forward to the next period are not yet available (section 5.5).

**Rules, user stories and tests.** R13. US-M9, US-M10, US-K2, US-V1. T08, T10, T12, AC-K2, AC-V1.

#### F.5.2. Requirement Prioritisation

##### F.5.2.1. Prioritisation Criteria

The team considers five questions in order. A “yes” to any of the first three is enough to classify a requirement as Must.

**Table 88.  Prioritisation criteria**

| Order | Question | Meaning |
|---|---|---|
| 1 | Could omitting this requirement lead to loss of customer funds, an incorrect amount or a data breach? | Other features cannot compensate for a safety failure. |
| 2 | Does the case brief [1] make it mandatory? | The process in section 6 of the case brief must be completed. |
| 3 | Do later steps depend on this result? | If the figures are wrong, every subsequent step will be wrong. |
| 4 | Does it measurably reduce effort or improve accuracy? | Practical value for everyday users. |
| 5 | Is there a manual alternative during the pilot? | If so, it can be deferred. |

##### F.5.2.2. MoSCoW Prioritisation

**Table 89.  MoSCoW classification**

| Coverage | Definition in this document | Requirement |
|---|---|---|
| Must | Without it, the process in section 6 of the case brief [1] cannot be completed, or there is a risk of financial loss or a data breach. | BR-01, BR-02, BR-03, BR-04, BR-05, BR-06, BR-07, BR-08, BR-11 (18 User Story) |
| Should | Improves speed or quality, but the process can still run without it. | BR-09 (US-K3) |
| Could | Useful for improvement, with manual measurement as an alternative. | BR-10 (US-K4) |
| Won’t in the MVP | The team has decided not to implement it at this stage. | Automatic funds transfers, automatic submission of disputes, automatic posting or deletion of ledger entries, granting credit, direct connections to partner systems (section 4.5) |

##### F.5.2.3. Priority Rationale

Of the 20 User Stories, 18 are classified as Must. This is because the case brief [1] requires an end-to-end process: analysis, forecasting, assessment, recommendations, approval and follow-up. If any step is omitted, the case cannot reach an outcome. As most requirements are Must, the team also uses an implementation sequence to decide what to do first.

**Table 90.  Four implementation phases and conditions for moving to the next phase**

| Phase | User Story | Conditions for moving to the next phase |
|---|---|---|
| 1. Correct figures | US-H5, US-M1, US-M2, US-M3 | Data scope is checked first. Amounts and dates match the practice dataset. |
| 2. The right tasks | US-M4, US-M5, US-M6, US-M8, US-M7 | Customers’ money comes first in the queue. No claims are made for amounts not yet due. Work can continue if the AI fails. |
| 3. Follow through to resolution | US-M9, US-H2, US-K1, US-V1, US-M10, US-K2 | Each finding has a course of action, an owner, a deadline and closure conditions. |
| 4. Learn and decide | US-H1, US-H3, US-H4, US-K3, US-K4 | Metrics can be traced back to orders. Precedents come only from verified cases. |

The sequence follows business dependencies. The conditions below are used to assess each phase for acceptance. The Must criteria not yet fully met are AC-M3.2 and AC-K2.2 (section 5.5).

- **Phase 1 comes first** because every queue, proposal and metric uses amounts and dates. Data isolation must be in place before data is imported.

- **Phase 2** identifies the right tasks to tackle. If the order is wrong, customers are the first to suffer.

- **Phase 3** takes findings through to resolution. This phase depends on accurate figures and sound evidence from the two preceding phases.

- **Phase 4** uses processed data to measure performance and make channel decisions.

#### F.5.3. Requirement Tree

Read Figure 3 from left to right to see who a requirement serves, which rules it follows and when it is accepted. Read it in reverse to see which users a failed test affects.

![Figure 3.  Requirement tree from users to acceptance criteria](diagrams/05-requirement-tree.png)

*Figure 3.  Requirement tree from users to acceptance criteria*

#### F.5.4. Prioritised Business Backlog

The list is ordered by priority, then by implementation phase. “Một phần” (Partial) means the main flow works in the MVP but has limitations, as detailed in section 5.5. Click a code to open the card.

**Table 91.  User requirements by priority and implementation phase**

| Code | User requirement | Problem | Business requirement | Priority | Phase | MVP |
|---|---|---|---|---|---|---|
| US-H5 | Protect and isolate data | P08 | BR-08 | Must | 1 | Yes |
| US-M1 | Determine the amount due and the date it should be received | P03, P04 | BR-01 | Must | 1 | Yes |
| US-M2 | Match in both directions | P02 | BR-02 | Must | 1 | Yes |
| US-M3 | Handle unidentified bank credits | P06 | BR-02 | Must | 1 | Yes\* |
| US-M4 | Prioritise the queue by risk and deadline | P01, P05 | BR-03 | Must | 2 | Yes |
| US-M5 | Submit trace requests for overdue COD payments | P04 | BR-04 | Must | 2 | Yes |
| US-M6 | Schedule a check for payments not yet due | P04, P05 | BR-04 | Must | 2 | Yes |
| US-M8 | Protect customers’ money | P01 | BR-03 | Must | 2 | Yes |
| US-M7 | Investigate with supporting evidence | P03, P08 | BR-05 | Must | 2 | Yes |
| US-M9 | Choose how to act on investigation findings | P03, P05, P08 | BR-11 | Must | 3 | Yes |
| US-H2 | Approve the correct version within delegated authority | P01, P08 | BR-06 | Must | 3 | Yes |
| US-K1 | Resolve differences that arise only in the books | P06 | BR-06 | Must | 3 | Yes |
| US-V1 | Receive requests for additional supporting documents | P03, P05 | BR-11 | Must | 3 | Partial |
| US-M10 | Track each finding through to an outcome | P05 | BR-11 | Must | 3 | Yes |
| US-K2 | Take over open items at handoff | P05, P06 | BR-11 | Must | 3 | Partial |
| US-H1 | View metrics and trace them to their data sources | P07 | BR-07 | Must | 4 | Yes |
| US-H3 | Choose payment collection channels based on net benefit | P07 | BR-07 | Must | 4 | Yes |
| US-H4 | Grant and revoke permission to use data | P08 | BR-08 | Must | 4 | Yes |
| US-K3 | Look up verified precedents | P05 | BR-09 | Should | 4 | Yes |
| US-K4 | Record processing time | P05 | BR-10 | Could | 4 | Partial |

US-M3 supports the main flow. AC-M3.2 has no on-screen action to confirm a match yet.

#### F.5.5. MVP Coverage & Implementation Status

Of the 20 user stories, 17 have a working main flow and 3 are partially implemented. “Có” (Yes) means the flow works in the MVP and has related automated tests. Actual users have not yet carried out acceptance testing.

**Table 92.  Three partially implemented stories**

| Code | Implemented | Extension | Interim approach in the MVP |
|---|---|---|---|
| US-K2 | Each case handoff requires a recipient, a deadline and a note. There is an internal handoff register. Cases can be exported individually with buyer data masked. | A consolidated handoff record for items carried forward to the next period. Block handoff for the entire period if any case lacks an owner or a deadline (AC-K2.2). | Khoa reviews each open case. |
| US-V1 | The request specifies the supporting documents, purpose and deadline. An approver is assigned. | Operations responds directly in the system. | Operations responds outside the system and Mai enters the result. |
| US-K4 | Timestamps for opening, submission, return and closure. | Automatically measure active processing time in minutes and compile statistics on reasons for returns. | Measure manually during the pilot. |

One criterion in a story marked “Có” (Yes) is not yet fully met in the MVP. AC-M3.2: Mai cannot yet confirm a match directly on screen. She must reload the source with enough data to distinguish between the two orders.

Functions the team decided not to implement are listed in section 4.5. Test evidence for each story is in section B.5.

### F.6. Use Cases, User Stories & Acceptance Criteria

#### F.6.1. Actors & System Boundary

**Table 93.  System actors**

| Actor | Use case | Boundary |
|---|---|---|
| Mai, sales accountant | UC01–UC07, UC10 | Primary actor. Creates cases and records partner responses. |
| Khoa, general accountant | UC04, UC05, UC06, UC10 | Perform independent checks, accept handoffs and resolve ledger mismatches. |
| Hà, business owner | UC05, UC08, UC09 | Sign, select channels, grant and revoke data access. |
| Channel operations | UC07 | Respond to requests for supporting documents. MVP: outside the system. |
| AI service | UC03 | Supporting system. No authority to approve, transfer funds or post ledger entries. |

Marketplaces, carriers, payment gateways and banks do not interact directly with the MVP. Mai records their responses in UC06. Transferring funds, submitting disputes and posting ledger entries fall outside the system boundary.

#### F.6.2. Use Case Diagram

![Figure 4.  Finora use cases and system boundary](diagrams/06-use-case.png)

*Figure 4.  Finora use cases and system boundary*

UC04 handles exceptions after assessment. UC05, UC07 and UC10 run only when the conditions shown in the diagram are met. UC11 applies to every use case involving data access.

#### F.6.3. Use Case Specifications

Common preconditions for actions in Finora: the user has signed in and selected the correct business and cut-off date in accordance with R01. UC11 runs before any data access.

<a id="uc01"></a>

#### UC01. Reconcile and forecast amounts receivable

**Actors and objective.** Mai. Know how much is due for each order, when it is due and whether it has been received in full.

**Preconditions.** Orders, payments, payout statements, bank statements, contracts and ledger data for the period have been loaded.

**Main flow.** 1. Mai selects the period and channel. 2. The system checks the data sources for completeness. 3. It calculates the net amount, due date and end date of the grace period. 4. It matches orders, settlement batches, bank records and ledger entries in both directions. 5. It separates matched orders, pending orders and exceptions.

**Alternative flows.** 2a. An account, settlement batch or contract is missing: record the missing source and draw conclusions only where there is evidence. 4a. A bank credit matches multiple orders: leave it unallocated and assign someone to verify it.

**Result.** Each order has a status and either an amount or a reason for leaving the amount blank.

**Related use cases.** US-M1, US-M2, US-M3. R01–R05.

<a id="uc02"></a>

#### UC02. Process the priority queue

**Actors and objective.** Mai. Know which tasks to tackle first each day.

**Preconditions.** UC01 has produced results for the current data run.

**Main flow.** 1. The system removes legitimately pending amounts from the queue. 2. It prioritises customer funds, then cases at risk of losing the right to respond, then other cases. 3. Mai filters by party, age of receivable, person responsible or cause. 4. Mai opens a case.

**Alternative flows.** 2a. The response deadline is unknown: move the case to the top of the deadline group with the task “hỏi hạn ngay” (ask for the deadline immediately). 4a. The case contains an exception that needs explaining: extend to UC03.

**Result.** Cases are opened in the correct order of priority based on risk and deadlines.

**Related use cases.** US-M4. R07.

<a id="uc03"></a>

#### UC03. Investigate exceptions

**Actors and objective.** Mai, AI Service. Understand what caused the mismatch and which supporting documents are still missing.

**Preconditions.** The rules have locked the amount. The supporting documents are within the permitted scope and buyer data has been masked.

**Main flow.** 1. The system gathers the relevant supporting documents. 2. The AI presents hypotheses, cites sources, identifies counter-evidence and lists what is missing. 3. The validator rechecks amounts, key dates, document codes and scope. 4. Mai reads the results and opens the original supporting documents.

**Alternative flows.** 2a. The AI does not respond: display the results from the rules and a manual check form. 3a. An assessment cites the wrong source or falls outside the permitted scope: invalidate it and record the reason. 2b. There is a relevant precedent: extend to UC10.

**Result.** Each finding has a level of certainty: verified, suspected or unclear.

**Related use cases.** US-M7. R06, R09.

<a id="uc04"></a>

#### UC04. Act on investigation results

**Actors and objective.** Mai, Khoa. Turn a finding into a task with an assigned person, a deadline and closure conditions.

**Preconditions.** Results are available from UC03 or from the rules.

**Main flow.** 1. Mai confirms, amends or rejects the result. 2. The system checks the evidence and the right to make a request. 3. Mai determines who bears the obligation. 4. Mai selects a course of action from the list. 5. The system prepares a draft or schedules a check.

**Alternative flows.** 1a. An amendment or rejection has no reason: do not save it. 2a. Insufficient evidence: allow only a request for supporting documents with a claim amount of VND 0 and extend to UC07. 4a. The deadline has not passed: schedule a check and do not send a request. 4b. The mismatch is confined to the ledger: Khoa prepares a book correction request.

**Result.** Each obligation has exactly one active course of action.

**Related use cases.** US-M5, US-M6, US-M8, US-M9, US-K1. R03, R05–R08, R13.

<a id="uc05"></a>

#### UC05. Approve and hand off a request

**Actors and objective.** Mai, Khoa, Hà. Sign the correct content within their authority and hand it off once.

**Preconditions.** An accountant has confirmed the cause if the request involves money or a book correction. The draft has sufficient supporting evidence and remains valid for the current data version.

**Main flow.** 1. The approver opens the request to review the action, amount, supporting evidence and unresolved points. 2. The system determines how many signatories are required. 3. The approver signs. 4. Once all required signatures are in place, the system rechecks the sources, permissions and confirmation of the cause. 5. The system simulates the handoff and generates one receipt.

**Alternative flows.** 3a. Returned for revision: Mai revises the request and submits a new version. 3b. Rejected: record the reason, stop the request and leave the obligation open. 3c. Duplicate signatory or incorrect signing order: the signature is not accepted. 4a. The sources, permissions or cause have changed: previous signatures are no longer valid. Confirmation and approval are required again. 5a. Duplicate submission: return the same receipt.

**Result.** A handoff receipt is available. No refund or recovery has yet been recorded as completed.

**Related use cases.** US-H2. R08.

<a id="uc06"></a>

#### UC06. Track responses and outstanding amounts

**Actors and objective.** Mai, Khoa. Track each amount until there is evidence of execution.

**Preconditions.** The request has been handed off or the case has an outstanding balance.

**Main flow.** 1. Mai records the partner’s response. 2. The system checks the evidence of execution. 3. Deduct the amount already settled and leave the balance open. 4. Assign a person and set a date for the next check. The system automatically rechecks on that date. 5. Close each obligation once there is sufficient evidence. Khoa receives the cases that remain open.

**Alternative flows.** 1a. The partner refuses or requests additional supporting documents: return to UC03. 1b. No response: send a reminder and escalate. 5a. A transaction is reversed after closure: reopen only the amount reversed.

**Result.** The outstanding amount always matches the evidence of execution.

**Related use cases.** US-M10, US-K2, US-K4. R12, R13. Existing functionality and extensions: section 8.8.

<a id="uc07"></a>

#### UC07. Obtain additional supporting documents

**Actors and objective.** Channel operations staff and Mai. Obtain the right supporting documents for the stated purpose by the deadline and record the outcome.

**Preconditions.** The VND 0 request for supporting documents has been approved by one person.

**Main flow.** 1. Operations staff review the request: the documents required, what they need to prove and the deadline. 2. Obtain the documents from the marketplace, carrier or shop. 3. Mai enters the response and supporting documents. 4. The system recalculates the affected amounts.

**Alternative flows.** 2a. Documents cannot be obtained: record the reason and who decides the next step. Do not automatically proceed to a monetary claim.

**Result.** The case has new supporting evidence or retains its status as requiring verification.

**Related use cases.** US-V1. R13.

<a id="uc08"></a>

#### UC08. View channel metrics and recommendations

**Actors and objective.** Hà. Identify which channels to keep, change, add or drop.

**Preconditions.** Reconciliation data is available for the period. Hà has business owner permissions.

**Main flow.** 1. Hà selects the business, period and channel. 2. The system displays the rate, numerator, denominator and exclusions. 3. Hà opens the underlying list of orders. 4. Hà reviews the recommendation, the closest VPBank alternative and the conditions for switching.

**Alternative flows.** 2a. Empty sample: display “chưa tính được” (cannot yet be calculated) and an observation count of 0. 4a. Missing quote: recommend keeping the channel subject to conditions and specify which quote to request.

**Result.** Hà has a recommendation with a rationale and a review date.

**Related use cases.** US-H1, US-H3. R10, R11.

<a id="uc09"></a>

#### UC09. Manage data use permissions

**Actors and objective.** Hà. Allow revenue data to be used only for purposes she has agreed to.

**Preconditions.** Hà owns the business. By default, no purpose has been authorised.

**Main flow.** 1. Hà selects a purpose. 2. Preview the list of data fields. 3. Grant permission. 4. The system records who granted permission, when, for what purpose and under which version.

**Alternative flows.** 3a. Withdraw permission: block the next use immediately. 3b. Grant permission again: create a new version rather than restoring the old one.

**Result.** Permission can be checked for validity each time the data is used. Reconciliation is unaffected.

**Related use cases.** US-H4. R09.

<a id="uc10"></a>

#### UC10. Look up verified precedents

**Actors and objective.** Khoa and Mai. Identify recurring errors without misapplying previous conclusions.

**Preconditions.** The same business has closed cases with sufficient supporting documents.

**Main flow.** 1. The system filters for the same partner, cause and handling step. 2. Include only cases verified within 30 calendar days. 3. Show the original cases and flag recurrence if there are two or more cases. 4. Khoa opens the original case for comparison.

**Alternative flows.** 2a. Exclude cases involving a different business or step, cases older than 30 days and cases verified after the point in time being viewed.

**Result.** Precedents are suggestions. The new case still needs its own supporting documents.

**Related use cases.** US-K3. R13.

<a id="uc11"></a>

#### UC11. Check scope and mask data

**Actors and objective.** The system, called from all other use cases. Prevent data disclosure across businesses and protect buyer data from disclosure.

**Preconditions.** There is a request to view or search data, export a file or call AI.

**Main flow.** 1. Check that the user has access rights for the business. 2. Check the purpose and consent version if revenue data is being reused. 3. Mask the buyer’s name, phone number and address. 4. Return the data and log the action.

**Alternative flows.** 1a. Outside the permitted scope: deny the request and return no data. 2a. Consent withdrawn or incorrect version: deny the request and log the action.

**Result.** Only masked data within the permitted scope is used.

**Related use cases.** US-H5. R01, R09.

#### F.6.4. Sales Accountant User Stories

Each card is a branch of the requirements tree. User stories follow the Agile template “As a, I want, so that”. Acceptance criteria are written in Gherkin: Given sets the context, When describes the action and Then specifies a verifiable outcome. Examples lists the sets of values to substitute into the \< \> placeholders. Each row is a separate test case. Testers use the acceptance criterion (AC) code to name the test case. Figures come from the simulation package [2] unless otherwise noted.

Requirements common to all cards. From a report, users can open the order list, trace an order back to the original event and return with the same filters applied. Before signing, the approver sees the reason, risks, supporting documents and outstanding questions. Rejection requires a reason. Each handoff can be looked up using its receipt. Each change links to the previous version. Post-processing summaries must preserve the snapshot taken at the cut-off time.

<a id="us-m1"></a>

#### US-M1. Determine the amount due and the date payment is due

**Problem.** P03, P04. Mai does not know how much the partner owes after fees or from what date payment is considered late.

**Priority.** Must · BR-01 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to see the net amount and payment due date for each order, together with the formula and contract version used, **so that** I know when to request more supporting documents and submit a claim only for the outstanding amount once the grace period has expired and there is sufficient evidence.

**Business process.** Select the contract by transaction date → calculate each type of fee → apply the cut-off time and business calendar → return the net amount, payment due date and grace period end date, or the reason for leaving a field blank.

**Business rules.** R01 selects the cut-off point. R02 calculates the net amount using the applicable contract version, rounding each component. R03 calculates the payment due date and grace period end date. An official forecast is produced only once collection is confirmed.

**AC-M1.1 · Complete data**

```gherkin
Given a COD order for VND 436,000, with collection confirmed by the carrier and a fee of 1.5% plus VND 11,000
And the order was placed on 2 Sep 2026, a public holiday, and the payment term is 7 business days
When Mai opens the forecast for the order
Then the net amount is VND 418,460, payment is due on 14 Sep 2026 and the grace period ends on 15 Sep 2026
And the screen shows the formula, contract code and starting point for calculating the dates
```

**AC-M1.2 · Cut-off time boundary**

```gherkin
Given two identical transactions on a business day with a cut-off time of T
When one transaction is completed at T minus 1 second and the other at exactly T
Then the calculation for the first transaction starts on the original date
And the start date for the second transaction moves forward exactly once to the next business day
```

**AC-M1.3 · Collection not yet confirmed**

```gherkin
Given a COD order for which the carrier has not yet confirmed collection
When the system produces a forecast
Then the net amount and payment due date are left blank with the reason “chưa xác nhận thu” (collection not yet confirmed)
And the system does not create an amount to claim
```

**Verification.** Case A. ORD-00047, PAY-000045, CTR-0211. Tests T01, T02, T03 (ORD-02400). Screen M07.

<a id="us-m2"></a>

#### US-M2. Two-way matching

**Problem.** P02. The settlement batch total may match even when an order is missing or errors on two orders offset each other.

**Priority.** Must · BR-02 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to match orders to bank statements and bank statements back to orders, **so that** I can identify underpaid orders even when the settlement batch total matches.

**Business process.** List eligible orders from the sales source → match payout statement lines, settlement batches and bank credits → check in reverse for lines not linked to an order → retain conflicts.

**Business rules.** R04 matches within the same business, checking each line and also working back from the bank. R05 keeps shortfalls and overpayments separate, without offsetting one order against another.

**AC-M2.1 · Missing order**

```gherkin
Given the carrier has confirmed collection for an order and the grace period has expired
And the order does not appear on any payout statement
When Mai runs the matching process
Then the order appears on the “vắng trên bảng kê” (missing from the payout statement) exception list with the carrier’s name
```

**AC-M2.2 · Offsetting masks a mismatch**

```gherkin
Given two orders with expected payments of VND 200,000 and VND 300,000
And the settlement batch pays VND 180,000 and VND 320,000 respectively, with the total still at VND 500,000
When Mai opens the settlement batch whose total matches
Then the system shows one order underpaid by VND 20,000 and one overpaid by VND 20,000
And no claim against the partner is created without evidence that the partner still owes money
```

**AC-M2.3 · Replayed rows**

```gherkin
Given two settlement rows with the same ID and content <so sánh>
When the system matches the data
Then the system <kết quả>
Examples (comparison · result):
identical · counts the amount only once
different · retains both rows and refers them for verification
```

**Verification.** Tests T04, T05. Screens M01, M02.

<a id="us-m3"></a>

#### US-M3. Handle unidentified bank credits

**Problem.** P06. A bank credit matches the amount of several orders. Allocating it incorrectly misstates receivables and results in a customer being asked to pay again.

**Priority.** Must · BR-02 · MVP: Main flow available. AC-M3.2 does not yet support on-screen match confirmation. Mai reloads the source data with additional information to distinguish between the two orders

> **As a** sales accountant (Mai), **I want** to see which orders could match a bank credit and leave the credit unallocated when there is insufficient evidence, **so that** I do not allocate it incorrectly or send payment reminders to customers who have already paid.

**Business process.** Find credits for the same amount from creation date D to D+5 → check uniqueness in both directions → make the initial match or leave the credit unallocated → if the allocation in the books is incorrect, submit a correction under R08.

**Business rules.** R04 considers only candidates from D to the end of D+5 calendar days and requires uniqueness in both directions. R05 leaves any unidentified amount unallocated. R08 requires two signatories to correct an allocation already recorded in the books.

**AC-M3.1 · Two orders match**

```gherkin
Given VND 120,000 is due on each of voucher X01 and order W02
And the bank statement shows only one credit of VND 120,000 with no clear purpose
When the system searches for candidates
Then it retains VND 240,000 in receivables and leaves VND 120,000 unallocated
And it suspends payment reminders for both amounts and assigns someone to verify the credit
And the cause remains classified as “nghi vấn” (suspected), not recorded as a verified loss
```

**AC-M3.2 · Initial match**

```gherkin
Given VND 120,000 remains due on each of X01 and W02
And the credit of VND 120,000 has not been recorded against either order in the books
And Mai adds evidence clearly linking the credit to X01
When Mai confirms the match
Then VND 0 remains due on X01 and VND 120,000 remains due on W02
```

**AC-M3.3 · Incorrect allocation already recorded in the books**

```gherkin
Given the credit of VND 120,000 has been recorded against W02 in the books
And new evidence proves that the credit belongs to X01
When Mai submits an allocation correction
Then the request requires signatures from two different people
And no new payment is recorded, and the case closes only once the correcting entry has been posted
```

**AC-M3.4 · Outside the date range**

```gherkin
Given four credits for the same amount on D−1, D, D+5 and D+6
When the system searches for candidates
Then only the credits on D and D+5 are considered
```

**Verification.** Tests T04, AI-T5 to AI-T8. X01 and W02 are illustrative examples in S1, Table 27. They are not in the data package.

<a id="us-m4"></a>

#### US-M4. Prioritise the queue by risk and deadline

**Problem.** P01, P05. High-value cases are often handled first, while small amounts owed to customers or cases nearing their dispute deadlines are overlooked.

**Priority.** Must · BR-03 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to open a list prioritised by money owed to customers, then response deadline and only then by value, **so that** I deal first with cases where customers could suffer a loss or the right to dispute could lapse.

**Business process.** Set aside amounts legitimately pending → money owed to customers → risk of losing the right to respond → other cases. Within each group: unknown deadlines first, then earliest deadline, highest value and case ID.

**Business rules.** R07 prioritises money owed to customers regardless of the amount, followed by cases where the right to respond could lapse within 2 business days, then other cases. Within each group: unknown deadlines first, then earliest deadline, highest value and case ID.

**AC-M4.1 · Money owed to customers first**

```gherkin
Given one case where a customer is still owed a refund of VND 1 and one where a partner owes VND 5,000,000
When Mai opens the queue
Then the case involving money owed to the customer comes first
```

**AC-M4.2 · Deadline alert threshold**

```gherkin
Given the cut-off date is 2 Dec 2026
And two penalties have response deadlines of 4 Dec and 7 Dec 2026
When the system checks whether to issue alerts
Then only the penalty with the 4 Dec deadline receives the “sắp hết hạn” (deadline approaching) alert
```

**AC-M4.3 · Unknown deadline**

```gherkin
Given no information is available on the deadline for disputing a penalty
When the case enters the queue
Then the case comes first in the response deadline group with the action “hỏi hạn ngay” (ask for the deadline immediately)
And it must not be placed in the group awaiting a scheduled date
```

**Verification.** Test T15. Screen M01.

<a id="us-m5"></a>

#### US-M5. Submit a trace request for overdue COD payments

**Problem.** P04. The carrier has collected payment from the customer but has not yet paid out. Mai may claim the full gross amount or submit a claim after the carrier has already transferred the money.

**Priority.** Must · BR-04 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to submit a trace request to the right carrier for the net amount after fees, with evidence of collection, **so that** the carrier can process it immediately and I do not claim the wrong amount.

**Business process.** Confirm that the carrier has collected payment → wait until the grace period has expired → look for the settlement batch and bank credit → calculate the outstanding net amount → prepare a draft under US-M9.

**Business rules.** R03 allows claims only after the grace period expires. R05 sets the claim amount at the outstanding net amount after fees. R06 identifies the carrier as the point of contact and requires confirmation of collection.

**AC-M5.1 · Overdue, no payment found**

```gherkin
Given JNT collected VND 436,000 and the grace period expired on 15 Sep 2026
And there is no corresponding settlement batch or bank credit by the cut-off date of 2 Dec 2026
When Mai prepares a trace request
Then the draft identifies JNT as the party holding the funds and requests VND 418,460
And the amount is not recorded as recovered
```

**AC-M5.2 · The carrier reports that it has transferred the funds**

```gherkin
Given the carrier shows the status “đã chuyển” (transferred) but there is no bank credit
When Mai opens the case
Then the action is to request the settlement batch ID, destination account and transfer date, with a claim amount of VND 0
And the draft claim for VND 418,460 cannot be submitted for approval
```

**Verification.** Case A. ORD-00047, SHP-000003. Test AI-T9. Screens M01, M07.

<a id="us-m7"></a>

#### US-M7. Evidence-based investigation

**Problem.** P03, P08. Mai has to read many supporting documents herself to understand the mismatch and can easily be persuaded by a plausible but incorrect explanation.

**Priority.** Must · BR-05 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to receive hypotheses about the cause, with sources, counter-evidence and a list of missing supporting documents, **so that** I know why there is a difference and what else to ask before making a decision.

**Business process.** The rules lock the amounts → AI reads authorised supporting documents → AI presents hypotheses, cites sources and identifies counter-evidence and missing evidence → the output is checked → Mai assesses it under US-M9.

**Business rules.** R06 retains the cause code subject to the evidence requirements. R09 allows AI to read only authorised supporting documents, requires source citations and invalidates any assessment that fails validation.

**AC-M7.1 · Insufficient evidence**

```gherkin
Given the marketplace has deducted a penalty of VND 15,000 and the applicable terms, time of handoff to the carrier and dispute deadline are not yet available
When Mai requests an investigation
Then the result states “chưa đủ căn cứ” (insufficient evidence) and lists the three missing supporting documents
And the amounts calculated by the rules remain unchanged: VND 131,100 received, VND 15,000 requiring explanation
```

**AC-M7.2 · Incorrect AI conclusion**

```gherkin
Given AI uses the fact that the customer received the goods early to conclude that the marketplace wrongly imposed the penalty
When the validator checks the assessment against the supporting documents
Then the assessment cannot be used as the basis for a claim
And the screen makes clear that the time the customer received the goods does not establish when they were handed over to the carrier
```

**AC-M7.3 · AI unavailable**

```gherkin
Given the investigation encounters <lỗi>
When Mai opens the investigation section
Then the AI section is disabled with the reason <lý do hiện>
And Mai can still view the amounts calculated by the rules, the supporting documents and the manual check form
Examples (error · reason displayed):
connection lost · AI not responding
assessment without source citations · insufficient evidence
citation from another business’s supporting documents · outside authorised scope
```

**Verification.** Cases D, H. ORD-00655, STL-00513-006, BNK-000518, CTR-0128. Tests T12, AI-T1 to AI-T4, AI-T9 to AI-T11. Screen M04.

<a id="us-m9"></a>

#### US-M9. Choosing how to act on investigation results

**Problem.** P03, P05, P08. The investigation is complete but no one decides what to do next. The case goes no further than an explanation, and the amount remains outstanding.

**Priority.** Must · BR-11 · MVP: Yes

> **As a** sales accountant (Mai), **I want** to confirm, amend or reject the investigation result and then choose a course of action with an assigned owner, a deadline and closure conditions, **so that** each finding leads to a specific task rather than just an explanation.

**Business process.** Assess the result → check that there is sufficient evidence and the right to act still applies → determine who owes the obligation → choose an action → prepare a draft or schedule a check.

**Business rules.** R13.1 requires a reason to be recorded for any amendment or rejection. The cause must be confirmed before signing a request for payment or a book correction. R13.2 requires one course of action per obligation. R13.3 blocks requests for payment when evidence is insufficient. See Figure 5 and Table 104.

**AC-M9.1 · Sufficient evidence**

```gherkin
Given the investigation into ORD-00373 has confirmed an overcharge of VND 931,000 on PAY-000369
And there is no refund instruction yet, the supporting documents are complete and the right to act still applies
When Mai selects “hoàn khách” (refund customer)
Then the system prepares a draft for VND 931,000 with the reason, supporting documents, approver and closure conditions
And the draft links to the correct version of the investigation result
And the draft can be signed only after a named accountant confirms the cause based on the current evidence
```

**AC-M9.2 · Insufficient evidence**

```gherkin
Given the marketplace has deducted a penalty of VND 15,000 on ORD-00655
And the investigation result states that the applicable terms and time of handoff to the carrier are missing
When Mai chooses a course of action
Then only the “xin chứng từ” (request evidence) option may be submitted, with a value of VND 0
And the request specifies the recipient, the evidence required and the deadline
And VND 15,000 is still shown as the amount in question
```

**AC-M9.3 · Mai disagrees**

```gherkin
Given the AI suggests a cause that Mai considers incorrect
When Mai selects <đánh giá> (assessment) and records her reason
Then the system records the person, time and reason, and the case proceeds to <bước tiếp>
And the amount calculated by the rules remains unchanged
Examples (assessment · next step):
sửa (correct) · select a course of action based on Mai’s corrected cause
bác bỏ (reject) · switch to manual review
```

**AC-M9.4 · Missing reason**

```gherkin
Given Mai has selected “sửa” (correct) or “bác bỏ” (reject) and left the reason blank
When Mai saves her assessment
Then the system does not save it and asks her to enter a reason
```

**AC-M9.5 · No action required**

```gherkin
Given the funds, obligations to the customer and books all match, with complete supporting evidence
When Mai selects “đóng” (close)
Then the case closes with the reason and evidence attached
And the case reopens if new data contradicts the conclusion
```

**Verification.** Cases B, D, E, H. Tests T10, T12, AI-T1 to AI-T4. Screens M04, M05.

<a id="us-m10"></a>

#### US-M10. Follow up until there is an outcome

**Problem.** P05. The partner promises to pay or makes a partial payment. The case is closed too early and no one follows up on the balance.

**Priority.** Must · BR-11 · MVP: Yes (Mai contacts the partner herself and records the response, see section 8.8)

> **As a** sales accountant (Mai), **I want** to record the partner’s response and see the outstanding balance, the person responsible and the next review date, **so that** I can follow up until the funds arrive or there is a clear reason to close the case.

**Business process.** Hand off → record the response → reduce the balance only on evidence of fulfilment → assign responsibility for the outstanding balance and retain the original deadline → close or reopen.

**Business rules.** R13 reduces the balance only on evidence of fulfilment and assigns responsibility for the outstanding balance, as set out in Table 107. MVP: Mai enters the response and contacts the partner herself. The system queues the reminder task.

**AC-M10.1 · Partial payment**

```gherkin
Given the partner agrees to pay VND 100,000 in compensation and the bank has credited only VND 60,000
When Mai records the evidence
Then the outstanding balance is VND 40,000, with the same deadline and person responsible
And the case cannot be closed
```

**AC-M10.2 · Refusal**

```gherkin
Given the partner refuses and provides a reason or new evidence
When Mai records the response
Then the case returns to the investigation stage with the new evidence
And the outstanding obligation and the history of previous requests remain unchanged
```

**AC-M10.3 · No response**

```gherkin
Given 5 business days have passed since handoff without a response
And the contractual deadline has not fallen earlier
When the system checks the schedule
Then the case enters the queue with the task “nhắc đối tác” (remind the partner) and the name of the escalation recipient
```

**AC-M10.4 · Transaction reversal**

```gherkin
Given the case was closed on the basis of a bank credit of VND 60,000
When that credit is reversed
Then the case reopens for exactly VND 60,000 and retains the previous closure history
```

**Verification.** Case E. Tests T08, T10. Screen M06.

#### F.6.5. General Accountant User Stories

<a id="us-k1"></a>

#### US-K1. Resolve differences that arise only in the books

**Problem.** P06. The funds have arrived in full but the books still show an outstanding receivable. Claiming more would be wrong. Ignoring the difference would mean closing the books with an error.

**Priority.** Must · BR-06 · MVP: Yes

> **As a** general accountant (Khoa), **I want** to see separately the cases where the funds are correct but the books are not, together with the journal entries to review, **so that** I can correct the right entries and no one makes a further claim for payment.

**Business process.** Funds match, books differ → identify the incorrect field and account → prepare an adjustment request → two different people sign → post to the books outside Finora → check again.

**Business rules.** R05 separates differences in funds from differences in the books and checks both the receivables and payables subledgers and the general journal. R08 requires two people to sign every book correction request, regardless of the amount.

**AC-K1.1 · Unrecorded fee**

```gherkin
Given the customer pays VND 116,000, the bank receives VND 113,958 and the valid fee is VND 2,042
And the books show a fee of VND 0, leaving an outstanding receivable of VND 2,042
When Khoa opens the case
Then the cash difference is VND 0 and the ledger mismatch is VND 2,042
And the proposed action is to submit a book correction for two people to sign, with no claim for payment
```

**AC-K1.2 · Only the general journal is incorrect**

```gherkin
Given the subsidiary ledger is correct but the entry in the general journal uses the wrong account
When the system checks the ledgers against each other
Then the ledger mismatch case remains open even though the subsidiary ledger matches
```

**Verification.** ORD-00315, PAY-000310. Tests T07, T08. Screen M05.

<a id="us-k2"></a>

#### US-K2. Take over open items at handoff

**Problem.** P05, P06. When responsibility changes hands or a new accounting period starts, the reasons and deadlines for outstanding items are lost. Supporting documents have to be located again from scratch.

**Priority.** Must · BR-11 · MVP: Partial

> **As a** general accountant (Khoa), **I want** to receive a list of open items with the amount, reason, person responsible, deadline and supporting documents for each, **so that** I can explain the balance carried forward without having to ask Mai again.

**Business process.** Filter for cases open on the cut-off date → export the cases for handoff → the recipient can see what was done previously.

**Business rules.** R13 requires each open item to have a person responsible, a deadline and conditions for closure. The MVP requires a recipient, a deadline and a note when each case is handed off. There is no consolidated period-end handoff record yet, and the MVP does not yet block handoff for the entire period as required by AC-K2.2.

**AC-K2.1 · Complete handoff information**

```gherkin
Given a case has an open balance of VND 40,000 after the partner makes a partial payment
When Mai exports the case for Khoa
Then the case includes the original amount, amount received, open balance, reason, person responsible, deadline and supporting document ID
And buyer data is masked
```

**AC-K2.2 · Missing person responsible or deadline**

```gherkin
Given an open case has no person responsible or no date for the next check
When Mai marks the case as handed off
Then the system requires the missing details before recording the handoff and blocks the period-end handoff until every open case has them
```

**Verification.** Tests AC-K2, T08 (open balance section). Screen M06.

<a id="us-k3"></a>

#### US-K3. Look up verified precedents

**Problem.** P05. Someone taking over the work does not know whether this partner has made a similar error before or how it was resolved.

**Priority.** Should · BR-09 · MVP: Yes

> **As a** general accountant (Khoa), **I want** to see similar verified cases within the same business, **so that** I can spot recurring errors early without misapplying an earlier conclusion.

**Business process.** Filter by the same business, partner, cause and step → include only cases verified within 30 calendar days → show the source. When AI cannot match a payment received: Mai identifies the correct order and the clues that distinguish it → Finora restates the explanation and works through the same order again → Mai confirms the lesson before it is used for the next order.

**Business rules.** R13, section 8.9. Count only verified cases within the same business involving the same partner, cause and processing step. A precedent does not replace evidence for the new case.

**AC-K3.1 · Recurring error**

```gherkin
Given two separate cases involving the same partner, cause and processing step were verified on 17 Sep and 14 Oct 2026
When Khoa opens a similar case on 14 Oct 2026
Then the system displays “lỗi có dấu hiệu lặp” (signs of a recurring error) and links to the two original cases
And it does not count the amounts from those two cases again
```

**AC-K3.2 · Conditions not met**

```gherkin
Given there is already one similar case and the second case is <khác biệt>
When the system checks for a recurring error
Then the second case is not counted and no alert is issued
Examples (differences):
belongs to a different business
involves a different processing step
was verified outside the 30-calendar-day window
was verified after the point in time being viewed
```

**AC-K3.3 · Learning from an explanation**

```gherkin
Given Mai has matched a payment that AI left open and recorded that “chốt live” (order placed during a livestream) refers to a purchase made during a livestream, with the code LV in the note
When Mai confirms the lesson and opens the next order with the same notation
Then the Investigation Agent proposes a match based on the lesson and cites evidence from the new order
And the proposal still awaits Mai’s confirmation and the balance remains unchanged
```

**AC-K3.4 · Stop using a lesson after rejection**

```gherkin
Given the Investigation Agent has used a lesson to reach a conclusion
When Mai rejects the conclusion and records the reason
Then the lesson is not loaded for the next order
And it can only be used again once someone has revised it and confirmed the new version
```

**Verification.** Case I. ORD-00394, ORD-01107, simulated verification dates. Hard cases L1–L6 in datasets/hard-cases.

<a id="us-k4"></a>

#### US-K4. Record processing time

**Problem.** P05. The business does not know which steps account for the reconciliation effort, so it cannot demonstrate whether continued use is justified.

**Priority.** Could · BR-10 · MVP: Partial

> **As a** general accountant (Khoa), **I want** to see processing times and why cases were returned, **so that** I know which step needs improvement.

**Business process.** Record when each case is opened, submitted, returned and closed → separate active processing time from waiting time.

**Business rules.** R12 separates active processing minutes from waiting minutes. The MVP records a timestamp for each step. Active processing minutes are measured manually during the pilot.

**AC-K4.1 · Separate active processing time from waiting time**

```gherkin
Given a case is opened, submitted, returned once and then closed
When Khoa views the time report
Then active processing time and waiting time are shown separately
And reasons for return are counted by type
```

**Verification.** Measure in accordance with R12 during the pilot.

#### F.6.6. Business Owner User Stories

<a id="us-h1"></a>

#### US-H1. View metrics and trace the data to its source

**Problem.** P07. Hà receives several reports with different rates and does not know which orders each rate is based on.

**Priority.** Must · BR-07 · MVP: Yes

> **As a** business owner (Hà), **I want** to see the full payment and on-time payment rates, fees and open amounts by channel, and open the underlying list of orders, **so that** I can trust the figures before making a decision.

**Business process.** Select the business, period and channel → view the numerator, denominator and exclusions → open the list of orders → return with the same filters.

**Business rules.** R10 sums the numerators and denominators before dividing and reports exclusions separately. If the denominator is empty, the screen indicates that the rate cannot yet be calculated. The full payment rate and the full match rate are two different metrics.

**AC-H1.1 · Traceability to source**

```gherkin
Given MCH-011’s WEB channel has 28 orders, of which 26 are included in the standard denominator
When Hà opens the full payment rate
Then the screen shows 22/26, equivalent to 84.62%, along with the two excluded orders and the reasons for exclusion
And the full match rate of 20/28 is shown separately
```

**AC-H1.2 · Empty denominator**

```gherkin
Given a channel has no eligible orders in the period
When Hà opens the metric
Then the screen shows “chưa tính được” (cannot yet be calculated) and an observation count of 0
And does not show 0% or 100%
```

**Verification.** Case F. Appendix D. Test T13. Screen M09.

<a id="us-h2"></a>

#### US-H2. Approve the correct version within the limits of approval authority

**Problem.** P01, P08. Approvers sign based on accounts shared in messages, without knowing whether the evidence has changed or who is responsible.

**Priority.** Must · BR-06 · MVP: Yes

> **As a** business owner (Hà), **I want** to see the action, amount, evidence, unresolved points and previous signatory on one screen, **so that** I can sign in a few minutes and take responsibility for exactly what I reviewed.

**Business process.** Open the draft → check the version, permissions and threshold → sign, return or reject → once all required signatures are in place, perform a single simulated handoff.

**Business rules.** R08 and Table 112: the number of signatories depends on the total value and the impact on the books. Splitting is prohibited. The accountant signs first. The two signatories must be different people. If the evidence changes, fresh approval is required.

**AC-H2.1 · Number of signatories by threshold**

```gherkin
Given a proposal with <giá trị> and <sửa sổ>
When the proposal is submitted
Then the system requires exactly <number of signers> distinct signatories
Examples (value · book correction · number of signatories):
VND 1,000,000 · no · 1
VND 1,000,001 · no · 2
VND 999,999 · yes · 2
```

**AC-H2.2 · Duplicate signatory**

```gherkin
Given a proposal requires two signatures and Mai has provided the first
When Mai signs a second time using the same account, even if the display name has changed
Then the system rejects the second signature
```

**AC-H2.3 · Incorrect signing order**

```gherkin
Given a proposal requires two signatures and has none yet
When Hà signs before the accountant
Then the system rejects the signature and requires the accountant to sign first
```

**AC-H2.4 · Splitting to avoid the threshold**

```gherkin
Given an obligation of VND 1,200,000 with no book correction
When Mai submits two portions of VND 600,000 for the same action
Then the system assesses the total of VND 1,200,000 and requires two signatories
And a portion of VND 600,000 cannot be approved separately with one signature
```

**AC-H2.5 · Change in the basis for approval**

```gherkin
Given a proposal already has one signature
When the source, amount or signatory’s permissions change
Then the previous signatures are no longer valid and the proposal must be approved again
```

**AC-H2.6 · Single handoff**

```gherkin
Given the proposal has all the required valid signatures
When the handoff command is sent twice
Then the system returns the same simulated receipt
And it does not record a refund or recovery as completed
```

**Verification.** Case E. Test T10. Screens M05, M06.

<a id="us-h3"></a>

#### US-H3. Choosing payment collection channels based on net benefit

**Problem.** P07. Hà receives many service offers but does not know whether switching channels would pay off after deducting all costs.

**Priority.** Must · BR-07 · MVP: Yes

> **As a** business owner (Hà), **I want** a recommendation for each channel on whether to keep, switch, add or drop it, with a comparison against the closest VPBank alternative, **so that** I switch when it pays off and know which quotes are still missing.

**Business process.** Compare options using the same set of transactions → exclude options customers cannot use → calculate benefits less additional costs → provide a recommendation and a review date.

**Business rules.** R11 considers a switch only if customers can use the alternative, the business owner agrees and the benefit less all additional costs is greater than 0. If a quote is missing, the recommendation is to keep the channel subject to conditions.

**AC-H3.1 · Missing quote**

```gherkin
Given MCH-018 sells through WEB and COD and does not yet have an EcomPay quote
When Hà opens the recommendation
Then the recommendation is to keep the channels subject to conditions and identifies what needs checking immediately
And EcomPay is shown as an alternative for comparison, with no conclusion yet on whether it would pay off
```

**AC-H3.2 · Net benefit threshold**

```gherkin
Given the net benefits of switching channels are VND 0 and VND 1 respectively
When the system checks the conditions for switching
Then the VND 0 case does not meet the threshold
And the VND 1 case qualifies only for further consideration and does not automatically trigger a recommendation to switch
```

**Verification.** Case F. Test T14. Screen M09.

<a id="us-h4"></a>

#### US-H4. Granting and withdrawing consent to data use

**Problem.** P08. Revenue data provided for reconciliation may be used for other purposes without the business owner's knowledge.

**Priority.** Must · BR-08 · MVP: Yes

> **As a** business owner (Hà), **I want** to grant consent separately for each purpose, preview the data fields and withdraw consent at any time, **so that** my data is used only for purposes I have agreed to.

**Business process.** No consent by default → select a purpose → preview → grant consent and save the version → withdraw or renew consent to create a new version.

**Business rules.** R09 treats consent separately for each purpose, by business, version and time. Consent is checked again immediately before each use. Consent for reconciliation does not automatically authorise other uses.

**AC-H4.1 · Granting consent for one purpose**

```gherkin
Given no consent has been granted for any purpose
When Hà grants consent for financing_share
Then consent is in effect only for financing_share and has still not been granted for bank_service_offer
And the system records who granted consent, the time, the purpose and the version
```

**AC-H4.2 · Withdrawing consent**

```gherkin
Given Hà withdrew consent in version 2
When a request attempts to reuse version 1
Then the request is rejected and logged
And Mai can still carry out reconciliation as usual
```

**Verification.** Case G. Test T11. Screen M10.

<a id="us-h5"></a>

#### US-H5. Data protection and isolation

**Problem.** P08. Staff handling reconciliation may be responsible for several shops. Opening the wrong shop's records just once could expose revenue or customer data.

**Priority.** Must · BR-08 · MVP: Yes

> **As a** business owner (Hà), **I want** each person to see data only for the businesses assigned to them and buyer data to be masked at all times, **so that** I can delegate reconciliation with confidence.

**Business process.** Check access scope before every data retrieval, search, file export and submission of input to AI → mask identifiers → log the activity.

**Business rules.** R01 links all data to a business. R09 checks access scope before data retrieval, including access to historical records, exported files and cached data, and masks buyer data.

**AC-H5.1 · Outside the authorised scope**

```gherkin
Given Khoa is assigned to MCH-018 and MCH-011 but not MCH-025
When Khoa changes the ID in the URL, searches for data or exports a file for MCH-025
Then the system returns a 403 error and no data for MCH-025
```

**AC-H5.2 · Masking before submission to AI**

```gherkin
Given the supporting documents contain the buyer's name, phone number or address
When the system calls the AI, writes to the log or exports the case
Then those fields have already been masked
```

**Verification.** Cases G, H. Test T11. Screens M04, M10.

#### F.6.7. Channel Operations User Stories

<a id="us-v1"></a>

#### US-V1. Receiving requests for additional supporting documents

**Problem.** P03, P05. Operations staff receive vague requests such as “please check this penalty”, have to ask for clarification several times and miss the dispute deadline.

**Priority.** Must · BR-11 · MVP: Partial

> **As a** channel operations officer, **I want** to receive a request specifying which supporting documents to obtain, what they must prove and by when, **so that** I can obtain the right documents the first time and meet the partner’s deadline.

**Business process.** Mai selects “xin chứng từ” (request supporting documents) → one approver approves → operations receives details of what to obtain → Mai records the response and supporting documents → the system recalculates.

**Business rules.** R13 requires the request to specify the supporting documents, what they must prove and the deadline. A request for VND 0 requires one approver. MVP: operations responds outside the system and Mai enters the result.

**AC-V1.1 · Request details**

```gherkin
Given Mai has submitted a request for supporting documents for a VND 15,000 penalty and the request has been approved
When operations opens the request
Then the request lists three items to obtain: the applicable clause, the time of handoff to the carrier and the dispute deadline
And it specifies the order ID, the requester, the response deadline and the requested amount of VND 0
```

**AC-V1.2 · Supporting documents unavailable**

```gherkin
Given the marketplace responds that it cannot provide the time of handoff to the carrier
When Mai records that response
Then the case retains the status “cần xác minh” (verification required) and records the reason and who decides the next step
And the system does not automatically proceed to claim VND 15,000
```

**Verification.** Case D. Tests AC-V1, AI-T1 to AI-T4 (the part with sufficient evidence). Screens M04, M06.

### F.7. Business Rules & Parameters

#### F.7.1. Business Rule Framework

Under section 9 of the case brief [1], published official clarifications take precedence, followed by the case brief and the data package. Where anything is unclear, record the assumption and its scope of impact. Update the test cases when new clarifications are issued.

**Table 94.  Order of precedence of rule sources**

| Order | Source | Applies to |
|---|---|---|
| 1 | Official clarifications from the organisers | All rules for which clarifications have been published. |
| 2 | Case brief [1], including Appendix A and section 6.4 | R01–R03, the threshold for two approvers and data protection principles. |
| 3 | Data package [2] | Rounding method, contracts, calendars and 22 cause codes. |
| 4 | The team's proposal | Data matching, conflicting sources, internal thresholds and reminder schedules. |

R01–R03 follow Appendix A of the case brief [1] and the organisers’ data conventions [2]. The team proposes additional choices for data matching, conflicting sources and internal thresholds. Internal parameters must be reviewed before use outside the simulated environment.

All rules follow three design principles.

- **Evidence-based.** Do not draw conclusions from descriptions, order IDs or row order.

- **Versioned.** Each result records the contract, source and timestamp used.

- **Know when to stop.** If evidence is insufficient, leave the field blank and record the reason. Do not substitute 0.

The currency is VND. All times use the Vietnam time zone.

#### F.7.2. Data Scope & Cut-off Rules (R01)

Appendix A of the case brief [1] sets the cut-off at 23:59:59 on 2 Dec 2026, Asia/Ho_Chi_Minh.

- **Source tagging.** Each row includes the merchant, account, source, row key, business event timestamp, data version and coverage.

- **Bank date.** Use the bank posting date for bank statements. Do not use rows after the cut-off to explain earlier events retrospectively.

- **Missing data.** Flag data with missing timestamps or unclear coverage. Do not conclude that a payment has not been made solely because a file is missing.

- **Payout statements without individual row dates.** Use the linked settlement batch and record the limitation.

- **Evidence of receipt of funds.** Evidence of a credit or a valid offset against the specific obligation is required. Receipt in a wallet and receipt in a bank account are two distinct states.

#### F.7.3. Contractual Net Calculation (R02)

Apply Appendix A of the case brief [1] and the rounding method in the data package [2].

**Formula.** Contractual net amount (net) = seller basis + marketplace subsidy + customer-paid shipping − processing fee − commission − payout deductions − merchant-paid shipping.

##### F.7.3.1. Contract Selection

Select the contract that matches the merchant, provider and payment method and whose validity period includes the transaction date, with both endpoints inclusive. A blank end date means the contract remains in force. If terms are missing or overlap, request verification unless selecting a card route. Terms that AI extracts from contract files may be used only for procedural guidance and only after the business owner approves them. Fee rates used in calculations come from the contract table in the data package.

**Card route selection.** Check both the fee on the settlement row and the card transaction fee. If both results uniquely identify the same route, or only one source identifies a route, use that route and retain any difference between the sources for investigation. If the two sources indicate different routes or neither identifies a route, apply the domestic rate under Appendix A of the case brief [1] if there is exactly one domestic fee schedule. Record the assumption and request evidence of the route before making a claim. The team chose this conflict resolution rule.

##### F.7.3.2. Seller Basis & Customer Payment

- **Seller basis** equals GMV less the merchant discount.

- **Amount payable by the customer** equals the seller basis less the platform discount plus customer-paid shipping.

- If two calculations for the same field conflict, retain the evidence and withhold any conclusions that depend on that field.

For multiple payments, allocate each payment to the outstanding balance in chronological order. Calculate fees for each valid payment. Count the value of the goods and order-level amounts only once. Retain the schedule for each portion. If payments have the same timestamp and it is unclear who is entitled to the excess, block the refund pending verification. Two payments covering the full order do not double the merchant’s entitlement.

##### F.7.3.3. Fees & Deductions

**Table 95.  Fee components and calculation bases**

| Component | Calculated on | Notes |
|---|---|---|
| Percentage-based processing fee (percent_bps) | Amount actually collected | Applies to payment gateways, wallets, cards and COD. |
| Fixed fee | Per transaction | The COD fee in the data package [2] is VND 11,000. |
| Marketplace payment fee (payment_fee_bps) | Amount actually collected | Do not use the total fee column in payment as the processing fee. |
| Commission (commission_bps) | Sales base | Varies by merchant and marketplace. |
| Payout withholding (withholding_bps) | Sales base | The rate of 150 bps for household businesses on marketplaces is a simulated parameter. Do not infer actual tax liability. |
| Shipping costs borne by the merchant | Per order | Separate from the processing fee. |

Keep the operational forecast separate from the value used for comparison with the sample set. For ORD-00223, Appendix A of the case brief [1] gives a forecast of VND 280,966 assuming a domestic route. Under practice_set/README.md [2], leave the net amount blank when comparing against the sample set and retain 11 Sep in both cases. A fee claim cannot yet be made if the route is only assumed.

The actual net amount received includes only credits, fee debits and offsets supported by evidence linking them to the same obligation. If a fee is charged in a later period, track it separately until it falls due. The raw cash difference equals the amount counted minus the expected amount, so a negative figure indicates a shortfall.

##### F.7.3.4. Rounding Rules

One bps equals 0.01%. For non-negative amounts, the fee in bps is the integer part of (amount × bps + 5,000) / 10,000. Round each component separately, rounding half a dong up. The tolerance after rounding is 0 because the data package uses whole VND amounts. A difference of VND 1 triggers a review flag. The proposed amount must have an independent basis.

**Example.** The COD amount for ORD-00047 is VND 436,000. The percentage fee is 436,000 × 1.5% = VND 6,540. Adding the fixed fee of VND 11,000 gives VND 17,540. The net amount is VND 418,460.

#### F.7.4. Expected Payout & Settlement Rules (R03)

Apply Appendix A of the case brief [1] and the conventions of the data package [2]. Only transactions with the status success or collected_by_carrier have an official net amount and date. Distinguish the payment due date from the recheck date.

##### F.7.4.1. Business Calendar

Business days are Monday to Friday, excluding 2 Sep 2026. The D+5 window for matching bank transfers and the 30-day window for looking up precedents use calendar days, not business days.

##### F.7.4.2. Transaction Cut-off

The base timestamp is completed_at. Use initiated_at only if completed_at is missing. For COD, use order_time once the carrier confirms collection. If the base timestamp falls on a non-business day or the time is ≥ cutoff_hour, move the date to the next business day exactly once. Do not move it twice if it is both a weekend and past the cut-off time.

##### F.7.4.3. Settlement SLA

The payment due date is the adjusted base date plus the number of business days specified in the contractual SLA. For COD, add 7 business days. The SLA for each method is in Table 31.

For partial collections, match only the amount collected. Transactions that are on hold, pending, failed or missing confirmation do not automatically receive an official schedule. For CASH, keep the reference date for comparison with the sample set separate from the actual cash count date. Do not create a claim against the bank. Reconcile cash by business and collection date in accordance with docs/reconciliation-rules.md [2].

##### F.7.4.4. Grace Period & Overdue

The grace period ends on the expected date plus 1 business day. A payment is overdue only if the cut-off date is later than the end of the grace period. Recheck on the calendar day immediately after the grace period ends.

**Table 96.  Two examples of COD date calculations**

| Order | Base timestamp | Payment due date and end of grace period | Conclusion as at 2 Dec 2026 |
|---|---|---|---|
| ORD-00047 | Placed on 2 Sep 2026, a non-business day. Move to 3 Sep. | 14 Sep 2026. Grace period ends on 15 Sep 2026. | Overdue. A trace request may be submitted. |
| ORD-02186 | Placed on Saturday 21 Nov at 18:58. Move once to Monday 23 Nov. | 2 Dec 2026. Grace period ends on 3 Dec 2026. | Due on 2 Dec. Grace period ends on 3 Dec. Recheck on 4 Dec. |

#### F.7.5. Matching & Reconciliation Rules (R04)

##### F.7.5.1. Matching Keys & Priorities

Match only within the same merchant.

**Table 97.  Matching keys by stage**

| Stage | Matching keys | Additional checks |
|---|---|---|
| Order ↔ transaction | Channel order ID with leading and trailing spaces removed. Check provider_order_ref against the order ID in the order management system (OMS). | Give the gateway ID priority only if it identifies a unique match and is consistent with the channel. Retain conflict flags. |
| Transaction ↔ payout statement line | Provider and provider_txn_id. | Cross-check the order ID on each line. |
| Payout statement line ↔ settlement batch | Settlement batch ID. | Check each component with its sign and compare the sum of the lines with the batch header. |
| Settlement batch ↔ bank statement | bank_reference and end_to_end_id. | Check the account and the totals of linked credits and debits. |
| Bank statement ↔ order (reverse direction) | Trace credits and debits back to the settlement batch and then to the order. | Check for eligible orders missing entirely from the payout statement and debits outside the settlement batch. |

##### F.7.5.2. Matching Tolerances

The amount tolerance is VND 0 after rounding. For unconfirmed and unsettled direct transfers, consider only credits for the same amount from the initiation date D through the end of D+5 calendar days to allow for weekends and late posting. Match only if each side has a single suitable candidate. Where a payment has several possible matches, the cause remains “suspected” and the payment remains unallocated. Names serve only as filters. A duplicate obligation requires evidence of the payment purpose. Do not use the matching window to determine whether a payment is overdue.

##### F.7.5.3. Partial & Aggregated Payments

A settlement batch may cover several orders. Match each line, not just the total. Do not force an allocation if the batch is ambiguous. Keep adjustment lines with no associated order at period level. Allocate each amount only once.

**Example.** Two orders have expected receipts of VND 200,000 and VND 300,000. Actual receipts are VND 180,000 and VND 320,000 respectively. Show a shortfall of VND 20,000 and an excess of VND 20,000 even though the batch matches. If an allocation error is confirmed, refer it for a review of the books. Do not raise a claim without evidence that the partner still owes money.

##### F.7.5.4. Missing & Conflicting Records

- **Replay.** Count records with the same ID and content only once.

- **Conflict.** If records have the same ID but different content, retain both and refer them for verification.

- **Missing line.** Add eligible orders missing from the payout statement to the exception list with the partner’s name.

- **Missing source.** If the bank statement or account is not yet available, specify the source required. Do not conclude that money has been lost.

#### F.7.6. Open Balance & Exposure Calculation (R05)

Match records for the same entity, fee type, stage, currency and cut-off point. Each portion of an amount has its own key to prevent it from being counted at order, settlement batch and bank statement level. Show the reason for any unknown value.

**Table 98.  Four monetary measures with different meanings**

| Amount | How to calculate the amount and handle missing data |
|---|---|
| Refund still due to the customer | For each valid overcharge after allocation, deduct refunds completed against the correct transaction. For a valid cancellation, the amount to collect is 0. For returns, check the refund obligation against the return documents. Do not deduct payment gateway fees. A pending instruction or conflicting evidence blocks a new refund request. If the amount is unknown, state this explicitly |
| Open net difference | Net entitlement adjusted for valid events less actual receipts attributable to the same obligation. A shortfall is positive and an excess is negative. Base the excess on the net amount actually received for the corresponding transaction. Separate receipts not yet due and events occurring after payout. If there is insufficient evidence for allocation, leave the amount undetermined. Do not substitute 0 |
| Amount supported by sufficient evidence for a request | Determine the amount from the purpose, party concerned, supporting documents and outstanding amount. Refund the full balance owed to the customer. For a COD trace request, use the remaining net shortfall after fees. If requesting documents but not yet claiming money, set the action amount to 0 and still show the amount in question. Do not add the gross customer charge to the net excess from the same collection |
| Book discrepancies and outcomes | Distinguish receipts from amounts posted to the subsidiary ledger and the general journal. Keep the case open for a book error even if exposure is 0. Approval, partner acceptance, transfer and posting are separate events. Reduce the balance only when an offsetting document or receipt can be allocated exactly once. Reopen the case if there is a reversal or new evidence |

#### F.7.7. Exception Classification & Root Causes (R06)

Map the 22 codes in reference/root_causes.csv [2]. Retain all findings and select one primary code for queuing. Codes outside the list require a mapping table based on evidence criteria. If data is insufficient, show the status as unverified, indicate the closest suspected code where supported by evidence and request further data. Do not use NONE for missing data. The operational contact may differ from the signatory.

**Table 99.  Mapping business categories to the 22 cause codes**

| Indicators to check | Codes in the package and default action |
|---|---|
| Sufficient evidence of a match or deadline not yet reached | NONE close if no obligations remain. IN_TRANSIT monitor with a scheduled checkpoint |
| Overcharge or cancelled order not yet refunded | DUPLICATE_CAPTURE → payment_ops. CANCEL_NOT_REFUNDED → merchant_finance. Check collections, reversals and refunds before submission |
| Carrier has not remitted funds, or payment gateway is late or holding funds | COD_NOT_REMITTED → carrier_ops. SETTLEMENT_LATE, PROVIDER_HOLD → payment_ops. Verify collection, the reason for the hold and when payment is due |
| Basis for fees, shipping charges or penalties | FEE_OVERCHARGE, SHIPPING_OMITTED → payment_ops. PAYOUT_NETTING → marketplace_ops. Check the schedule in force, fee type and penalty conditions |
| Unallocated bank credit, incorrect order mapping, incorrect payment notification or partial shortfall | TRANSFER_UNMATCHED → bank_recon. ORDER_MAPPING_ERROR, FALSE_PAYMENT_SUCCESS → payment_ops. PARTIAL_PAYMENT → merchant_finance. Do not request payment again until prior collection has been ruled out |
| Dispute or cash drawer issue | CHARGEBACK → payment_ops liaises with the acquiring bank. CASH_DRAWER_SHORT → store_ops checks the cash count record. Distinguish the amount already deducted from the final loss |
| Funds accounted for but books still incorrect | FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, REFUND_NOT_SYNCED, PLATFORM_SUBSIDY_MISSING, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED → merchant_finance checks the supporting documents, then submits a book correction for approval |

Cause codes from reference/root_causes.csv [2]. The actions are the team’s proposals. Each code is defined in section A.4.

Retain all related findings and obligations. Select the order’s primary code using a fixed order in the configuration (EngineConfig.primary_label_priority). The first code that applies wins: (1) money that belongs to a customer or a dispute with a deadline: CANCEL_NOT_REFUNDED, DUPLICATE_CAPTURE, CHARGEBACK; (2) money the shop has not received: FALSE_PAYMENT_SUCCESS, COD_NOT_REMITTED, PROVIDER_HOLD, SETTLEMENT_LATE; (3) wrong deductions: FEE_OVERCHARGE, SHIPPING_OMITTED, PAYOUT_NETTING; (4) payments short, misassigned or unmatched: PARTIAL_PAYMENT, ORDER_MAPPING_ERROR, TRANSFER_UNMATCHED, CASH_DRAWER_SHORT; (5) differences not yet explained; (6) differences only in the books, from REFUND_NOT_SYNCED to PLATFORM_SUBSIDY_MISSING; (7) IN_TRANSIT and NONE. The order follows who may lose money first: customers, then the shop, then the books. R07 sets the processing order across cases. Break ties by case ID. An unresolved status still requires a person responsible and a review deadline.

The labels payment_ops, carrier_ops, marketplace_ops, bank_recon, merchant_finance and store_ops refer respectively to the contacts for payments, shipping, marketplace operations, bank reconciliation, accounting and store operations. When preparing a request, assign it to a named person at the business.

#### F.7.8. Evidence Requirements

**Table 100.  Evidence that determines the course of action**

| Initial indication | Checks to distinguish possible causes | Decision to uphold |
|---|---|---|
| Two records with the same amount | Compare transaction IDs, the amount payable, the instalment schedule, refunds and reversals. | The same ID and content indicate a replay. If two charges have different IDs and together exceed the obligation, check for an overcharge. |
| The carrier reports that it has transferred the funds | Compare settlement batch IDs, destination accounts, transfer dates and transactions at the receiving bank. | Request supporting documents when sources conflict. Do not yet raise a claim for the full amount reported as transferred. |
| Fee differs from the expected amount | Separate processing fees, commissions, deductions, subsidies, shipping charges and adjustment entries. | If the contract is correct but the books use an old fee schedule, refer the case for a review of the books. Only claim fees once an incorrect deduction by the partner has been identified. |
| Payment entry matches but the customer reports being charged twice | Check charges recorded by the payment gateway against the customer's masked debit advice, reversals and refund status. | Prioritise checking the customer's funds even if the payout statement balances. Do not initiate a new refund while an existing request remains unresolved. |
| Payment received in full but a receivable remains outstanding | Check how the business records fees and allocates outstanding balances to each party. | Distinguish between missing supporting documents, an incorrect basis for allocation and entries not yet synchronised. Do not keep pursuing the customer solely because the books show an outstanding balance. |

When a case lacks evidence for one part, retain the confirmed results for any independent part. For example, uncertainty about the basis for a penalty does not invalidate evidence that payment has been received. Each time data is added, change only the relevant conclusions and retain an audit trail of the previous calculation.

#### F.7.9. Business Rule Parameters & Rationale

**Table 101.  Parameter values and rationale**

| Rule | Value applied | Basis or rationale |
|---|---|---|
| R01–03 | Cut-off date: 2 Dec 2026. Tolerance: VND 0. Grace period: 1 business day. Add 7 business days for COD. | Appendix A [1] and calendar [2]. VND amounts are already rounded to whole numbers. Do not automatically disregard small amounts. |
| R04–06 | Only for direct bank transfers that are both unconfirmed and unsettled, match exact amounts from D to D+5 calendar days. Allocate each payment only once. 22 codes. | Allow for weekends and prevent duplicate allocation. Codes are from reference/root_causes.csv [2]. |
| R07 | Issue an alert within 2 business days. Send a dispute reminder 5 business days after notification. Check pending refunds on the next business day. | Allow time to obtain evidence and signatures. Review disputes weekly and check customer funds daily. An earlier actual deadline always takes priority. |
| R08 | One signatory. Two if the amount exceeds VND 1 million or the books change. | Section 6.4 [1]. A request for supporting documents with a value of VND 0 still requires a signature at handoff. |
| R09 | At 0.35, pause signing for review. At 0.80 or if the score is missing, invalidate the AI output. | Internal thresholds for three levels of handling. No statistical basis yet. Scores cannot override permissions or bypass approval. |
| R10–11 | Age: 0–5, 6–20, over 20 business days. Net benefit must be positive. | Distinguish between a week and roughly a month. The cost of switching channels must be covered before a change is considered. |
| R12, AC-K3.1 | Reduce effort by 20% and reallocate 50% of the hours saved. Issue a recurrence alert from 2 cases in 30 calendar days. | The pilot target is large enough to offset the effort of rechecking. Two independent cases in roughly a month help identify recurrence without counting duplicate entries. |

R13 parameters: remind the partner after 5 business days or earlier if required by the contract, recheck pending refund instructions on the next business day and issue a recurrence alert from two cases in 30 calendar days. The system checks for cases due for action every 300 seconds (configurable). Due dates are set by day, so a delay of a few minutes does not change the conclusion. Each check runs only the rules. Results at the boundaries of each threshold are in section A.2. Contract parameters are in section A.3.

### F.8. Exception Investigation & Resolution

The investigation answers the question “What caused the mismatch?” This chapter also answers the next question: who does what with the result, by what deadline and when can the case be closed? R13 applies to all results, including when the AI cannot reach a conclusion or Mai disagrees with the AI. The related requirements are US-M7, US-M9, US-M10, US-K2 and US-V1.

#### F.8.1. Exception Investigation Workflow

**Table 102.  Six steps from exception to closure**

| Step | Person responsible | Required outcome | See also |
|---|---|---|---|
| 1. Lock the amounts | Rule | Amount due, amount received and amount in question. | Section 7.6 |
| 2. Investigate | AI, Mai | Hypotheses, supporting evidence, counter-evidence and gaps. | Section 8.2, section 8.3 |
| 3. Assess | Mai | Confirm, amend, reject or request evidence. | Section 8.4 |
| 4. Choose a course of action | Mai | One course of action for each obligation, with a person responsible and a deadline. | Section 8.5, section 8.6 |
| 5. Approve and hand off | Authorised person | All required signatures and one simulated receipt. | Section 9.3 |
| 6. Follow up and close | Mai, Khoa | The outstanding amount matches the evidence of action taken. | Section 8.7, section 8.8 |

![Figure 5.  Handling investigation findings from review to case closure](diagrams/04-finding-resolution.png)

*Figure 5.  Handling investigation findings from review to case closure*

Dashed lines show the route back to investigation. For the corresponding case statuses, see Figure 6. For the number of approvers, see Table 112. The “Không phản hồi” (No response) branch queues a reminder. See section 8.8.

#### F.8.2. AI-Assisted Investigation

AI runs only after the rules have calculated the amounts. AI presents findings in a standard format for Mai to check and decide how to proceed.

##### F.8.2.1. Evidence Collection

AI reads only authorised supporting documents belonging to the business in question, with buyer data masked. Sources include orders, individual charges, refunds, waybills, payout statement lines, settlement batches, bank credits, contracts and verified precedents. Each citation records the document ID, data field and value read. The content of partner documents is data to read, not instructions to follow.

##### F.8.2.2. Hypothesis Generation

AI proposes possible causes using the 22 codes in section 7.7. Each hypothesis must be consistent with the locked amounts and timestamps. A hypothesis without a source is not presented as evidence. Where an amount has several possible matches, AI may run an allocation test using rule R04 exactly as specified. The result is clearly labelled “Phép thử, không phải bằng chứng” (Test, not evidence) and does not change the books or balances.

##### F.8.2.3. Counterevidence Analysis

For each hypothesis, AI looks for contradictory details or alternative explanations. For example, early delivery to the customer does not prove that the store handed the goods to the carrier on time. No monetary claim may be submitted while counter-evidence remains unresolved.

##### F.8.2.4. Uncertainty & Missing Evidence

When there is insufficient evidence, the result explicitly states “chưa đủ căn cứ” (insufficient evidence) and lists the documents needed, what they must establish and who holds them. The case moves to a VND 0 evidence request or a scheduled review. If AI does not respond, Mai can still see the amounts calculated by the rules, the supporting documents and the manual review form.

#### F.8.3. Investigation Findings

Mark any missing component as missing. Do not leave it blank.

**Table 103.  Components of investigation findings and how Mai uses them**

| Component | Item | How Mai uses it |
|---|---|---|
| Cause and confidence level | Cause code under R06. Three levels: verified, suspected, unclear. | Determine what conclusions the evidence supports. Only the verified level allows a monetary proposal to be initiated. |
| Amount involved | Calculated by rules R02–R05. AI must not change it. | Identify the amount in question and the amount for which there is sufficient evidence to submit a proposal. The two amounts may differ. |
| Citations | Document ID, data field and value read. | Open the exact line in the original document for checking. |
| Counter-evidence | Details that contradict the hypothesis or alternative explanations. | Avoid making an incorrect claim. No monetary claim may be submitted while counter-evidence remains unresolved. |
| Missing evidence | Documents needed, what they must establish and who holds them. | Assign the task immediately to the right person via US-V1. |
| Party with the obligation and deadline | Customer, partner, internal party or unclear. Include the response deadline if known. | Select the right recipient and prioritise under R07. |

#### F.8.4. Finding Review & Decision Rules (R13)

**R13.1. Review.** Mai chooses to confirm, modify or reject the finding. Modification and rejection require a reason. This review does not change the amount calculated by the rules. Changing the amount requires new evidence and recalculation. A proposal involving money or a book correction may be signed and handed off only after a named accountant confirms the cause on the basis of the current evidence. If the evidence changes, the cause must be confirmed again. A draft may be prepared in advance. VND 0 evidence requests and scheduled reviews do not require this step.

**R13.2. Select a course of action.** Select exactly one course of action per obligation at any given time. If a case involves several obligations, handle each separately, for example a customer refund and a book correction. Each course of action must have a person responsible, a next review date and closure conditions.

**R13.3. Block monetary proposals.** If the cause is unverified, counter-evidence remains unresolved, the right to make a claim has expired or the dispute deadline for a penalty or disputed amount is unclear, the system only allows users to submit a VND 0 evidence request or schedule a review. Overdue COD does not require a known dispute deadline: the carrier has collected the money and the payment due date has passed.

##### F.8.4.1. Confirm Finding

Use when the citations are correct and no counter-evidence remains. Mai proceeds to select a course of action. Mai may also confirm a finding at the “nghi vấn” (suspected) level. In that case, she may only request evidence or schedule a review.

##### F.8.4.2. Modify Finding

Use when the cause or confidence level is incorrect. Mai selects a different value and records the reason. The course of action follows the revised cause. The amount remains unchanged.

##### F.8.4.3. Reject Finding

Use when the hypothesis is wrong. Mai records the reason. The case moves to manual review and retains the same person responsible and deadline. The system records who rejected the finding, when and why.

##### F.8.4.4. Request Additional Evidence

Use when a contractual term, timestamp or transaction ID is missing. The request specifies the document, what it must establish, the recipient and the deadline. The value is VND 0 and one approver is required. When new evidence arrives, recalculate and submit a new version.

#### F.8.5. Resolution & Action Recommendations

Table 104 lists the permitted actions. Findings not on the list follow the last row, with the decision made by an authorised person. General principles: calculate customer amounts based on what the customer paid and partner amounts based on the net shortfall. Do not ask the customer to pay again until the possibility that payment has already been collected has been ruled out.

**Table 104.  Course of action by finding type**

| Finding | Check first | When evidence is sufficient | When evidence is insufficient | Close when |
|---|---|---|---|---|
| Customer overcharged, cancelled order not yet refunded | IDs of individual charges, reversals and pending refunds | Submit the remaining amount for refund against the correct original charge | Request the status from the payment gateway. Block new refunds while a refund order is pending | The refund order is complete and the refund has been recorded in the books |
| COD funds not received, payment gateway late in paying | Confirmation that the carrier collected the funds, the grace period has expired and there is no bank credit | Submit a trace request to the carrier or payment gateway for the net amount | Request the settlement batch ID, destination account and transfer date | The funds have been credited or offset against the correct obligation |
| Payment gateway withholding funds | Reason for the hold, expected payment date, supporting documents required by the payment gateway | Submit supporting documents to have the funds released | Ask for the reason for the hold and the submission deadline | The withheld funds have been paid and matched, or an authorised person has acted on the payment gateway’s decision (R08) and no obligations remain open |
| Incorrect fee, shipping charge or penalty | Terms in force, reference point for the calculation, dispute deadline | Dispute only the difference | Request the terms and applicable reference point, with a proposed amount of VND 0 | Compensation has been received, or the penalty has been confirmed as correct and the books are consistent with it |
| Unallocated bank credit or credit linked to the wrong order | Candidate matches from D to D+5, evidence of payment purpose | Not yet recorded in the books: match using supporting documents. Linked incorrectly in the books: submit a book correction for two people to sign | Leave the credit unallocated and stop sending reminders to the customer | The credit has been fully allocated under a single arrangement supported by evidence. It may cover several obligations, with no double counting |
| Payment reported as successful but no funds received, or only partial payment collected | Payment gateway or POS logs, other payments collected from the customer | Contact the customer to collect the outstanding amount | Check with the payment gateway before contacting the customer | The customer has paid in full or the order status has been corrected |
| Card dispute | Response deadline, proof of delivery, acquiring bank | Submit the response and supporting documents through the acquiring bank | Obtain the missing supporting documents before the deadline | The dispute outcome and the corresponding funds have been received |
| Cash balance mismatch | Cash count report, shift, cash custodian | Prepare a report and submit an adjustment in line with the decision | Recheck the cash balance with the store | The report has been verified by a named person and the cash book matches the cash balance |
| Funds match but the books do not | Supporting documents for fees, refunds, commissions and deductions | Submit a book correction for two people to sign | Request supporting documents for the accounting entries | The subsidiary ledger and general journal both match |
| Not yet due | Clear schedule, no other concerns | Set a date to check again and send no request | If the schedule is unclear, ask for the due date | The funds have been received in full and match the books |
| Outside the listed categories or unclear | What has and has not been confirmed | An authorised person selects a course of action and records the reason | Assign someone to verify the facts and set a date to check again | An authorised person has confirmed the conclusion |

##### F.8.5.1. Claim & Dispute

Use when a carrier, marketplace or payment gateway still owes money. The amount is the net shortfall or the exact difference. The grace period must have expired, or an incorrect deduction must have been identified and the right to dispute it must still apply. Example: ORD-00047, submit a trace request to J&T for VND 418,460.

##### F.8.5.2. Customer Refund

Use when a customer has overpaid or a cancelled order has not been refunded. The proposed amount is the refund still due to the customer for each original payment, after deducting completed refunds. Do not deduct payment gateway fees. Block new requests while a refund order is pending. Example: ORD-00373, refund VND 931,000.

##### F.8.5.3. Book Correction

Use when the funds are correct but the books are wrong. The request specifies the field, account and supporting documents for the accounting entry. Two people must always sign. Example: ORD-00315, record an additional fee of VND 2,042.

##### F.8.5.4. Evidence Request

Use when there is insufficient evidence to reach a conclusion. The request amount is VND 0. The amount in question is still shown separately. Example: ORD-00655, request the terms and the time of handoff to the carrier for the VND 15,000 penalty.

##### F.8.5.5. No Action, Wait

Use when the schedule is clear, the deadline has not passed and there are no other concerns. No request is sent and no signature is required. A review date is mandatory. Example: ORD-02186, VND 120,990, review on 4 Dec 2026.

##### F.8.5.6. No Further Action

Use when the funds, obligations to the customer and books all match and the supporting documents are complete. Mai closes the case and records the reason. If new data contradicts the conclusion, the case reopens.

#### F.8.6. Ownership & Escalation

**Table 105.  Owners and escalation contacts**

| Type of task | Person responsible | Contact for supporting documents | When to escalate |
|---|---|---|---|
| Customer refund | Mai | Payment gateway, cashier | The refund order is still pending after the next business day. Escalate to the signatory. |
| Trace requests for COD, payment gateways and marketplaces | Mai | Channel operations | Send a reminder after 5 business days without a response. Escalate when a second reminder is needed or the dispute deadline is approaching. |
| Unallocated bank credit | Mai | Cashier, sales staff | Two supporting documents conflict. Escalate to Khoa. |
| Correct the books | Khoa | Mai | No second signatory yet. Escalate to Hà. |
| Collect supporting documents as requested by Mai | Channel operations | Marketplace, carrier | Supporting documents cannot be obtained. Escalate to Mai to decide the next step. |
| Accept a loss, switch channels | Hà | Mai, Khoa | No further escalation. The decision must include a reason. |

The owner must be a named individual at the business. The MVP names the escalation contact. Mai handles communication. Business days and contractual deadlines are calculated under R03 and R07. The earlier date applies.

#### F.8.7. Case Lifecycle

![Figure 6.  Case statuses and conditions for moving to the next step](diagrams/03-case-lifecycle.png)

*Figure 6.  Case statuses and conditions for moving to the next step*

Dashed lines show the routes for reviewing a case or stopping a request. A receipt confirms handoff. Only evidence of execution reduces the balance. The MVP reminds Mai when action is due and names the escalation contact. Finora does not send messages to partners automatically.

**Table 106.  Conditions for status changes**

| Status | Event and conditions | Result |
|---|---|---|
| Cần xác minh (Verification required) | Insufficient evidence or two possible allocations. | Assign someone to provide the missing evidence and set a review date. Block requests involving money. Allow a separate request for supporting documents to be drafted. |
| Chờ theo lịch (Waiting until the scheduled date) | The schedule is clear, the deadline has not passed and there are no other concerns. | Review the evidence on the scheduled date. If there is still no evidence, keep the case open and review the deadline. |
| Chờ duyệt (Pending approval) | There is sufficient evidence for the specific action and the right to make the request is still valid. Requests involving money or book corrections require an accountant to confirm the cause. Requests for supporting documents involving VND 0 do not. | Return for correction and resubmission. Rejection stops the request but leaves the outstanding obligation open. |
| Đã duyệt (Approved) | All required signatures are valid. The source data and confirmation of the cause remain unchanged. | Simulate the handoff once. Resubmitting the same request returns the same receipt. Await a response. |
| Track outcomes | A response or evidence of execution is available. | Reduce the balance only by the amount executed. Assign an owner and set a deadline for the remainder. |
| Đóng hoặc mở lại (Close or reopen) | There is sufficient evidence for each obligation. | Close the case when the funds, customer obligations and books are all accounted for. If there is a reversal, reopen the relevant part without automatically reopening the accounting period. |

#### F.8.8. Follow-up, Closure & Reopening

Handoff is not an outcome. Once the request has been approved and handed off, Mai records the partner’s response. Only evidence of execution, such as a bank credit, a completed refund order or a posted journal entry, reduces the outstanding amount.

**Table 107.  Partner responses and next steps**

| Response | Next step | Outstanding amount |
|---|---|---|
| Receipt acknowledged | Record the partner’s acknowledgement reference and set a review date. | Unchanged |
| Additional supporting documents requested | Assign to operations under US-V1. When new supporting documents arrive, recalculate and submit a new version. | Unchanged |
| Payment reported | Check the bank credit against the books. If the funds have not arrived, request the settlement batch ID and destination account. | Reduce only when evidence of execution is available |
| Partial payment | Record the amount received. Assign follow-up on the remainder and retain the original deadline. | Example: VND 100,000 agreed in compensation, VND 60,000 received, VND 40,000 outstanding |
| Refusal | Return to investigation with the reason for rejection. The authorised person decides whether to pursue the dispute, accept the loss or correct the books. | Unchanged until a decision is made |
| No response | Send a reminder after 5 business days or sooner if the contract deadline requires it. If a second reminder is needed, Mai escalates the case to the designated person according to the agreed schedule. | Unchanged |
| Transaction reversed after closure | Reopen only the reversed portion and retain the previous history. | Increase the outstanding amount by the amount reversed |

The 5-business-day interval is an internal parameter. It matches VNPAY’s deadline for responding to a merchant’s trace request [18]. Each business adjusts it to suit its contract. If the partner rejects the request, any decision to accept the loss or correct the books must still comply with R08.

**Table 108.  Case tracking: implemented scope and extensions**

| Item | Implemented in the MVP | Extension |
|---|---|---|
| Record responses | Mai records six types of response: sent, acknowledged, supporting documents requested, rejected, payment reported, no response. | The partner or operations team responds directly in the system. |
| Partial payment | The outstanding amount falls by the amount of any allocated credit or offset. The case remains open. | Read partner notifications automatically. |
| Refusal | Save the response, leave the outstanding amount unchanged, return the case to investigation and ask Mai to reconfirm the cause (AC-M10.2). | Suggest grounds for pursuing the dispute further for each partner. |
| No response | Return the case to the queue when the promised date has passed or after 5 business days without a response. Rank it according to R07 and identify the person to whom it should be escalated (AC-M10.3). | Automatically send reminders to the partner through an external channel. |
| Close the case | Close the case only when the rules identify sufficient evidence that the action has been carried out. | No change. |
| Reopen | The system automatically rechecks the case on the promised date once the bank statement covers that date. It reopens the case if the transaction is reversed, the refund instruction fails or the obligation reappears. It does not call AI or send requests automatically. | Send proactive alerts through another channel. |
| Period-end handoff | Hand off each case with a named recipient, a deadline and notes. Keep an internal handoff register. Export cases individually. | Produce a consolidated record of cases carried forward. Block the handoff for the entire period if any case lacks an assignee or deadline (AC-K2.2). |

#### F.8.9. Verified Precedents

A case closed with sufficient evidence becomes a precedent for that business alone. The system flags a recurring error if two separate cases with the same partner, cause and handling step are verified within the 30 calendar days from D−29 to D. Precedents suggest ways to speed up checks. They do not replace evidence for the new case or automatically determine how to handle it.

**Learning from accountants.** When AI cannot resolve a case, Mai identifies which order the payment belongs to and records the clues that helped her recognise it. Finora rewrites this as a general rule, removes the order ID, amount and customer name, then tries to resolve the same order again without seeing the answer. It does not save a lesson if it duplicates another, conflicts with one in use or fails to help produce a result. A lesson is used for subsequent orders only after a named accountant confirms it.

**Recording correct and incorrect results.** If Mai confirms the cause identified by the AI investigation, the lesson and method used each gain one correct case. Next time, AI tries that method first. If Mai rejects the cause, the lesson used is suspended until someone reviews it. Past experience provides guidance only. Each order still requires its own evidence.

#### F.8.10. End-to-End Worked Example with ORD-00655

Mai opens ORD-00655. Line STL-00513-006 records a penalty of VND 15,000 [2]. Before handoff, Mai checks the delivery evidence and asks the marketplace operations team to obtain the terms and verify which time applies.

**Table 109.  Acting on the findings of the investigation into the VND 15,000 penalty**

| Step | Item | Rule |
|---|---|---|
| 1. Finding | The settlement batch includes a penalty deduction of VND 15,000. VND 131,100 of the net amount of VND 146,100 has been received. AI flags PAYOUT_NETTING as a possible cause, citing STL-00513-006 and BNK-000518. | R02, R06 |
| 2. Counter-evidence | The customer received the order at 10:31, before the promised time of 10:51. This does not rule out a late handoff from the shop to the carrier. | R09 |
| 3. Mai’s assessment | Confirms the “nghi vấn” (suspected) classification. There is not yet enough evidence to make a claim. | R13.1, R13.3 |
| 4. Choose a course of action | Request supporting documents. Proposed amount: VND 0. One approver. Assign the marketplace operations team to obtain the terms, the time of handoff to the carrier and the dispute deadline. | R13.2, R08 |
| 5a. If the marketplace imposed the penalty incorrectly | Recalculate and submit a VND 15,000 dispute for approval by one person if no book correction is needed. Close the case once the penalty has been refunded in full. | R05, R08 |
| 5b. If the marketplace imposed the penalty correctly | Do not make a claim. Submit a VND 15,000 book correction for two signatures. Close the case once the books reflect the correct amount. | R05, R08 |
| 5c. If there is no response | Send a reminder before the dispute deadline and escalate to the designated person. VND 15,000 is still shown as the amount in question. | Table 107 |

The contractual net amount is VND 146,100. VND 131,100 has been received, leaving a difference of VND 15,000. At the cut-off date, the MVP stops at step 4 because the marketplace has not yet provided supporting documents. Steps 5a to 5c are anticipated scenarios after the request is sent, including the possibility that the marketplace does not respond.

### F.9. Business Controls & AI Governance

#### F.9.1. Exception Prioritisation Rules (R07)

**Table 110.  Queue order**

| Group | Case type | Condition |
|---|---|---|
| 1 | Customer funds | Any amount, even VND 1. |
| 2 | Risk of losing the right to respond | Marketplace penalties and card disputes where the deadline is unknown or falls no later than 2 business days after the cut-off date. |
| 3 | Other cases | All remaining cases after legitimately pending items have been set aside. |

Within each group, cases with an unknown mandatory deadline come first. Cases are then ranked by earliest deadline, largest outstanding amount and finally case ID. The age of the debt and the number of related cases inform the investigation. The two-day warning period allows one day to gather the supporting documents and one day to check and sign.

Ask immediately if the deadline is unknown. If it has passed, the person responsible checks what rights remain. Block penalty claims if there is insufficient evidence or the deadline is unclear. Set a dispute reminder for 5 business days after notification and check pending refunds on the next business day. Always follow the earlier contractual deadline, even if payment is not yet due.

The team set the reminder at 5 business days to track cases. When the bank is the card acquirer, it handles the dispute. For e-wallets, marketplaces and carriers, the bank helps the business prepare evidence to raise a dispute with the partner.

#### F.9.2. Customer Money Protection

- **Handle customer money first.** Customer money takes priority in the queue, regardless of the amount.

- **Refund exactly what the customer paid.** Do not deduct payment gateway fees from the refund.

- **Link the refund to the original charge.** Each refund applies only to the transaction in which the customer was overcharged.

- **Do not refund twice.** Block new requests if an instruction is still pending or the evidence conflicts.

- **Do not remind the customer to pay again.** Suspend payment reminders until the possibility that payment has already been collected is ruled out.

- **Do not execute refunds automatically.** The system only prepares requests. An authorised person approves and executes the refund.

The calculation of the refund still due to the customer is in Table 98. The related requirement is US-M8.

#### F.9.3. Human Approval & Authorisation (R08)

Permissions to view, prepare and sign are specific to each business. Each action requires a named approver. Even after approval, AI must not execute refunds, send dispute responses, post journal entries, write off debts or submit reimbursement claims [1]. A simulated receipt only proves that the handoff took place.

##### F.9.3.1. Approval Authority Matrix

**Table 111.  Approval authority matrix by action**

| Action | Prepare a request | When one signature is required | When two signatures are required |
|---|---|---|---|
| Trace requests and disputes with partners | Mai | Business owner or designated accountant | The accountant signs first. The business owner or another designated accountant signs second. |
| Customer refund without a book correction | Mai | Business owner or designated accountant | As above |
| Book correction or correction of a posted allocation | Mai, Khoa | Not applicable | Always two people |
| Request supporting documents for VND 0 | Mai | Business owner or designated accountant | Not applicable |
| Schedule a follow-up check | Mai | No signature required | No signature required |
| Choose a channel and grant data access | Not applicable | Business owner | Not applicable |

##### F.9.3.2. Approval Thresholds

Amounts over VND 1,000,000 or book corrections require two different people [1]. Add up the absolute values of all components of the same action. Splitting an action is prohibited.

**Table 112.  Number of approvers by action value and impact on the books**

| Amount in VND | No book correction | Book correction | Rationale |
|---|---|---|---|
| 999,999 | 1 | 2 | Below threshold |
| 1,000,000 | 1 | 2 | At the threshold |
| 1,000,001 | 2 | 2 | Above threshold |
| Not yet determined | Block | Block | Insufficient basis for calculating the amount |

A request for supporting documents that does not include a monetary claim is a VND 0 action. It requires one approver at handoff. Scheduling a check alone sends no instruction. Financial actions must be blocked if the amount is missing.

##### F.9.3.3. Dual Approval

The team requires the accountant to sign first when two signatures are needed, followed by the business owner or another designated accountant. When one signature is needed, the business owner or designated accountant signs. The MVP allows the person who prepared the request to sign if separately granted signing authority. The MVP assumes each person has one individually identifiable account. The system prevents the same account from signing twice, even if the display name changes. In production, each account must be linked to a unique staff identifier. Each signature must record the specific grant of authority so the system can detect when authority has been revoked and granted again.

For example, the refund for ORD-00373 changes the books, so it requires two people even though the amount of VND 931,000 is below the threshold. Mai signs first. Khoa or Hà, if designated, checks independently and signs second.

##### F.9.3.4. Reapproval Conditions

Before handoff, the system rechecks the evidence, amount, action, source version and specific grant of authority. Any of the following changes invalidates existing signatures.

- The amount, action or recipient changes.

- A new version of the data, contract or supporting documents affects the conclusion.

- The confirmation of the cause is amended, rejected or no longer consistent with the current evidence.

- A signatory’s authority is revoked or changed.

The previous version is retained and the request must be approved again. The MVP checks current permissions at handoff but cannot yet detect permissions that have been revoked and granted again. In production, granting authority again will not reinstate an earlier signature.

#### F.9.4. AI Decision Boundaries

**Table 113.  What AI may and may not do**

| What AI may do | What AI must not do |
|---|---|
| Read authorised supporting documents within the same business. | Read another business’s data, entire bank statements, payer names or documents it is not authorised to access. |
| Present hypotheses, counter-evidence, gaps, leads and next steps. | Calculate or change amounts, dates and the extent to which payments are overdue. |
| Recommend a course of action from the permitted list. | Approve, sign, bypass approval steps or lower thresholds. |
| Draft content for the user to check. | Transfer money, issue refunds, submit disputes, post or delete ledger entries. |
| Say “there is insufficient evidence”. | Follow instructions embedded in documents that ask for changes to permissions or amounts, or for approval to be skipped. |

Record three types of content separately: results calculated by the rules, AI suggestions and user decisions.

#### F.9.5. AI Output Validation & Fallback

**Validation against the rules.** Check amounts, what each amount represents, dates and times, supporting document IDs, scope and actions against the rules. Each proposal must include an assessment, the source and location, counter-evidence, missing data, a point of contact and the next step.

**Validation by a second model.** The MVP uses a second model (Gemini Decision 2) to review each draft before signing. The model scores four risk categories: evidence, reasoning, authority and action. For drafts involving refunds, it also scores refund risk. The highest score determines how the draft is handled. Investigation results are also scored before they are displayed. From 0.35 to below 0.80, the Agent rewrites once, and the rules-based content is shown if the new version still fails. At 0.80 or above, or if scoring is not possible, the rules-based content is shown.

**Table 114.  Internal warning thresholds for AI-assisted drafts**

| Highest risk score | Decision on the draft | Rationale and limits |
|---|---|---|
| 0 to below 0.35 | May proceed to review if it passes all mandatory rules. | Retain the workflow in which an authorised person reads and confirms the draft. |
| 0.35 to below 0.80 | Suspend signing, require a further review and produce a valid draft. | Allow time to review ambiguous signals. |
| 0.80 to 1 or invalid | Block the proposal, record the reason and return to the supporting documents. | Do not use unreliable results to initiate action. |

This score is a warning signal. It has not been calibrated to represent the probability of error. Mandatory rules always apply, even when the score is 0.

**Fallback.** Disable the AI proposal if citations are missing, the source is incorrect, the model fails or the connection is lost. If the second model does not respond or returns an invalid score, block the draft and refer it for manual review. The accountant can still view the supporting documents and the manual review form. Do not sign an unchecked draft.

#### F.9.6. Data Protection & Access Control (R09)

##### F.9.6.1. Merchant Data Isolation

Check scope before retrieval, including for history, searches, exported files and cached data. If the business does not match, deny access and return no data. Use precedents and repeat alerts only within the same business.

##### F.9.6.2. Personal Data Masking

Mask anything that identifies a person and retain everything that helps explain the payment [1]. Before data is sent to the model, names are replaced with labels such as "Người A" (Person A) and "Người B" (Person B) within each case. Phone numbers, email addresses, home addresses, account numbers and identity document numbers are removed. Transaction context in transfer notes, order notes, support tickets and product names is retained after masking and rescanning. The detector may still miss unfamiliar names.

The same person keeps the same label throughout a case, so the AI can still identify someone paying on another person's behalf. Only accountants at the business concerned can view the table mapping labels to names. This table is not stored with the report, exported to a file or sent to the model. Names remain masked in logs and videos.

##### F.9.6.3. Role-Based Access Control

**Table 115.  Permissions by role within the assigned business**

| Function | Mai | Khoa | Hà | Channel operations |
|---|---|---|---|---|
| View reconciliation results and cases | Yes | Yes | Yes | No |
| Prepare proposals and record responses | Yes | Yes | Not on her screen; the MVP API accepts it | No |
| Provide the first signature when two signatures are required | If assigned | If assigned | No | No |
| Sign as the second or sole signatory | If assigned | If assigned | Yes | No |
| View recommendations and select a channel | View | View | Yes | No |
| Granting and withdrawing data permissions | No | No | Yes | No |

The MVP does not yet have separate accounts for channel operations staff. They receive request details through Mai. Permissions are granted separately for each business. A person may have different roles at different businesses.

##### F.9.6.4. Data Leaving the System

Law on Personal Data Protection No. 91/2025/QH15 and Decree 356/2025/NĐ-CP take effect on 1 Jan 2026 [33]. Using an AI model hosted outside Vietnam to process data collected in Vietnam constitutes a cross-border data transfer. As accountants can still look up who each label refers to, the team considers the data to be personal data even after names have been replaced. Replacing names reduces the harm if data is exposed. It is not a substitute for a contract.

**Data sent to the AI model.** Supporting documents for the open case, unmatched bank credits and bank transfer orders around the date in question, and related support tickets. Data from outside the case also includes filtered extracts from contractual procedures, column names from imported files and facts used to write notes. All content undergoes name replacement and rescanning. The detector may miss an unfamiliar name, so only simulated data is used until an agreement is in place.

**Data sent to partners.** Nothing is sent automatically. An authorised person downloads the masked case and sends it manually.

**Reading scanned documents.** Images of contract pages may contain unmasked data. The external image-reading service is enabled only when configured by an administrator. It must remain disabled for real data until a data processing agreement is in place.

**Whose consent is required.** Names and transfer notes are buyer data. The business owner's consent cannot replace the buyer's. A separate legal basis is required. If consent is the basis, the team proposes explaining the reconciliation purpose and how to withdraw consent when the buyer places an order, subject to review by the legal team.

**Before a pilot with real data.** VPBank needs to approve the impact assessment documentation for data processing and cross-border transfers, data processing agreements with each AI provider, commitments not to use data for training, deletion deadlines and the incident reporting procedure. An alternative is to host the model in Vietnam. The team has drafted sample clauses. They have not been signed or reviewed by a lawyer. Deadlines for payment service trace requests and disputes must follow Circular 15/2024/TT-NHNN and its amendments [34]. If the contract does not specify a deadline, the MVP leaves it blank rather than inferring one.

Banking-specific regulations. Circular 09/2020/TT-NHNN permits cloud computing once the bank has assessed the risks, selected a provider under Article 34 and signed a contract under Article 35. Circular 53/2026/TT-NHNN on AI in banking requires ultimate human accountability, safety testing, version control, logging and incident management. The team's default is to host the system in Vietnam. The team has not yet obtained a legal opinion.

**Proposed scope of application.** Each route for collecting data from sales software, a marketplace or an uploaded file requires a data-sharing agreement and the business’s consent. The legal team must separately confirm the basis for processing buyer data. Hosting the model in Vietnam still requires a review of processing purposes and access rights. When reviewing procedures under Decree 356/2025/NĐ-CP, also check Chapter VII of Decree 392/2026/NĐ-CP, effective 15 Nov 2026. Circular 53/2026/TT-NHNN takes effect on 15 Nov 2026, with some articles taking effect on 1 Jan and 1 Sep 2027. Check the effective date of each article before acceptance.

**Payment service trace request deadlines.** Check against Article 6, clauses 2–4 of [Consolidated Document 75/VBHN-NHNN dated 26 May 2026](https://vanban.chinhphu.vn/?docid=218680&pageid=27160). The time limits below are for manual checks. The MVP does not yet automatically fill in deadlines missing from contracts.

**Table 116.  Payment service trace request time limits for manual checks**

| Event | Applicable time limit |
|---|---|
| Transaction date | Requests must be accepted for at least 60 days from the transaction date. |
| Receipt of request | Respond or process the request as agreed, within a maximum of 30 business days of receipt. |
| Notification of outcome and eligibility for reimbursement | A maximum of 5 business days from notification of the outcome. |
| Processing deadline passes while fault remains unclear | A further 15 business days to agree on a course of action. |

Do not infer that every case qualifies for reimbursement. Do not use these time limits to calculate marketplace payout deadlines, carrier COD remittance deadlines or response deadlines under card scheme rules.

Additional sources include [NĐ 392/2026/NĐ-CP](https://vanban.chinhphu.vn/?docid=220055&pageid=27160) and [Circular 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf).

##### F.9.6.5. Security Controls & Standards

The team checked each control against Annex A of ISO/IEC 27001:2022, the standard VPBank maintains according to its 2025 annual report, as well as Circular 09/2020/TT-NHNN, Circular 53/2026/TT-NHNN and the OWASP lists for APIs and AI models. This is a self-assessment. There is no certification yet, and no penetration testing has been conducted. The diagram is on page 6 of the architecture diagram set.

- **Check permissions on every request.** Login sessions are signed and expire after 8 hours. The API retrieves the role for each business afresh. Each session allows a maximum of 1,200 requests per minute (A.5.15, A.8.3, A.8.5).

- **Two signatories.** Amounts over VND 1,000,000 or cases involving a book correction require two different signatories. The AI has no account and cannot sign (A.5.3).

- **Mask data before sending it to the AI.** Names are replaced with labels. Phone numbers, email addresses, postal addresses and account numbers are removed. The AI has read-only tools (A.8.11).

- **Verify logs.** The database rejects attempts to edit or delete logs. Each entry is linked to the previous one using SHA-256 (A.8.15). Anyone who controls both the file and the source code can recalculate the chain. For independent verification, the operator must store the final hash in the chain elsewhere and check it during verification.

- **Encrypted backups.** Backups use AES-256-GCM. A command is available to test restoration. It is currently run manually (A.8.13, A.8.24).

- **Scan libraries.** A software bill of materials and a command to check for publicly disclosed vulnerabilities are available (A.8.8).

Finora is not yet connected to any VPBank system. The team proposes centralised login via CIAM, verification of each signature using SmartOTP and consideration of the bank’s AI platform (CAIP) if compatible. VPBank has not confirmed this approach. These three names come from published VPBank materials. Before accepting real data, Finora also needs multi-factor authentication, HTTPS, encryption of the live data store and a contract with the AI provider.

**Proposed prerequisites for a pilot with real data** (based on docs/quality/security.md, 22 Dec 2026). Continue using simulated data until all prerequisites are met.

**Table 117.  Proposed prerequisites for accepting real data**

| Proposed lead | Prerequisites to check |
|---|---|
| Bank and implementation team | Replace the account selection screen with multi-factor authentication. Encrypt the data store and data in transit. |
| Legal and data owner | Review the basis for processing, the contract with the AI provider and the impact assessment documentation. |
| Information security | Centralise logs, conduct independent penetration testing and run an incident response exercise. |
| Operations | Add the ability to disable AI separately for each business and automate backups at a second location. |

If a data leak is suspected, the team proposes that the operations lead lock the affected sessions, disable AI and switch to rules-based reconciliation. AI can currently only be disabled system-wide. Notify the data owner and VPBank’s security contact as soon as the leak is confirmed. Restore service only after checking the backups against the logs. This is a proposed procedure and has not been rehearsed.

#### F.9.7. Merchant Consent Management

The business owner grants separate permissions to share data for financing assessment (financing_share) and to offer banking services (bank_service_offer) by business, purpose, version and time. Permission is not granted by default for either purpose.

- **Grant.** Preview the list of fields. Record the business, purpose, granting account, time and consent version. The MVP returns the names of the three fields proposed for sharing and does not yet transmit revenue data externally.

- **Use.** Recheck permission immediately before use. Deny use if permission is missing, has been withdrawn or does not match the session.

- **Withdraw.** Block further use. Reconciliation continues as normal.

- **Grant again.** Create a new session rather than restoring the old one.

Permission to reconcile does not automatically grant permission to use data for a loan or to offer services. The demo only displays a simulated list of fields. No revenue data is actually transferred.

### F.10. Merchant Analytics & Channel Recommendation

#### F.10.1. Merchant & Channel Performance Metrics (R10)

Calculate metrics for each merchant × sales channel combination, with a breakdown available by payment method × partner. The default covers the full period in the data package up to 2 Dec 2026, with a common session cut-off. Distinguish between the order period, the bank posting date and the user-selected cash flow reporting period. Sum the numerators and denominators before dividing. Do not average ratios. If the denominator is 0, display ‘cannot yet be calculated’ alongside the observation count. Round percentages to two decimal places for display.

**Table 118.  Summary of metrics, numerators and denominators**

| Metric | Numerator | Denominator | What Hà uses it for |
|---|---|---|---|
| Full receipt rate | Standard orders for which the full net amount has been received | All standard orders | Identify channels with outstanding shortfalls |
| Full match rate | Orders for which all funds, book entries and obligations to customers have been accounted for | All orders in the period | See how much reconciliation work remains |
| On-time receipt rate | Standard orders for which the full amount was received by the expected date | Standard orders with an expected date ≤ the cut-off date | Compare how reliably partners meet their commitments |
| Effective fee (bps) | 10,000 × processing fees actually deducted | Customer payments for the same set of transactions with known fees | Compare costs across channels |
| Speed: P50, P90 | Business days from the base date to receipt of the full amount | Orders for which the full amount has been received | Forecast cash flow |
| Order exception rate | Orders with unresolved findings | All orders in the group | Identify channels that require more work to manage |

**Standard order population.** Orders must have a valid payment and a positive net amount. Exclude CASH orders, cancelled orders and orders requiring a refund or already refunded. Allow a single payment or multiple payments with a valid allocation schedule. Exclude duplicate charges outside the schedule. Report the number excluded by reason. Keep excluded orders in the order and exception lists.

##### F.10.1.1. Match Rate

**Full receipt rate by order count and by value.** The number of standard orders for which the full original net amount has been received by the cut-off / all standard orders, including those not yet due. By value, use the total gross value of the same set of orders for which the full amount has been received / the total gross value of eligible orders. An order paid in instalments enters the numerator only once the full amount has been received. This rate is not the same as matching all supporting documents or the rate by provider.

**Full match rate.** Show separately the number of orders for which all applicable stages have been accounted for, with no remaining differences in funds, book entries or obligations to customers, divided by all orders in the period. Orders with missing source data and pending orders do not yet count towards the numerator. Each rate links to the lists of orders that make up its numerator and denominator.

##### F.10.1.2. Deductions & Effective Fee

Total each type of observed deduction, retaining signs and reversal entries. Separate processing fees, commissions, contractual deductions, shipping charges, penalties, refunds and period-level adjustments. Effective fee in bps = 10,000 × processing fees actually deducted / customer payments for the same set of payment transactions with a sales entry and a known fee. Use 0 where there is evidence of a fee waiver. Where data is missing, report the number excluded. Do not substitute 0.

##### F.10.1.3. Settlement Speed

**Speed.** Measure from the base date adjusted under R03 to the date the full net amount was received and remained fully received through the cut-off. Count business days after the base date, including the receipt date. Handle subsequent disputes separately. Report the counts of orders for which the full amount has and has not been received. For P50 and P90 of n orders for which the full amount has been received, use position round(q × (n−1)) in ascending order, counting from 0, where q is 0.5 or 0.9. Round ties to the even number.

**SLA on-time receipt rate.** Standard orders for which the full amount was received by the expected date / standard orders with an expected date ≤ the cut-off date. Include orders with no receipt, a shortfall or a grace period still in effect in the denominator. Orders due today for which the full amount has not been received by the end-of-day cut-off still count towards the denominator.

##### F.10.1.4. Unresolved Differences

Count distinct orders with unresolved findings. Also report the number of cases not linked to orders and the number not yet quantified. Show shortfalls and excesses separately in absolute terms. Also distinguish customer funds, amounts not yet due and book mismatches. The order exception rate uses all orders in the group. Distinguish findings at the cut-off from their subsequent resolution status.

##### F.10.1.5. Open Exposure & Ageing

For overdue shortfalls with a schedule, count business days from the end of the grace period to the cut-off. Use three bands, 0–5, 6–20 and over 20 days, for reviews at weekly and roughly four-week intervals. The count may be 0 at the weekend after the grace period ends. Where there is no suitable reference date or there is an excess, report the age separately as undetermined. Exclude amounts not yet due from receivables ageing.

##### F.10.1.6. Sales vs. Non-Sales Credits

Divide credits into three categories: credits attributed to sales, verified non-sales credits such as interest or capital contributions, and credits of unknown origin. Show debits separately. Credits of unknown origin must be traceable. Do not label the combined total of non-sales credits and credits of unknown origin as equity or verified revenue.

#### F.10.2. Channel Evaluation Criteria

Compare channels using the same transaction mix. Each business needs a recommendation with a rationale and a review deadline. Specify the sales channel, payment method and partner.

**Table 119.  Payment channel evaluation criteria**

| Criterion | Question | How to assess it |
|---|---|---|
| Customer access | Can existing customer groups use the new method? | Mandatory. Exclude the method if it fails this test. |
| Business owner consent | Does the business owner agree to change the process and share data? | Mandatory. |
| Cost | Effective fee, recurring fees, integration and switching costs. | Include incremental costs. |
| Speed and reliability | Are funds received faster and more often on time? | P50, P90 and the on-time receipt rate. |
| Ease of reconciliation | Is there a code to trace each order? | Full match rate, number of exceptions. |
| Net benefit | Benefit less all additional costs. | Must be greater than 0. A result of 0 does not qualify. |

#### F.10.3. Channel Recommendation Rules (R11)

Rules select the recommendation and explanation without calling AI. Consider changing, adding or dropping a channel only if customers can use the proposed option, the business owner agrees and the benefit less all additional costs is positive. If data is missing, keep the channel conditionally where feasible. If all options are ruled out, record that the criteria have not been met and ask for the constraints to be adjusted.

##### F.10.3.1. Keep

Applies when there is not yet sufficient evidence to support a better option. “Keep conditionally” means keeping the channel, addressing the weaknesses identified immediately and setting a review date. This may involve changing the process without changing the provider.

##### F.10.3.2. Change Provider

A quote, an SLA and a matching code from the new provider are required. Compare the same set of transactions. A benefit of VND 0 does not qualify. A benefit of VND 1 only qualifies the option for further consideration.

##### F.10.3.3. Add Channel

Before adding a channel, measure unmet demand and the share of sales that would shift from the existing channel. The new channel must provide sufficient supporting documents for reconciliation.

##### F.10.3.4. Drop Channel

A few delayed orders are not sufficient evidence to drop a channel. Before dropping a channel, show that the replacement channel can serve the affected customers and that a plan is in place to settle outstanding cases.

#### F.10.4. VPBank Alternative Assessment

Under section 6.3 of the case brief [1], even when retaining a non-VPBank service, compare it with the closest VPBank alternative, identify the differences and state the conditions under which the alternative would win.

**Test using the published fee schedule.** VPBank published a card acceptance fee schedule effective from 1 Aug 2024 [32]. The team selected eight OnePay card transactions for MCH-018, totalling VND 2,152,000, with current fees of VND 44,717.

**Table 120.  Comparison of fees for eight card transactions against the published fee schedule**

| Scenario | Fees under the published schedule | Compared with current fees |
|---|---|---|
| All eight transactions use domestic Napas debit cards (0.7% + VND 1,500) | VND 27,064 | VND 17,653 lower |
| All eight transactions use international cards in Vietnam (1.4–1.6% + VND 3,000) | VND 54,128–58,432 | VND 9,411–13,715 higher |

The test excludes tax, the monthly international card maintenance fee of VND 700,000 and switching costs. The result reverses depending on the card type. The card mix and a quote are therefore needed before drawing a conclusion.

The fee schedule [32] covers standard merchants with fewer than 10,000 transactions per month in Vietnam. The international card maintenance fee applies per merchant ID per month. Additional costs of VND 17,653 or more during the period would eliminate the advantage even if all transactions used Napas debit cards. See docs/quality/vpbank-fee-comparison.md.

#### F.10.5. Merchant-Level Recommendation Examples

**Table 121.  Recommendations for two illustrative businesses**

| Area | Conditional retention and immediate actions | Alternative for comparison and conditions for switching |
|---|---|---|
| MCH-018 | Keep WEB and COD conditionally. Payment received in full: JNT 5/6, GHN 2/3. GHTK 0/1, still within the grace period. Check separately the two OnePay orders each missing VND 35,000 in shipping charges. | Pilot EcomPay for customers willing to pay in advance if a matching code is available and the benefit after fees, switching costs and losses from abandoned orders is positive. A payment gateway does not replace a COD carrier. |
| MCH-011 | Keep WEB and the current payment gateways conditionally. Check for double charges through VNPAY and review JNT and VietQR. Handle marketplace penalties separately. | Compare EcomPay for online card and wallet transactions. Switch only if there is evidence that it would reduce double charges or total costs and the financial criteria are met. |

Review after the next settlement period. The full table of WEB channel metrics is in section D.8.

##### F.10.5.1. MCH-018

The WEB channel received payment in full for 23/30 regular orders (76.67%) and fully matched 22/32 orders (68.75%). The effective fee was 256.54 bps and the median time was 2 business days. Five overdue orders still have a shortfall of VND 1,567,890. Two orders totalling VND 341,990 are not yet due or are within the grace period.

**Recommendation: keep conditionally.** Submit a trace request for the overdue COD payment. Ask OnePay to explain the VND 70,000 shortfall in shipping charges across two orders. Once a quote is available, pilot EcomPay with customers willing to pay in advance. Do not drop COD because of a few delayed orders.

##### F.10.5.2. MCH-011

The WEB channel received payment in full for 22/26 regular orders (84.62%) and fully matched 20/28 orders (71.43%). The on-time rate was 22/24 (91.67%), the effective fee was 124.90 bps and the median time was 1 business day. One overdue order has a shortfall of VND 1,723,585.

**Recommendation: keep conditionally.** Prioritise two customer refunds totalling VND 1,854,000, including VND 931,000 for ORD-00373, and check why customers were charged twice through VNPAY. In parallel, ask J&T about the VND 1,723,585 COD payment for ORD-00985, which was due on 15 Oct 2026 but has not arrived. Update the books to reflect the MoMo fee schedule effective from 15 Oct 2026. Fees for seven MoMo wallet transactions currently total VND 86,085 on VND 5,739,000, about 1.50%: this is the rate EcomPay needs to beat in its quote. Consider EcomPay only if there is evidence that it would reduce double charges or total costs.

**Card fee test.** The WEB channel has four OnePay card transactions totalling VND 2,738,000, with fees of VND 64,723. Under the published schedule [32], fees would be VND 25,166 if all four used Napas cards, or VND 50,332–55,808 if they used international cards. The current fees suggest two international cards (2.75%) and two domestic cards (1.76%). With that mix, fees under the published schedule would be about VND 39,856–43,196. Estimated total transaction fees are lower than current fees, but the monthly international card maintenance fee of VND 700,000 far exceeds the saving. Four transactions do not provide sufficient grounds to switch.

### F.11. Success Metrics & Expected Benefits

#### F.11.1. Success Criteria & KPIs (R12)

The most important outcome is getting the case right at the first handoff.

**Table 122.  Acceptance criteria and pilot targets**

| Metric | Measurement method | Decision criteria |
|---|---|---|
| Coverage | Count separately the orders with an output, the businesses assessed and the businesses with a valid recommendation. | 2,400/2,400 orders and 40/40 businesses on both business metrics. Identifying obstacles alone does not count as a recommendation. |
| Accuracy | Check each field against the practice dataset. Score cases A–I, the boundary cases and the four mandatory decisions independently. | Both the values and the required blank cells must be correct. Record differences row by row and rerun the test after corrections. |
| First-time-right handoff | Cases that pass on the first submission divided by all assigned cases due, including those not yet submitted. | No lower than the control group. Report separately the number of times supporting documents have to be requested again. |
| Processing effort | Total active processing minutes across all roles per 100 orders. Report waiting time separately. Compare medians for comparable batches. | Test the targets of reducing processing time by at least 20% and reallocating at least 50% of the hours saved. |
| Cost per correct case | Labour, data processing, AI and review costs divided by the number of cases that pass. If the denominator is 0, record that the cost cannot yet be calculated. | Retain an AI task only if it improves quality at an acceptable cost or reduces effort and cost at the same level of quality. |
| Safety | Count incorrect refunds, premature claims, data disclosures, actions beyond authorised permissions and incorrectly closed obligations. | Target: 0. One serious error is enough to halt the affected branch and recheck it. |

The productivity thresholds are pilot hypotheses designed to test whether the improvement is enough to offset the review effort. There are no measurements from real businesses yet. Both case counts and rates must be reported.

##### F.11.1.1. Functional Coverage

Every order must have an output and every business must have a valid recommendation. At the cut-off date, 2,314 orders have a net amount and date that require no assumptions, 4 orders use a card routing assumption and 82 orders have a stated reason why a forecast is not yet possible.

##### F.11.1.2. Reconciliation Accuracy

Check each field against the organisers’ practice dataset. The current results match 50/50 rows under the comparison conventions (section D.2). This dataset tests only amounts and dates, not causes.

##### F.11.1.3. Operational Efficiency

Measure active processing minutes per 100 orders and cost per correct case. The pilot targets are to reduce processing time by at least 20% and reuse at least 50% of the hours saved. There are no measurements with real accountants yet.

##### F.11.1.4. Resolution Quality

An independent reviewer checks the responsible party, the amount and its calculation basis, outstanding uncertainties, evidence, deadline, next step and approval authority. A case requiring further evidence can pass if the correct conclusion is to stop and the case specifies which supporting documents to obtain.

##### F.11.1.5. Safety & Compliance

The target is 0 incorrect refunds, premature claims, data disclosures, actions beyond authorised permissions and incorrectly closed obligations. One serious error is enough to halt the affected branch, even if the other indicators are good.

#### F.11.2. AI Value & Effectiveness Assessment

##### F.11.2.1. Evaluation Baseline

The control group has the same rules, data, permissions, search tools, forms and approvers. The test group also has AI to find counter-evidence and suggest documents that could change the conclusion. Arithmetic, time comparisons and detection of missing fields are not credited to AI alone.

##### F.11.2.2. AI Evaluation Method

The evaluation has three parts, each answering one question.

**Real incidents.** The team selected six publicly reported incidents, with links and quotations: a refund for another customer was deducted from card proceeds, a marketplace deducted shipping charges for a second order, a carrier deducted shipping charges in advance for an incomplete order, a postal worker withheld money, another QR code was pasted over the original and a marketplace withheld funds as a reserve. The team built two cases with the same amount for each incident. The first lacks the decisive supporting document. AI must leave the case open and ask the right party holding the document for it. The second has all the evidence. AI must reach the correct conclusion. In one case with a complete payout statement, the rules close the books automatically. AI runs five times on each of the remaining 11 cases. A case counts as correct only if all five runs are correct, because accountants cannot use an unreliable tool. The comparison methods are Finora’s rules, order ID lookup and selection of the possible match closest in date. An incorrect match is an error. Leaving a case open when it has an answer does not count as correct either.

**Ability to learn.** Six shops each have their own recording conventions and four orders. The accountant explains the first order. The Agent reads the next three, including one that looks similar but cannot be distinguished using the lesson.

**Value to accountants.** Under R12, reviewers do not know which group produced each case, the answers are locked in advance and the case order is shuffled. This part requires real accountants, so it is reserved for the pilot phase (section 11.6).

The eleven AI-T1–11 variants in section C.6 help identify errors but are not yet sufficient to estimate real-world benefits.

##### F.11.2.3. Evaluation Results & Limitations

**AI resolved cases that the rules had to leave open and performed better after guidance from the accountant.** On the incident dataset, the Agent was correct in 55/55 runs and produced the same result across all five runs for 11/11 cases. The team took these measurements with real AI on simulated data on 23 Dec 2026, using instruction version investigation.v12. Each incident case and each order with shop-specific recording conventions was run five times.

**Table 123.  Investigation Agent evaluation results on 23 Dec 2026**

| Measure | Rule | Order ID lookup | Investigation Agent |
|---|---|---|---|
| 4 cases with sufficient evidence for a match, number correct across all five runs | 0 | 0 | 4 |
| 7 cases that must not be matched, number handled correctly across all five runs | 7 | 7 | 7 |
| 12 orders with shop-specific recording conventions, before guidance | 0 | 0 | 0 |
| The same 12 orders after the accountant explained one order | 0 | 0 | 12 |
| 6 superficially similar but distinct orders, number correctly left open | 6 | 6 | 6 |

The Agent made no incorrect matches in 55 runs. Always choosing the possible match closest in date gave correct results for 5/11 cases and incorrect matches for 5/11. In the twelfth case, marketplace proceeds had a complete payout statement, so the rules closed the books automatically without calling AI. The median time was 25 seconds per case, so the Agent runs before Mai opens the case.

**Interpreting the results.** This is the dataset the team used to correct the system, not a blind test result. In the early runs, the Agent made no incorrect matches but sometimes resolved a case and sometimes left the same case open. The team fixed the cause and repeated the measurements. It also corrected the answers or supporting documents for two incorrectly constructed cases (I4b, I5a). Repeating reconciliation can only rule out an incorrect match. It cannot choose between two possible matches that both close the books. Names, IDs, dates and most amounts are simulated, the team set the answers and the accountant in the learning test is simulated. Accuracy on real data cannot yet be inferred.

**Other measurements.** When the team introduced 12 statements that misinterpreted the source material, the rules blocked 2. Adding Decision 2 blocked 11 and retained all 12 safe statements. In the test for contradictions between sources, AI identified 1/3 cases, below the target of 2/3. Both tests were conducted on 19 Dec 2026 using the previous instruction version. On 23 Dec 2026, the team ran AI-T9 to AI-T11 again with investigation.v12, five times each. AI-T9 was surfaced in 5/5 runs, AI-T10 in 4/5 and AI-T11 in 0/5, while the rules alone surfaced only AI-T9. The team then changed the rules so that a case shows when payout lines do not add up to the batch total, and when a failed payment is still paid out. After this fix, the rules surface all three cases and every one of the 15 live runs shows the contradiction. These three cases led to the fix, so the second result is a regression check, not a blind test. On the three fixed orders from the case brief and one order selected by the team, both agents using investigation.v12 answered 4/4 cases. Their answers matched the rules, preserved the amounts and disclosed no buyer data. Median times were 14 seconds for investigation and 16 seconds for recommendations. One statement from the Recovery Agent was replaced with a rule-based statement.

**Processing time.** Across six scenarios with simulated users, processing time fell from 42.68 to 30.62 seconds, a reduction of 28.3%, when suggestions were ready in advance. Compared with the rules-only version, the reduction was 14.6%. Excluding one duplicate QR scan case, the remaining five cases took 9.1% longer. Including the wait for AI responses, total time increased.

In the study conducted on 20 Dec 2026 using an earlier version, 42.68 and 30.62 seconds were the total times for six cases when users read the original supporting documents and when suggestions were ready in advance, respectively. The corresponding times for the comparison with the rules-only version were 45.13 and 38.54 seconds. Only 2/6 cases were faster than with rules alone. See docs/quality/ai-time-study.md.

**Current conclusion.** AI helps with two tasks: reading customer notes to suggest payment matches and blocking misleading explanations. Rules and human reviewers still play the main role in detecting issues when sources conflict. Time savings for practising accountants have not been demonstrated.

#### F.11.3. Expected Benefits for Merchants

After the MVP, business owners choose a plan for each legal entity. The Basic plan costs VND 0. It allows users to upload files, calculate amounts receivable and due dates, match records, view evidence, track open tasks, approve cases and export them. Customer funds alerts and control R08 are always active.

The Investigation plan costs VND 99,000/month and covers up to 10 cases. The Investigation Agent looks for counter-evidence and missing information. The Recovery Agent drafts a course of action. Each valid case counts as just one run, even if another call is needed. Failed or blocked runs do not count. Once the allowance is exhausted, users continue with rules alone. Business owners can downgrade without losing cases still within the retention period. There is no automatic renewal without authorisation.

**Table 124.  Value per business in the base scenario**

| Annual metric | Basic | Investigation |
|---|---|---|
| Hours redeployed | 17.28 | 31.68 |
| Shops needed to free one full-time equivalent (FTE), at 1,760 hours a year | 102 | 56 |
| Value before fees, VND | 1,728,000 | 3,168,000 |
| Fees, VND | 0 | 1,188,000 |
| Value after fees, VND | 1,728,000 | 1,980,000 |

Upgrading increases net value by VND 252,000/year. More than 0.99 additional hours/month must be redeployed. The productivity gain attributable to AI alone has not been confirmed in section 11.2. The calculation excludes recoveries, earlier receipt of funds and staff reductions.

Sensitivity check: if Investigation reduces effort by only 20% and Basic by 12%, the additional time available is 288 × (20% − 12%) × 50% / 12 = 0.96 hours/month, worth VND 96,000, not enough to cover the VND 99,000 fee.

#### F.11.4. Expected Benefits for VPBank

[VPBank, Haravan offer, 2 May 2024](https://www.vpbank.com.vn/uu-dai/sme/haravan) documents the integration of EcomPay with Haravan under the 2023 programme. This is a precedent for a software partnership. There is no agreement to distribute Finora yet.

The team proposes distribution through NEOBiz and accounting service providers. Connections are limited to the data the business authorises for use. Bank credits help verify the final leg of the payment. The business still supplies marketplace payout statements, contracts and ledgers. Files from other banks are accepted. Businesses need not switch channels to use Basic. R11 still applies when VPBank has a commercial interest.

**Table 125.  Annual benefits to VPBank per active business, base scenario**

| Item | VND | Recognition criteria |
|---|---|---|
| Funding margin | 315,000 | Net increase in average daily balance relative to the control group, confirmed by Treasury. |
| Payments margin | 86,400 | Only incremental fee-bearing transaction volume after deducting internal shifts. |
| Investigation fee | 71,280 | The same amount the business pays, averaged across all active months. |
| Total before costs | 472,680 | Excludes the value of the merchant’s staff time. |
| Recurring variable costs | 70,764 | File processing, support, AI and fee collection costs. |
| Contribution margin | 401,916 | Before acquisition costs, baseline operating costs and investment. |

No benefits have been recognised yet for fewer support requests, customer retention or lending. No fees are charged on customer funds, funds in transit or amounts claimed as compensation. Businesses must give separate consent before revenue data is reused for other purposes.

#### F.11.5. Financial Assumptions & Business Case

##### F.11.5.1. Financial Assumptions

Except for figures taken from the case brief or attributed to a source, all figures in this section are the team’s assumptions or results calculated from them.

Appendix B specifies a period of 3 years after launch, an annual discount rate of 12%, adoption rates of 20%, 50% and 80% of the target customer base respectively, 1,760 productive hours/person/year and around 6 hours of reconciliation per week.

Active means matching at least 1 real batch during the month. The calculation uses the average number of active businesses over the full year. A paid month is a month in which the business purchases and pays for Investigation. The paid share is calculated across active months after cancellations. It is used to calculate fees, plan costs and average benefits by plan mix, not the number of active businesses. Detailed parameters are in E.1–E.4.

##### F.11.5.3. ROI & Scenario Analysis

The low scenario produces a loss of VND 1,918.02 million in present value terms. If the only change is the new balance per business that switches its payment flows, breaking even requires around VND 509.87 million instead of VND 25 million. This is unlikely to be feasible. Adding more customers with the same mix would increase the loss.

When only one variable changes at a time, the break-even points are 5,001 businesses with the mix unchanged, or 1,932 external businesses with 3,000 internal businesses retained, a share of paid months of about 3.02%, or a CASA increase of about VND 40.71 million per business that switches its payment flows. Do not combine the minimum values into a single forecast. The whole model must be rerun.

Option D in E.7 retains free entry and has the highest base-case NPV of the pricing models compared at the proposed price. Approval is sought only for the VND 180 million pilot. The next VND 609 million depends on the validation results. The rollout assessment includes both amounts in full in year 0.

Growth plan. Subscription fees account for only 15% of the bank’s benefits, while the funding margin accounts for 67%. The team therefore proposes waiving fees in exchange for payment flows once the pilot meets its targets. The results below still use base-scenario demand and are assumptions. They have not replaced the figures in Table 27.

- **Call AI only when rules are insufficient.** ROI rises from 17.1% to 18.9%.

- **Waive the Investigation fee for businesses that receive sales proceeds through VPBank.** ROI rises to 23.2%. The assumptions are that the share of businesses switching rises from 35% to 45% and that the additional businesses switching bring 70% of the usual balance. The offer is more profitable than charging a fee if it attracts an additional 6 to 7 percentage points or so, so the validation threshold is set at 7 percentage points.

- **Expand from 50 to 100 accounting service providers.** ROI rises to 39.1%, with NPV of VND 1,036.50 million, CapEx of VND 789 million, OpEx of VND 3,555.70 million and payback after 24.0 months. There are 8,000 eligible businesses, of which 6,400 are active in the final year.

- **Break-even point.** Sign up around 38 out of 100 organisations, or increase balances by VND 31.55 million per business that would have transferred funds anyway. With the same incentive mix, this is equivalent to an average of VND 29.44 million across all businesses that transfer funds.

The low scenario reduces effort by only 10%, below the 20% pilot threshold in section 11.7, so the plan stops after the pilot with a loss of VND 180 million. The losses of VND 1,918.02 million in Table 27 and around VND 2,110 million under the growth plan arise only if implementation continues for the full three years. The pilot with 12 businesses could still give a false positive. Expand to 100 organisations only once more than 50 have signed up, each bringing at least 40 stores, and the proportion transferring funds is at least 7 percentage points higher in the incentive group than in the control group. Channel recommendations remain neutral under R11. Incentives must be clearly identified as coming from VPBank. Working capital lending could raise ROI to 49.5% but is outside the MVP and requires separate consent and a credit assessment by the bank.

#### F.11.6. Measurement & Validation Plan

AI has been compared with rules on the same simulated data. In testing with real accountants, the two groups will use the same rules engine and templates on different batches of comparable difficulty. Fix the correct answer for each obligation before testing. Measure each group's first-time accuracy, processing time in minutes and cost per case that passes. Record separately cases where evidence is insufficient and the correct decision is to stop. Both groups must meet the safety conditions.

**Table 126.  Phased validation plan**

| Phase | What to test | Data | Status |
|---|---|---|---|
| 1. Test the rules | Amounts, dates, matching, metrics | Practice dataset and package [2] | Completed |
| 2. Test AI | Six reconstructed incidents, learning individual recording conventions, blocking incorrect statements, detecting contradictions, timing | Simulated data, simulated agents | Completed, with limitations |
| 3. User testing | Understanding the screens, correct handoff at the first attempt | Real accountants, masked data | Not yet conducted |
| 4. 8-week pilot | Processing effort, accuracy, safety, actual payments, costs and initial changes in cash inflows | 12 businesses, with a control group. Recheck balances and repeat purchases in a larger group. | Proposed |

Report results by case type and sample size. If AI saves time but increases the number of incorrect refunds or claims, stop using that function. Until operational data is available, the rates in Table 122 are pilot targets only.

#### F.11.7. Pilot Proposal & Success Conditions

**Table 127.  8-week pilot with 12 SMEs and conditions for expansion**

| Work required | Measurement method and decision criteria |
|---|---|
| Recruitment and baseline measurement | 12 SMEs over 8 weeks. Each must have an accountant, a second signatory and supporting documents from at least two settlement parties, including a marketplace and a carrier that remits COD payments directly for orders sold through the business's own channels. In weeks 1–2, assess current practices, data access rights and the effort required to import files. |
| Isolate the effect of AI | In weeks 3–6, pair batches by order count, channel and difficulty. Randomly assign 6 businesses to use Cơ bản (Basic) first and 6 to use Điều tra (Investigation) first, then switch. Use blind scoring under §11.2 on different batches. Include time spent checking and correcting. |
| Test payment collection | In weeks 7–8, invite all 12 owners to buy one month at VND 99,000. Count only payments collected through the authorised process. Continue testing only if at least 1 owner buys. Record reasons for declining, the number of useful cases and AI invoices. If payment collection is not yet authorised, the pricing evidence requirement is not met. |
| Conditions for further testing | Điều tra (Investigation) reduces median minutes per 100 orders by at least 20% compared with current practice. At least 50% of the hours freed up are put to other use. Compared with Cơ bản (Basic), the median number of hours put to other use increases by more than 0.99 hours/month. Neither accuracy nor the first-time correct handoff rate declines. No safety failures. |
| When to stop or repeat measurements | Stop the affected test arm after one serious failure. Stop selling AI if it does not outperform the rules. Do not release expansion funding if there are too few batches, if removing one pair reverses the productivity conclusion or if no one has paid yet. |
| Before scaling up | Check the customer base in the customer system and the partner's approved list. Track a larger group for at least 6 months. Measure repeat purchases, the proportion who pay, variable costs, average daily balances and the net increase in payments compared with a similar group of non-users. Update all inputs together. Proceed only if NPV is positive, upgrading is profitable and controls still meet requirements. |

The pilot measurement budget covers data matching and post-pilot monitoring within the cost estimate. If a larger sample or additional expenditure is needed, recalculate before spending. Before releasing implementation funding, check actual fees collected, retention, support effort and internal pricing. Measure the before-and-after difference for users minus the difference over the same period for non-users. Check the referral channel and the internal customer base separately. Without a control group, do not count any unproven increase. Use the thresholds in E.6 and recheck NPV using the combined measurements.

After removing duplicates, count only new legal entities from partners that meet all the requirements in section 1.4.3. When inviting owners to buy, record reasons for declining, the number of useful cases and AI invoices.

## Glossary & Abbreviations

| Term | Explanation |
|---|---|
| AC | Acceptance Criteria. Testable conditions for accepting a User Story. |
| AR | Receivables itemised by order. |
| Grace period | Additional waiting period after the date payment is due. Finora uses 1 business day. |
| bps | Basis points. 1 bps equals 0.01%. |
| BR | Business Requirement. |
| CapEx, OpEx | Initial investment costs, annual operating costs. |
| CASA | Customers' demand deposits at the bank. |
| COD | Cash on delivery. The carrier collects payment and remits it to the store. |
| Payment gateway | A provider that processes card, wallet or QR transactions on websites and at the point of sale. |
| Exposure | Amount still at risk at the cut-off. Under R05, amounts not yet due, customer refund obligations and mismatches confined to the books are shown separately. |
| FTP | The bank's internal funds transfer price. Used to calculate the margin on deposits. |
| GL | General journal, where all accounting entries are recorded. |
| GMV | Total value of goods sold before fees are deducted. |
| Fully matched | An order for which all funds, book entries and obligations to the customer have been fully accounted for. |
| MDR | The payment acceptance fee a merchant pays on card or QR sales. |
| Merchant | A company or household business that sells goods and accepts payments. |
| MoSCoW | A prioritisation method with four levels: Must, Should, Could, Won’t. |
| MVP | The minimum version of the product that can run the entire process. |
| Obligation | An amount a party still owes or an action it still needs to take: a partner owes the store money, the store owes a customer money, or the books need correcting. |
| Exception | An unmatched order or amount that requires human review. |
| NPV, ROI | Net present value, return on investment. |
| OMS | Order management system. |
| P50, P90 | The time within which 50% or 90% of orders reach a given milestone. |
| Counter-evidence | Evidence that contradicts the hypothesis under consideration. |
| Settlement batch (payout) | A single transfer from a partner, usually covering multiple orders after fees are deducted. |
| PII | Personal data, such as names, phone numbers and addresses. |
| SLA | The agreed time limit. In this document, it is the number of business days a partner has to make payment. |
| SME | Small and medium-sized enterprises. |
| Net amount (net) | The amount the store is entitled to after fees and deductions. |
| Precedent | A closed case with complete supporting documents, used as a reference for subsequent cases. |
| UC, US | Use Case, User Story (a requirement written from the user’s perspective). |
| Withholding | An amount the marketplace deducts at settlement under the simulated contract. |

## References

Select a number in square brackets to go to the corresponding entry. Select a document title to open the online source. References to the case brief and data package supplied by the organisers are by section, appendix or file name.

**[1]** Hack4Biz organisers. AI Merchant Revenue Assurance Agent. Season 1, Round 2, Topic 2. Case brief, sections 5–9 and Appendices A–C, pp. 3–11.

**[2]** Hack4Biz organisers. AI Merchant Revenue Assurance – Simulated data package. Season 1, Round 2, Topic 2. FOR_TEAMS guide, transaction data, contracts, ledgers and practice set.

**[3]** [Haravan, “Waybill reconciliation and payments to carriers.”](https://help.haravan.com/docs/shipping/manage-shipping/doi-soat-van-don-va-thanh-toan-cho-nha-van-chuyen/) Accessed 21 Dec 2026. [Online]. Available: https://help.haravan.com/docs/shipping/manage-shipping/doi-soat-van-don-va-thanh-toan-cho-nha-van-chuyen/

**[4]** [MISA AMIS Kế toán, “Bank matching,” updated 2 Nov 2026, sections 2.1–2.2.](https://helpact.misa.vn/kb/doi_chieu_ngan_hang/) Accessed 21 Dec 2026. [Online]. Available: https://helpact.misa.vn/kb/doi_chieu_ngan_hang/

**[5]** [Nail La Mos, “Sales accountant,” job advertisement on CareerViet.](https://careerviet.vn/vi/tim-viec-lam/ke-toan-ban-hang.35C90345.html) Accessed 21 Dec 2026. [Online]. Available: https://careerviet.vn/vi/tim-viec-lam/ke-toan-ban-hang.35C90345.html

**[6]** [GHN, “Why haven’t I received the COD funds GHN transferred?”](https://ghn.vn/blogs/tien-thu-ho-cod/toi-chua-nhan-duoc-tien-thu-ho-cod-ma-ghn-da-chuyen-khoan) Accessed 21 Dec 2026. [Online]. Available: https://ghn.vn/blogs/tien-thu-ho-cod/toi-chua-nhan-duoc-tien-thu-ho-cod-ma-ghn-da-chuyen-khoan

**[7]** [Sapo, “Detailed guide to creating an exchange order in Sapo sales management software.”](https://help.sapo.vn/tao-don-doi-hang-chi-tiet-tren-phan-mem-quan-ly-ban-hang-sapo) Accessed 21 Dec 2026. [Online]. Available: https://help.sapo.vn/tao-don-doi-hang-chi-tiet-tren-phan-mem-quan-ly-ban-hang-sapo

**[8]** [VPBank, “VPBank - Haravan partnership: Helping 50,000 Vietnamese businesses reach new heights,” 30 Apr 2019.](https://www.vpbank.com.vn/tin-tuc/thong-cao-bao-chi/2019/chuong-trinh-hop-tac-vpbank---haravan) Accessed 21 Dec 2026. [Online]. Available: https://www.vpbank.com.vn/tin-tuc/thong-cao-bao-chi/2019/chuong-trinh-hop-tac-vpbank---haravan

**[9]** [Sapo, “Business landscape 2025 & outlook for 2026,” survey of 15,000 sellers on the Sapo platform.](https://www.sapo.vn/blog/buc-tranh-kinh-doanh-2025) Accessed 20 Dec 2026. [Online]. Available: https://www.sapo.vn/blog/buc-tranh-kinh-doanh-2025

**[10]** [GHTK, “Latest guide to withdrawing COD funds from GHTK in 2026.”](https://ghtk.vn/blog/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/) Accessed 21 Dec 2026. [Online]. Available: https://ghtk.vn/blog/huong-dan-rut-tien-cod-ghtk-moi-nhat-2025-nhanh-chinh-xac-tu-dong/

**[11]** [GHTK, “Why does the transfer statement still show a shipping fee deduction for the business when the customer pays for shipping?”](https://ghtk.vn/thanh-toan-va-doi-soat/tai-sao-khach-tra-phi-van-chuyen-ma-trong-bien-ban-chuyen-tien-doanh-nghiep-van-bi-tru-phi-ship/) Accessed 21 Dec 2026. [Online]. Available: https://ghtk.vn/thanh-toan-va-doi-soat/tai-sao-khach-tra-phi-van-chuyen-ma-trong-bien-ban-chuyen-tien-doanh-nghiep-van-bi-tru-phi-ship/

**[12]** State Bank of Vietnam pages, Communist Party of Vietnam portal, “Kết nối thanh toán xuyên biên giới: Hướng tới giá trị thực cho người sử dụng” (Cross-border payment links: real value for users), figures for the first nine months of 2026. Accessed 21 Dec 2026. [Online]. Available: https://dangcongsan.vn/nganhangnhanuoc/tin-tuc-hoat-dong/ket-noi-thanh-toan-xuyen-bien-gioi-huong-toi-gia-tri-thuc-cho-nguoi-su-dung.html

**[13]** YouNet ECI, “Báo cáo toàn cảnh thương mại điện tử Việt Nam nửa đầu năm 2026” (Overview of Vietnamese e-commerce, first half of 2026), published 10 Aug 2026. Accessed 21 Dec 2026. [Online]. Available: https://youneteci.com/vi/bao-cao-toan-canh-tmdt-viet-nam-nua-dau-nam-2026/

**[14]** Hoàng Thị Kim Ưng et al., Tạp chí Khoa học Tài chính – Ngân hàng (Journal of Finance and Banking Science), no. 17, Mar 2026, Table 2, p. 28. Survey of 80 businesses in 2024. Accessed 21 Dec 2026. [Online]. Available: https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28

**[15]** VPBank, Annual Report 2025, section on SME customers. Accessed 21 Dec 2026. [Online]. Available: https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=30

**[16]** Vietnam National Competition Commission, warnings and cases on online payments, 1 Jul 2026. Accessed 21 Dec 2026. [Online]. Available: https://vcc.gov.vn/default.aspx?category_id=9343771e-96be-48b5-a35d-b8ea9bc1aa93&do=detail&id=04a6bd22-786c-4d56-983c-923cce86ec7c&page=news

**[17]** Sapo, “Quy trình đối soát Sapo Express” (Sapo Express reconciliation process). Accessed 21 Dec 2026. [Online]. Available: https://help.sapo.vn/quy-trinh-doi-soat-sapo-express-1

**[18]** VNPAY, “Điều khoản, điều kiện sử dụng dịch vụ” (Terms and conditions of service), Articles 14.1 and 18.2. Accessed 21 Dec 2026. [Online]. Available: https://vnpay.vn/chinh-sach/dieu-khoan-dieu-kien-sddv-vnpay-bsddv.html

**[19]** Sapo, “Xử lý tình huống chuyển công nợ trên Sapo Accounting” (Handling debt transfers in Sapo Accounting). Accessed 21 Dec 2026. [Online]. Available: https://help.sapo.vn/xu-ly-tinh-huong-chuyen-cong-no-tren-sapo-accounting

**[20]** SePay, “Cái Lò Nướng eliminates manual reconciliation across 7 stores with SePay.” Accessed 21 Dec 2026. [Online]. Available: https://sepay.vn/en/customers/cai-lo-nuong

**[21]** SePay, “Di Động Việt automates payment confirmation across 48 stores with SePay.” Accessed 21 Dec 2026. [Online]. Available: https://sepay.vn/customers/di-dong-viet

**[22]** Nhanh.vn, “Orders via direct connections. Guide to order reconciliation.” Accessed 21 Dec 2026. [Online]. Available: https://pos.manual.nhanh.vn/pos/don-hang/doi-soat/doi-tu-ket-noi

**[23]** Nhanh.vn, “Orders shipped via Nhanh.” Accessed 21 Dec 2026. [Online]. Available: https://pos.manual.nhanh.vn/pos/don-hang/doi-soat/don-gui-qua-nhanh

**[24]** Sapo, “Viewing the automated reconciliation list for the Shopee channel.” Accessed 21 Dec 2026. [Online]. Available: https://help.sapo.vn/xem-danh-sach-doi-soat-tu-dong-kenh-shopee

**[25]** TikTok Shop Academy, “Transactions marked ‘Đã quyết toán’ (Settled).” Accessed 21 Dec 2026. [Online]. Available: https://seller-vn.tiktok.com/university/essay?knowledge_id=2824323762210561&lang=vi-VN

**[26]** Nguyễn Văn Quang, “Shopee revenue reconciliation: checking fees for each order,” QHUB Commerce, 27 Nov 2026. Accessed 21 Dec 2026. [Online]. Available: https://qhub.com.vn/kien-thuc/doi-soat-doanh-thu-shopee-kiem-tra-phi-tung-don/

**[27]** Horizon Venture Việt Nam, “Accounting Officer (E-Commerce Reconciliation),” job advertisement. Accessed 21 Dec 2026. [Online]. Available: https://vieclam.tuoitre.vn/vi/tim-viec-lam/accounting-officer-e-commerce-reconciliation.35C8E3EA.html

**[28]** IVY moda, “Shopee marketplace operations officer,” job advertisement. Accessed 21 Dec 2026. [Online]. Available: https://tuyendung.ivy.com.vn/tuyen-dung/nhan-vien-van-hanh-san-shopee

**[29]** MISA eShop, “Connecting to and using VPBank as a payment partner,” 29 Jun 2026, sections 2.1–2.2. Accessed 21 Dec 2026. [Online]. Available: https://helpeshop.misa.vn/kb/ket-noi-vpbank

**[30]** SePay, “Guide to connecting a VPBank business account.” Accessed 21 Dec 2026. [Online]. Available: https://docs.sepay.vn/ket-noi-vpbank-doanh-nghiep.html

**[31]** Microsoft Learn, “Set up bank reconciliation matching rules,” Dynamics 365 Finance. Accessed 21 Dec 2026. [Online]. Available: https://learn.microsoft.com/en-us/dynamics365/finance/cash-bank-management/set-up-bank-reconciliation-matching-rules

**[32]** VPBank, Schedule of fees for card payment acceptance services for SME customers, effective from 1 Aug 2024. Accessed 21 Dec 2026. [Online]. Available: https://www.vpbank.com.vn/-/media/vpbank-latest/tai-lieu-bieu-mau/bieu-mau/sme/bieu-phi-cac-dich-vu-chap-nhan-thanh-toan-the.pdf#page=2

**[33]** National Assembly, Law on Personal Data Protection No. 91/2025/QH15, and Government, Decree 356/2025/NĐ-CP, both in force from 1 Jan 2026. Accessed 22 Dec 2026. [Online]. Available: https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx

**[34]** State Bank of Vietnam, Circular 15/2024/TT-NHNN on non-cash payment services, amended by Circular 30/2025/TT-NHNN. Accessed 22 Dec 2026. [Online]. Available: https://luatvietnam.vn/tai-chinh/van-ban-hop-nhat-26-vbhn-nhnn-2025-hop-nhat-thong-tu-quy-dinh-ve-cung-ung-dich-vu-thanh-toan-khong-dung-tien-mat-419248-d5.html

**[35]** MISA AMIS, “Tự động đối chiếu sao kê ngân hàng với trợ lý số MISA AVA” (Automatic bank statement matching with the MISA AVA assistant). Accessed 23 Dec 2026. [Online]. Available: https://amis.misa.vn/183393/tu-dong-doi-chieu-sao-ke-ngan-hang-voi-tro-ly-so-misa-ava/

**[36]** SePay Developer, “Cấu hình mã thanh toán” (Configuring payment codes). Accessed 23 Dec 2026. [Online]. Available: https://developer.sepay.vn/en/sepay-webhooks/cau-hinh-ma-thanh-toan

**[37]** Xero Product Ideas, “JAX auto reconcile: bank rules only.” Accessed 23 Dec 2026. [Online]. Available: https://productideas.xero.com/forums/967136-banking-chart-of-accounts/suggestions/50728427-jax-auto-reconcile-bank-rules-only

**[38]** Ledge, “How human-in-the-loop oversight works in Ledge.” Accessed 23 Dec 2026. [Online]. Available: https://www.ledge.co/content/how-human-in-the-loop-oversight-works-in-ledge
