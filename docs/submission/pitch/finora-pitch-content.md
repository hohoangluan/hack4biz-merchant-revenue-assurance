# Finora — Project Overview deck: content & speaker script

Status: draft v1, 20/12/2026. Replaces the old `docs/submission/deck/` storyline.
Format: .pptx, 10 slides including cover. English main text, Vietnamese subtitle. No animation required: every slide must read cleanly as a static page (PowerPoint, Google Slides, PDF).
Rules: ≤ ~40 words of body text per slide. Every number carries a source line. Assumptions are labelled `Assumption`; persona is labelled `Illustrative`.

Storyline: who → where money leaks → why today's tools fall short → what Finora does → how it is built → why trust it → value for merchant → value for VPBank → is it worth it.

Visual callback: slide 3 and slide 5 use the **same order-journey diagram**. Slide 3 shows the leaks; slide 5 adds the Finora lane underneath.

---

## Slide 1 — Cover

- **Title:** Finora
- **Subtitle (EN):** Revenue assurance for merchant accountants
- **Subtitle (VN):** Trợ lý đối soát doanh thu đa kênh cho kế toán doanh nghiệp
- Team name · VPBank Hack4Biz S1 · Topic 2

Speaker notes (VN): "Chào ban giám khảo. Chúng tôi là đội …, sản phẩm Finora — trợ lý đối soát doanh thu dành cho kế toán doanh nghiệp bán hàng đa kênh."

---

## Slide 2 — Meet the merchant & its accountant

- **Title:** Meet the merchant and the person who reconciles its money
- **VN:** Doanh nghiệp mục tiêu và công việc của kế toán

**Left — persona card (Illustrative):**
- Fashion brand, Ho Chi Minh City, 15–30 staff
- Sells on Shopee, TikTok Shop, own website, COD carriers, one store
- 1 accountant · owner approves

**Centre — the accountant's rhythm:**
| Daily | Weekly | Monthly |
|---|---|---|
| Download marketplace reports · check wallet & bank credits | Match orders to payouts · chase COD · check fees & refunds | Statement vs books · journal entries · tax figures |

Big number: **~6 h / week** reconciling across **5 systems**.

**Right — two role tags:**
- **User:** Merchant accountant — *finds and fixes revenue gaps*
- **Decision-maker:** Business owner — *approves actions, picks channels*

**Footer — target segment:** Retail SME · ≥2 sales channels · ≥2 settlement parties · has an accountant and a second approver.

Source line: Persona illustrative · N18 (80 fashion & supplement SMEs, HN/HCMC, 2024) · N19 job posting · Case App. B (6 h/week) · App. C.

Speaker notes (VN): "Hãy hình dung một thương hiệu thời trang ở TP.HCM, bán trên Shopee, TikTok Shop, website, giao COD và có một cửa hàng. Doanh nghiệp có một kế toán và chủ là người duyệt. Mỗi ngày kế toán tải bảng kê từ sàn, kiểm tiền về ví và tài khoản; mỗi tuần ghép đơn với tiền về, đuổi theo tiền COD, kiểm phí và hoàn; cuối tháng khớp sao kê với sổ để ra số thuế. Năm hệ thống, năm loại mã khác nhau, khoảng sáu giờ mỗi tuần. Người dùng của Finora là kế toán; người quyết định là chủ doanh nghiệp. Chúng tôi chọn SME bán lẻ có ít nhất hai kênh và hai bên quyết toán — nơi bài toán thật sự khó."

---

## Slide 3 — Where money leaks in an order's journey

- **Title:** One order, six hand-offs — and money can leak at every one
- **VN:** Hành trình một đơn hàng và những điểm rò tiền

**Main visual — journey (left → right):**
`Order → Payment → Delivery / COD → Settlement → Bank credit → Books`

**Branches under each step (small tags, colour = type):**
| Step | Branch | Type |
|---|---|---|
| Payment | Charged twice · refund not synced | 🔴 Customer's money |
| Delivery / COD | Carrier collected, not remitted | 🟠 Money at risk |
| Settlement | Fee above contract · wrong penalty | 🟠 Money at risk |
| Bank credit | Lump-sum payout, no order ref | ⚪ Hard to trace |
| Bank credit | Still inside settlement window | 🟢 In transit — *not a loss* |
| Books | Books ≠ money received | 🔵 Wrong revenue / tax |

One real example tag on "Charged twice": *e.g. 931,000 VND — bank statement still balanced* (dataset ORD-00373).

**Right panel — what the accountant needs:**
1. Know what I should receive, and when
2. Tell in-transit vs lost vs customer's money
3. Know who must fix it, with evidence
4. Track it to closure and learn from it

**Evidence strip:** 53% lack platform documents · 47% lack refund/discount control · 42% can't reconcile marketplace revenue.

Source line: N18 Table 2 (2024 survey, purposive sample, not additive) · Case §1, App. C · BTC dataset.

Speaker notes (VN): "Một đơn hàng đi qua sáu chặng: đặt hàng, thanh toán, giao và thu COD, sàn quyết toán, tiền về ngân hàng, rồi ghi sổ. Ở mỗi chặng tiền đều có thể lệch. Khách có thể bị thu hai lần — lúc này merchant đang giữ tiền của khách. Hãng vận chuyển thu COD nhưng chưa trả. Sàn trừ phí cao hơn hợp đồng. Tiền về gộp một cục, không có mã đơn. Và có những khoản chỉ đang trên đường về — không phải mất. Khó nhất với kế toán là phân biệt ba thứ: tiền đang về, tiền mất thật, và tiền của khách. Khảo sát 80 SME thời trang cho thấy hơn một nửa thiếu chứng từ từ sàn. Từ đó, kế toán cần bốn điều: biết lẽ ra nhận bao nhiêu và khi nào, phân loại đúng, biết ai phải xử lý với bằng chứng gì, và theo dõi đến khi xong."

---

## Slide 4 — Needs vs today's tools

- **Title:** Every tool sees one segment. None follows the order to the money.
- **VN:** Nhu cầu của kế toán và mức đáp ứng của giải pháp hiện có

**Matrix (rows = needs from slide 3; cells = symbol + ≤4 words):**

| Need | Excel / manual | Sales software (KiotViet, Sapo, Haravan) | Accounting software (MISA) | Bank-feed tools (Base Bankfeeds, Casso, SePay, payOS) | **Finora** |
|---|---|---|---|---|---|
| 1. What & when I should receive | ◐ hand formulas | ◐ per marketplace wallet | ○ sales docs, not cash | ○ sees credits only | ● contract terms by date |
| 2. In-transit vs lost vs customer's | ✗ found late | ◐ unpaid / overdue lists | ○ | ◐ unique refs only | ● every order classified |
| 3. Who fixes it, with what evidence | ✗ gathered by hand | ○ | ○ | ○ | ● owner + evidence pack |
| 4. Track to closure, learn | ✗ Zalo, e-mail | ○ | ○ | ○ | ● lifecycle + memory |

Legend: ● covered · ◐ partly · ✗ not covered · ○ not described in public docs.

**Bottom line (bold):** The gap is the *chain*: order → contract → payout → bank → books → action → approval.
**Honest note (small):** Selling on one marketplace only? Existing tools may be enough.

Source line: Vendor public documentation checked 13/12/2026 (N27–N34) · BRD §06 · not a hands-on product test.

Speaker notes (VN): "Thị trường đã có nhiều công cụ tốt, nhưng mỗi công cụ chỉ thấy một đoạn. Phần mềm bán hàng như Sapo đối soát được ví Shopee. MISA giữ chứng từ bán, nhưng chứng từ bán không chứng minh tiền đã về. Các dịch vụ đọc biến động số dư thấy tiền vào tài khoản, nhưng không biết khoản đó gồm những đơn nào, bị trừ phí gì. Còn việc ai phải xử lý, cần chứng từ gì, theo dõi đến đâu — vẫn nằm trên Excel và Zalo. Khoảng trống là cả chuỗi: từ đơn, theo hợp đồng, qua quyết toán, sao kê, sổ, rồi đến hành động và phê duyệt. Chúng tôi cũng nói thẳng: nếu doanh nghiệp chỉ bán một sàn, công cụ hiện có có thể đã đủ."

---

## Slide 5 — Solution & workflow: Finora on the same journey

- **Title:** Finora: the system assists, humans decide
- **VN:** Giải pháp và quy trình — Finora trên cùng hành trình đơn hàng
- **Principle line:** Code calculates the money · AI explains · People approve

**Main visual:** the slide-3 journey on top (greyed), Finora lane underneath, a vertical connector from each accountant task to its Finora step:

| Accountant today | Finora step | Who |
|---|---|---|
| Collect reports, statements, books | **Ingest & clean** — map columns, mask buyer data | System |
| Work out what is owed and when | **Calculate** — net amount & payout date from the right contract version | Code |
| Hunt for wrong orders | **Detect** — in transit · overdue · customer's money · book gap | Code |
| Phone around for the cause | **Investigate** — reads records, looks for counter-evidence | AI 🔶 |
| Draft the claim, ask for sign-off | **Propose & approve** — action, owner, evidence; 2nd approver > 1M VND or book change | Human ✍️ |
| Follow up on Zalo | **Track to close** — until money arrives | System |
| Experience stays in someone's head | **Learn** — business memory, prevent repeats | AI 🔶 + Human ✍️ |

**Outcome chips (right edge):** Customer's money → refund first · COD overdue → claim net after fee · In transit → wait & recheck · Wrong fee → dispute · Book gap → correction (2 approvers).

**Small screenshot:** accountant work queue (real MVP UI, buyer data masked).

Footer: Two screens — Accountant workspace · Owner screen. Finora never moves money, files claims or posts entries.

Source line: Running MVP · BRD §08 To-Be · Case §6.4.

Speaker notes (VN): "Đây là cùng hành trình đó, giờ có Finora đi cùng. Nguyên tắc của chúng tôi: hệ thống hỗ trợ, con người quyết định. Cụ thể hơn: code tính tiền, AI giải thích, người duyệt. Finora nạp và làm sạch chứng từ, che thông tin người mua. Engine tính số tiền và ngày phải nhận theo đúng phiên bản hợp đồng. Hệ thống phân loại từng đơn: đang về, quá hạn, tiền của khách hay chỉ lệch sổ. Với đơn có vấn đề, AI đọc chứng từ, tìm cả bằng chứng phản bác, rồi đề xuất hành động, người chịu trách nhiệm và bộ chứng từ. Kế toán ký; khoản trên một triệu hoặc có sửa sổ cần người thứ hai. Tiền của khách luôn được xử lý trước; tiền đang về thì chờ, không đòi oan. Finora theo dõi đến khi tiền về và ghi lại kinh nghiệm để lần sau không lặp lại."

---

## Slide 6 — System architecture (L2)

- **Title:** System architecture
- **VN:** Kiến trúc hệ thống (mức component L2)

**Main visual — layers are grouping containers, not a sequence.** Each layer is a labelled box that groups related components; components in different layers talk to each other freely. Blocks inside = component name + one value label (≤5 words). One neutral style; small corner tags mark AI-assisted (🔶) and human-control (✍️) parts.

Suggested arrangement (grid, not a stack): Actors across the top edge, Sources along the bottom edge; in the middle, Understand · Resolve · Prevent & Improve side by side; Knowledge and Trust & Control as tall containers on the left and right that touch every capability group; Data under the capability groups; Experience between Actors and the capabilities.

| Layer | Components / actors |
|---|---|
| **Actors** · *who uses or relies on Finora* | **Merchant accountant** — *works the cases* · **Business owner** — *approves, decides* · **VPBank** — *distributes Finora; receives verified revenue only with consent* · **Counterparties** (marketplaces, carriers, payment providers) — *receive the claims the merchant sends* |
| **Experience** | **Accountant workspace** · **Owner screen** — *two roles, one version of the truth* |
| **Understand** · *what happened?* | **Financial Intelligence** (engine) — *who owes whom, how much, by when* · **Investigation Agent** 🔶 — *why, with counter-evidence* · **Human Verification** ✍️ — *people confirm facts* |
| **Resolve** · *what do we do?* | **Recovery Agent** 🔶 — *right action, ready evidence pack* · **Resolution Lifecycle** — *owner, deadline, tracked to closure* |
| **Prevent & Improve** · *how do we stop it recurring?* | **Prevention & Improvement Agent** 🔶 — *fix repeat causes, compare channels incl. VPBank* |
| **Knowledge** · *what applies here?* | **Policy Intelligence + Policy Agent** 🔶 — *right clause, right date, allowed actions* · **Business Memory** 🔶✍️ — *this shop's past cases, context not evidence* |
| **Trust & Control** | **Trust & Governance** ✍️ — *permissions, 2-person approval, consent, audit, independent AI check* · **Workflow Orchestrator** — *right task, right order, safe retry* |
| **Data** | **Data Integration** — *clean, versioned, masked records* · **Shared State** — *per-merchant, versioned storage* |
| **Sources** · *outside Finora* | Marketplace reports · Payment & e-wallet records · Carrier COD statements · Bank statements · Accounting books |

Interaction arrows: only a few, to show the system is a network, not a pipeline — e.g. Investigation ↔ Policy Agent, Recovery ↔ Policy Agent, Recovery → Trust & Governance (approval), Business Memory → agents (context), Financial Intelligence ↔ Data. Plus one dashed line Actors → Counterparties labelled "sent by people, outside Finora". Keep to ≤6 arrows.

Source line: docs/finora-system-overview.md §2, §4–5 · docs/components/ (L2) · agent-architecture.md (Policy Agent).

> Before build: mark design-only parts with a dashed border per implementation-map (e.g. external policy research and change monitoring). No C-codes on the slide. No bank console in MVP — VPBank is shown as distributor and consented data recipient, not as a screen user.

Speaker notes (VN): "Kiến trúc được gom thành các nhóm để dễ nhìn; các thành phần ở nhóm khác nhau vẫn gọi nhau trực tiếp, không phải một dây chuyền tuần tự. Nhóm Actors là những người dùng và dựa vào Finora: kế toán xử lý hồ sơ, chủ doanh nghiệp duyệt và quyết định, VPBank phân phối sản phẩm và chỉ nhận doanh thu đã xác minh khi merchant đồng ý, còn sàn, hãng vận chuyển và cổng thanh toán là nơi nhận hồ sơ mà merchant tự gửi. Kế toán và chủ dùng hai màn hình nhưng cùng một sự thật. Ba nhóm nghiệp vụ: Hiểu — engine Financial Intelligence tính ai nợ ai, bao nhiêu, khi nào, Investigation Agent tìm nguyên nhân, con người xác nhận sự việc; Xử lý — Recovery Agent đề xuất hành động kèm chứng từ, Resolution Lifecycle theo dõi đến khi tiền về; Phòng ngừa — tìm nguyên nhân lỗi lặp và so phương án kênh, kể cả của VPBank. Nhóm Tri thức, dùng chung cho mọi nhóm nghiệp vụ: Policy Intelligence nay có Policy Agent, bảo đảm mọi số tiền, hạn và hành động trỏ về đúng điều khoản còn hiệu lực; Business Memory giữ kinh nghiệm từng cửa hàng. Nhóm Trust & Control, cũng dùng chung, giữ quyền, phê duyệt hai người, đồng ý và nhật ký. Nhóm Dữ liệu nhận chứng từ từ sàn, ví, hãng vận chuyển, ngân hàng và sổ kế toán. AI chỉ có mặt ở vài khối cần suy luận; phần còn lại là code và kiểm soát."

---

## Slide 7 — Trustworthy AI: control mechanisms

- **Title:** AI suggests inside guardrails — people stay in control
- **VN:** Cơ chế kiểm soát an toàn AI

**Main visual — the life of one AI suggestion, with a control gate at each stage (left → right):**

| Stage | Control | What it prevents |
|---|---|---|
| 1. **Before AI** — input | Approved fields only · buyer data masked · one merchant's scope · text in documents treated as data, never as instructions | Data leaks · prompt injection |
| 2. **AI's boundary** — scope | Engine owns amounts & dates · AI may only read records and pick from an approved action list · no money movement, no claim filing, no journal entry | AI inventing numbers or acting alone |
| 3. **After AI** — output check | Rule checks: amounts, refs and status must match the engine; "in transit = loss" and "action already done" blocked · independent verifier model (Gemini Decision 2, enforce) → pass / review / block | Wrong or harmful explanations |
| 4. **If AI fails** — fallback | Rule-based result, labelled *fallback* — the workflow never stops | Silent failure |
| 5. **Human decision** | Named approver · 2nd approver > 1M VND or any book change · approver can reject or send back · consent recorded before revenue data is reused | Unapproved actions · misuse of data |
| 6. **Always** — traceability | Audit trail: finding → source records → AI source (ai / fallback) → approver | Untraceable decisions |

**Badge row (top right):** AI source shown on every output: `AI` · `Fallback` · `Blocked`.

**Proof line (small, bottom):** Synthetic red-team test 19/12/2026: 12 injected false statements → 0 reached users; 12 correct statements → 0 false alarms; 4/4 injection traps refused. Synthetic data; not a natural error rate. (có cần cái này không)

Source line: Case §6.4 · prompt-engineering.md · evaluation.md · docs/components (AI Verification, Trust & Governance).

> Before build: confirm in code that AI tools are read-only and the action list is fixed (policy catalog), so the slide claims match the running system.

Speaker notes (VN): "Trong kiến trúc vừa rồi có nhóm Trust & Control. Giờ đi sâu vào hai khối đó. Câu hỏi đầu tiên của ngân hàng luôn là: AI sai thì sao? Chúng tôi không trả lời bằng 'mô hình rất giỏi', mà bằng cơ chế kiểm soát ở từng chặng. Trước khi gọi AI: chỉ gửi trường dữ liệu đã duyệt, che thông tin người mua, chỉ trong phạm vi một cửa hàng; nội dung trong chứng từ chỉ là dữ liệu, không phải lệnh. Ranh giới của AI: không tính tiền — engine tính; AI chỉ đọc chứng từ và chọn trong danh sách hành động được phép; không chuyển tiền, không gửi khiếu nại, không ghi sổ. Sau khi AI trả lời: luật kiểm số tiền, mã và trạng thái phải khớp engine; chặn các câu như coi tiền đang về là mất; rồi một mô hình độc lập là Gemini Decision 2 kiểm lại từng câu. Nếu AI lỗi hoặc bị chặn, hệ thống trả kết quả theo luật, có nhãn rõ ràng, quy trình không dừng. Cuối cùng, người có tên mới quyết định — khoản trên một triệu hoặc sửa sổ cần người thứ hai — và mọi bước đều có nhật ký. Chúng tôi đã tự tấn công hệ thống bằng mười hai câu sai: không câu nào đến tay người dùng."

---

## Slide 8 — Value for merchants

- **Title:** Less time chasing, fewer wrong claims, customers paid back first
- **VN:** Giá trị cho doanh nghiệp

**Comparison table:**
| Outcome | Before (Excel) | Today's tools | With Finora |
|---|---|---|---|
| Reconciliation time | ~6 h/week | Faster per channel | **−20% target** (57.6 h/yr freed) |
| Money in transit | Chased as lost | Partly visible | **Waits, no wrong claim** |
| Customer's money | Found late | Not flagged | **Refund proposed first** |
| Claims | Evidence by hand | — | **Evidence pack ready** |
| Know-how | Leaves with staff | — | **Kept as memory** |

**Big numbers (Assumption, base case):**
- **57.6 h** freed per merchant / year · 28.8 h reused
- **15.47 bn VND** merchant value over 3 years (12.96 time · 2.27 recovered · 0.24 earlier cash)

**Mini card — channel advice:** MCH-018: keep website; test VPBank EcomPay only if total fee is lower or money arrives sooner.

Source line: BRD §18 · financial-model.xlsx (Inputs, Unit economics) · App. B · VPBank snapshot 07/12/2026.

Speaker notes (VN): "Với doanh nghiệp, giá trị không chỉ là thời gian. Thời gian đối soát dự kiến giảm khoảng hai mươi phần trăm — gần 58 giờ mỗi năm cho một merchant. Nhưng quan trọng hơn: không còn đòi oan khoản đang về, tiền của khách được đề xuất hoàn trước, và mỗi lần đi đòi đã có sẵn bộ chứng từ. Kinh nghiệm không mất khi kế toán nghỉ việc. Finora còn gợi ý kênh thu tiền: ví dụ MCH-018 nên giữ website, chỉ chuyển sang EcomPay của VPBank nếu phí thấp hơn hoặc tiền về nhanh hơn. Cộng trên cả tệp, kịch bản cơ sở cho khoảng 15,5 tỷ đồng giá trị trong ba năm. Các số này là giả định và sẽ được kiểm chứng qua thử nghiệm."

---

## Slide 9 — Value for VPBank

- **Title:** Delivered and funded by VPBank — what the bank gets back
- **VN:** Giá trị cho VPBank

**Four value levers (icons):**
1. **New CASA balances** — payouts land in VPBank accounts
2. **More payment volume** — merchants switch to MerchantQR / EcomPay where it is genuinely better
3. **Lower cost to serve** — evidence-ready requests, fewer tickets
4. **Verified revenue, with consent** — basis for lending (upside, not in the model)

**Waterfall — one active merchant, one year (base, Assumption):**
CASA 315,000 + Payments 86,400 + Support saved 36,000 = **437,400 VND** − variable cost 300,000 = **137,400 VND** before fixed cost.

**Trust line:** VPBank options are ranked on the same evidence as any provider — no favouritism.

Source line: BRD §18 · financial-model.xlsx Unit economics · Case §6.3, banking notes.

Speaker notes (VN): "Finora được VPBank phân phối và tài trợ. Ngân hàng nhận lại bốn thứ: số dư CASA mới khi tiền quyết toán về tài khoản VPBank; khối lượng thanh toán khi merchant chuyển sang MerchantQR hay EcomPay ở nơi thật sự tốt hơn; giảm công xử lý vì yêu cầu đến đã đủ chứng từ; và dữ liệu doanh thu đã xác minh, có đồng ý của merchant, làm nền cho tín dụng — phần này chúng tôi chưa đưa vào mô hình. Với một merchant hoạt động, ngân hàng thu về khoảng 437 nghìn đồng mỗi năm, trừ chi phí biến đổi còn khoảng 137 nghìn trước chi phí cố định. Và chúng tôi xếp hạng VPBank bằng cùng tiêu chuẩn với mọi nhà cung cấp — merchant tin thì mới ở lại."

---

## Slide 10 — Business case (Case §8.2)

- **Title:** Business case: break-even at ~120k VND per merchant per month — pilot first
- **VN:** Chỉ số tài chính — CapEx, OpEx, lợi ích, ROI theo ba kịch bản

**Top — three KPI cards (base):** CapEx **2.70 bn** · OpEx 3 yrs **4.77 bn** · Bank benefit 3 yrs **1.97 bn**

**Centre — scenario chart/table (VPBank, 3 years, bn VND):**
| | Low | Base | High |
|---|---|---|---|
| Eligible SMEs | 900 | 3,000 | 6,500 |
| CapEx | 2.70 | 2.70 | 2.70 |
| OpEx | 3.83 | 4.77 | 6.35 |
| Bank benefits | 0.14 | 1.97 | 11.61 |
| ROI (undiscounted) | −97.9% | −73.7% | +28.3% |
| NPV @12% | −5.64 | −4.97 | **+1.20** |

**Left strip — merchant benefits (from slide 8):** 57.6 h freed / merchant / yr · 2.27 bn recovered · 15.47 bn total over 3 yrs.

**Right box — break-even:** Fee ≈ **120,296 VND/month** if all active merchants pay (141,524 if 85% pay).

**Bottom band — the ask:** Pilot 12 SMEs × 8 weeks. Continue only if time −20%, ≥50% freed hours reused, accuracy held, zero safety breaches.

Footer: App. B defaults — 3-year horizon · 12% discount · adoption 20/50/80% · 1,760 h/FTE · 6 h/merchant/week. Nominal, pre-tax.

Source line: BRD §18 · financial-model.xlsx (Scenarios 4–19, 30–37).

> Open decision: keep fee at 0 in the three investment columns (current BRD) or add a fee scenario. Changing it requires editing BRD §18 and financial-model.xlsx together.

Speaker notes (VN): "Về tài chính, chúng tôi dùng đúng tham số Phụ lục B: ba năm, chiết khấu 12%, tỷ lệ áp dụng 20, 50, 80%. CapEx 2,7 tỷ cho sản phẩm, bảo mật và triển khai. Doanh nghiệp nhận khoảng 15,5 tỷ giá trị trong ba năm. Phía ngân hàng, nếu Finora miễn phí, kịch bản cơ sở chưa hòa vốn; kịch bản cao có NPV dương 1,2 tỷ. Điểm hòa vốn là khoảng 120 nghìn đồng mỗi merchant mỗi tháng — nhỏ so với giá trị merchant nhận. Vì vậy đề nghị của chúng tôi là thử nghiệm trước: 12 SME trong 8 tuần, chỉ đi tiếp khi thời gian giảm ít nhất 20% và không có vi phạm an toàn. Cảm ơn ban giám khảo."

---

## Timing (live version, Hackathon)

| Slide | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Seconds | 10 | 45 | 55 | 45 | 60 | 40 | 55 | 45 | 40 | 50 | ~7:25 |

For a 5-minute slot: shorten slide 6 (architecture) to one sentence and slide 9 to the four levers.

## Checks before building

- [ ] Re-verify every number against BRD §18 and financial-model.xlsx at build time.
- [ ] Confirm MVP-running vs design-only components for slide 6.
- [ ] Real UI screenshot for slide 5 with buyer data masked.
- [ ] Persona labelled `Illustrative`; no real company name or logo.
- [ ] Slide count = 10 including cover; ask organisers in the official Q&A whether the cover counts.
- [ ] Vietnamese glyphs render in chosen font; readable at projector distance.
