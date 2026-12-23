# Presentation script · Project Overview

Team Mây Trắng Qua Đồi · Finora · Hack4Biz S1, round 2, topic 2. Based on the 10 slides in `deck.src.html`, version dated 23 Dec 2026.

**Total duration: approximately 9 minutes 46 seconds** at 160 words per minute, including slide transitions. Duration calculated after spelling out numbers (931,000 becomes "nine hundred and thirty-one thousand").

**The case brief sets no time limit for the presentation.** It only limits the deck to 10 slides and the video to 3 to 5 minutes. There is no live presentation in round 2. The judges read the slides and watch the video. The deck therefore comes in two separate versions, English and Vietnamese, with the same content. Each can be understood on its own. This script is for rehearsals, PowerPoint speaker notes and preparation should we reach the Hackathon.

| Slide | Duration | Speaker |
|---|---|---|
| 1 · Finora | 44 seconds | |
| 2 · The Problem & Merchant Needs | 50 seconds | |
| 3 · Finora fills the gap. VPBank can win the payment flow. | 49 seconds | |
| 4 · Business Workflow | 37 seconds | |
| 5 · System Architecture | 60 seconds | |
| 6 · One payment, two orders. Which one was paid? | 48 seconds | |
| 7 · Best Investigation Agent for Your Shop | 85 seconds | |
| 8 · Sequence Diagram | 49 seconds | |
| 9 · Value for Merchants and VPBank | 65 seconds | |
| 10 · Business Case | 99 seconds | |

**If you only have 5 minutes:** keep slides 6 and 7 as they are and shorten the rest. Allow about 20 seconds for slide 1, 25 for slide 2, 20 for slide 5 and 50 for slide 10. For slides 3, 4, 8 and 9, read only the key message, about 10 seconds per slide.

**Three labels to use when presenting figures.** Always state the label so the judges do not mistake assumptions for measurements.

- **Team assumptions:** amounts, rates and hours saved on slides 9 and 10, except for the figures for the two sample shops on slide 9. The figures for the 3 years, 12% discount rate, 20/50/80% adoption rates and 6 hours per week come from the case brief.
- **Simulated data:** four orders and two shops come from the organisers’ data package. Slide 6 shows a case the team created and ran five times using real AI. The 55/55 runs mentioned on slide 7 were measured on six published accounts that the team reconstructed as eleven simulated cases. The team also used the same set to refine the system, so this was not a blind test and the results are not from real cases.
- **External sources:** 42% and 53% on slide 2 come from a survey of 80 businesses. The figure of nearly 60% comes from a MISA Store help page.

## Case brief requirements and the slides that address them

Based on section 8, row 1 (Project Overview), and section 8.2 of the case brief.

| Requirement | Slide | Assessment |
|---|---|---|
| .pptx file, maximum 10 slides | Entire deck | 10 slides, with the script in the speaker notes. Slide 5 moves between groups on click. |
| Problem | 2 | Users are covered on the same slide. |
| Solution | 3, 6, 7 | Slide 3 sets out the value for shops and VPBank, with a strip comparing Finora with existing partnerships. Slide 6 shows a case where the rules could not identify the order but the Investigation Agent could. Slide 7 shows the investigation architecture, the key differentiator. |
| Workflow | 4 | Clearly shows where AI does the work and where a person signs. |
| System architecture | 5 | Six-step flow, system boundaries and placement of security controls. Questions 4, 5 and 6 cover deployment options, capacity and AI costs. |
| Sequence Diagram: users, application, AI, rules, data, simulated systems | 8 | All six groups and 18 main steps. The detailed version with API calls is in the [diagram set](../diagrams/index.html). |
| Business value | 9 | Covers both parties. VPBank’s customer base of approximately 200,000 SMEs is documented in BRD §1.1 and on the Inputs sheet of the financial model. |
| CapEx, OpEx | 10 | CapEx is broken down into four items and base-case OpEx into three groups. All three scenarios are covered. Deployment options are compared in question 4 and a [separate document](../../quality/deployment-capex-opex.md). |
| Expected benefits | 9, 10 | Covers staff hours, balances and fees. Recoveries are deliberately excluded, as noted in BRD §11.3 and on the Scenarios sheet of the financial model. |
| ROI for three scenarios: low, base, high | 10 | Also includes NPV and payback period. |
| 8.2 covered in 1 to 2 slides | 9, 10 | Met |
| Appendix B parameters | 10 | The figure of 1,760 hours per person per year is in the BRD and on the Inputs sheet of the financial model. |

## Script by slide

### Slide 1 · Finora

**Duration:** 44 seconds

**Key message:** Even if the bank statement matches, something may still be wrong.

> Welcome, judges. Let’s start with an order worth VND 931,000. The customer paid and three minutes later was charged again. The payment gateway sent both payments to the shop. The accountant opened the bank statement. The amount matched down to the last dong. Everyone thought that was the end of it. But the shop was holding VND 931,000 of the customer’s money. This order comes from the organisers’ simulated data. We built Finora to find payments like these. We are team Mây Trắng Qua Đồi.

**Transition to slide 2:** "The person who has to spot that is usually the accountant."

**Point to:** the card on the right, showing the order in the story. Pause at VND 931,000.

### Slide 2 · The Problem & Merchant Needs

**Duration:** 50 seconds

**Key message:** The same mismatch can mean waiting for one order, making a claim for another or issuing a refund for a third.

> A single incoming payment can cover several orders, and each party deducts fees differently. The same mismatch can mean we simply need to wait, make a claim or refund the customer. Get it wrong and we make a claim against the wrong party. In a survey of 80 small and medium-sized businesses, 42% had difficulty matching revenue figures from Shopee and TikTok. Even MISA Store reports that nearly 60% of customer transfers are not automatically matched to orders. That work falls to Mai, the accountant. Khoa checks again when the books close. Hà is the business owner and makes the decisions.

**Transition to slide 3:** "What does VPBank gain from finding those payments?"

**Point to:** the black "Bank statement" box in the centre, then the five branches on the right. Next, point to the black "The situation today" card and finally the Personas row, starting with Mai.

### Slide 3 · Finora fills the gap. VPBank can win the payment flow.

**Duration:** 49 seconds

**Key message:** Finora fills the gap. VPBank can win the payment flow.

> Finora is an AI assistant that finds sales proceeds that are held up, shows who to claim from and who to refund, then follows up until the money arrives. Every shop needs to know whether an order has been paid for. Everyone can do that. The gap is knowing who to claim from, who to refund and how to see it through. Finora runs on VPBank’s own services: NeoBiz receives marketplace and COD payments, while EcomPay and VietQR collect customer payments. Filling that gap gives VPBank three benefits. First, it brings in payments from marketplaces, COD and payment gateways. Second, it retains business account balances because the AI is free when payments come into VPBank. Third, trace requests reach the bank with all the codes and supporting documents already in place.

**Point to:** the lime-green strip at the top, the two "Not seen" rows for the three partners, then the three rows showing what VPBank gains.

**Move to slide 4:** "To do this while keeping the money safe, we split the work into four steps."

### Slide 4 · Business Workflow

**Duration:** 37 seconds

**Message:** People confirm and sign. A case closes only when new evidence arrives.

> Step one: the rules match the evidence and calculate the amount due and the date it should arrive. Step two: AI identifies the cause and any missing documents, then Mai confirms or rejects the finding. Step three: AI drafts a proposal and Mai signs it. If the amount exceeds one million dong or the proposal involves a book correction, a second person must also sign. Step four: the business carries out the action itself outside Finora. Finora neither transfers money nor posts entries to the books. Signing is not the end of the process. The case closes only when new evidence arrives.

**Move to slide 5:** "The underlying system divides the work in exactly the same way."

**Point to:** follow the numbers 1, 2, 3, 4. Dark blue represents people and purple represents AI. Pause at the "Close only on checked proof" box.

### Slide 5 · System Architecture

**Duration:** 60 seconds

**Message:** Rules calculate amounts, AI reads the evidence and people decide. Data is protected at every step.

> Here is the whole system, numbered to show how a case moves through it. Only the reconciliation core can set the amount. Neither AI agent can change it. The rules check the AI response, then another model scores the risk. Signing is blocked until the response passes. The system has feedback loops. It checks the case again when the due date arrives or new evidence comes in. Lessons confirmed by the accountant help with subsequent investigations. If an error recurs, the system suggests that the business owner change the process or switch channels. For security, the team checked the system against the 2022 edition of ISO 27001, the standard VPBank currently maintains. Buyer data is masked before it goes to AI. A check of the logs reveals any tampering. Backups are encrypted.

**Move to slide 6:** "Investigation is the hardest step. Let me start with the situations that leave accountants stuck."

**Point to:** Each click highlights one group. It takes 6 clicks to cover them all: 1–3: data, 4–6: reconciliation, 7–9: investigation, 10–13: decisions, 14–15: follow-up, A–D: channel improvements. In the HTML version, you can also use the buttons at the top of the slide to jump to a group. Pause at the "AI Output Validation" box between AI and the approver. Click again after the last group to advance to slide 6.

### Slide 6 · One payment, two orders. Which one was paid?

**Duration:** 48 seconds

**Message:** The amount and time cannot tell us which order was paid. The customer's note can, and the Investigation Agent can read it.

> Four hundred and fifty thousand dong has just reached the account. But the shop has two orders for the same amount, placed one minute apart. The point-of-sale system failed, so neither order was marked as paid. Which order was this payment for? The rules check the amount and time. Both orders match, so the rules cannot choose between them. The Investigation Agent also reads the customer’s transfer note: chuyển khoản áo màu kem size M (bank transfer for a cream shirt, size M). Only order one was for a cream shirt in size M. So order one is paid and order two is still awaiting payment. Mai, the accountant, just needs to confirm. We ran this case five times using real AI. It got all five right. But if the customer writes only CK (bank transfer), the agent leaves the case open rather than guessing.

**Move to slide 7:** "How does the agent do that?"

**Point to:** the amount the bank received, the two shirts at the same price, then the grey strip "Both orders fit. Cannot decide." Next, point to the words "cream shirt size M", the arrow to order 1 and the lime-green strip. The shop and the two orders on the slide are simulated. The quotation shows that matching amounts are a real issue.

### Slide 7 · An Investigation Agent for Your Shop

**Duration:** 85 seconds

**Message:** Finora's strength is an Investigation Agent that checks its own work, asks only when information is missing and learns more about the shop with each case.

> This is the most valuable part of Finora. The Investigation Agent does three things well. It learns quickly: the accountant teaches it once and it can reuse the lesson. It fits your shop: it follows your shop's own record-keeping practices and contracts. It checks its own work: it tests an answer against the books first and asks only for what is missing. On eleven cases rebuilt from real incidents, all 55 live AI runs were correct. We used those cases to improve Finora, so this is not a blind test. Here is a closer look at the investigation section of the architecture on slide 5. The agent receives the case with the evidence and every possible match that adds up to the full amount. It also has access to its memory: lessons, approaches that worked before, contracts and a catalogue of evidence. It forms a hypothesis and submits it for simulation. The reconciliation engine runs again on a copy of the books without writing anything. Only if the books fail to close or two possible matches both close the books does the agent read more. The evidence must pass through access controls and data masking. The rules check the result, then another AI scores the risk. The accountant can confirm one possible match or see which evidence is missing. When that evidence arrives, it goes back into the evidence store and the case is investigated again. When the accountant teaches Finora a clue, Finora saves it only if it can solve the case again.

**Move to slide 8:** "Let's follow one case through the whole system."

**Point to:** number 7, up to Simulate, across to Ask for more and Access gate, back to Agent, down to number 8, across to number 9, along the purple loop back to Evidence Store, then up to Memory.

### Slide 8 · Sequence Diagram

**Duration:** 49 seconds

**Message:** The application calls the AI. The AI does not sign, transfer money or post entries to the ledger.

> This diagram covers cases that require a human signature. Take the VND 931,000 order from the start of the presentation. The rules calculate the amount and lock it. AI receives only the masked case and returns the cause with supporting evidence. The response must pass a check. Mai confirms the cause. The rules filter the actions to show only those permitted. AI drafts a refund proposal, which must also pass a check. Mai signs, then Hà signs because this order involves a book correction. When evidence of the refund arrives, the rules check the case again before it closes. If the proposal is rejected, the case reopens. Mai sees the result on screen.

**Move to slide 9:** "What does all this mean for the shop and for VPBank?"

**Point to:** the three sections Find, Decide, Close, from top to bottom. Pause at the red box (signing is blocked if the check fails) and the dashed box labelled "if needed" (a second signatory, when required). Finish at step 18, "Show result".

### Slide 9 · Value for Merchants and VPBank

**Duration:** 65 seconds

**Message:** Shops gain time and know what to do first. The bank benefits when sales proceeds flow into VPBank accounts.

> Under our assumptions, the free basic plan saves each shop about 17 hours a year, worth VND 1.73 million. With AI, that rises to nearly 32 hours. AI is free if the shop receives payments through VPBank. Finora also shows what to do first. Denim Dust needs to refund two customers, then ask J&T about an overdue cash on delivery order. Góc Bếp needs to ask its partner about five overdue orders. Should a shop switch to VPBank’s EcomPay? Only if the fees are lower than it currently pays and payments arrive no later. For the bank, each shop generates an average of about VND 433,000 a year after servicing costs. Three quarters of the benefit comes from higher account balances. These are assumptions, so the pilot needs to be followed by a larger controlled test.

**Move to slide 10:** "Over three years, the numbers look like this."

**Point to:** the two figures for hours on the left, the "Do first" row, the "Switch to VPBank EcomPay?" row, then the figure 432,950 and the four lines of additions and deductions on the right.

### Slide 10 · Business Case

**Duration:** 99 seconds

**Message:** We are asking for just VND 180 million for an initial pilot. Further spending depends on meeting all four conditions.

> This table answers three questions: how much will it cost, how much will it return and how long will payback take? The base scenario requires VND 744 million to build the system and nearly VND 2.6 billion to run it for three years, with an ROI of 17.1%. The low scenario shows a loss of 92.3%, the high scenario a gain of 381.3%. The growth plan adds three measures: expanding from 50 to 100 accounting firms, offering free AI to shops that receive payments through VPBank, and calling the AI only when the rules are not enough. ROI rises to 39.1%, with payback after 24 months. When we consider each risk separately, such as signing up only half the accounting firms, NPV remains positive. If no firm signs at all, it falls to minus VND 697 million, so signing partners comes before spending. These are all assumptions. That is why we are asking for just VND 180 million for an 8-week pilot with 12 shops. That sum does not cover the security work for real data: VPBank either provides those controls or releases VND 165 million early. We will spend more only if all four conditions are met: time spent falls by at least 20%, at least half the hours saved are put to other uses, there are no safety failures, and NPV remains positive when calculated using actual measurements. The low scenario saves only 10% of the time, so we would stop here. For the VND 931,000 order we opened with, the bank statement matched, yet the customer still lost money. Finora helps the accountant spot that and refer the case to the right person for signature. Thank you.

**Closing line:** there is no next slide. Pause and wait for questions.

**Point to:** the three columns Low, Base, High in the ROI row, then the green "Growth plan" column, the black card on the right and finally the green "We ask for VND 180M" strip and the four conditions.

## Questions the judges are likely to ask

### 1. If you already have rules, why do you need AI?

> Rules are enough when the amount and order ID clearly match. They reach their limit when the information is in a note, for example "trừ cước đơn 8904" (deduct shipping charges for the order). The team reconstructed six real incidents. In the four cases with enough evidence to make a match, the rules left all four open. AI matched all four correctly in each of five runs. Simply choosing the possible match with the right total and the closest date would give the wrong match in 5 out of 11 cases. But AI has not outperformed the rules in deciding what action to take: both made the same choice in 34 out of 34 cases.

Evidence: [six reconstructed incidents](../../../datasets/incident-cases/README.md), [evaluation.md](../evaluation.md).

### 2. What if AI gets it wrong?

> AI cannot change the amounts. Its statements must pass a rules check, then a separate model scores the risk. The accountant must still confirm the cause. These checks are not perfect: in an earlier test, they caught 11 out of 12 deliberately planted false statements. With the current prompt, Finora surfaced two of the three kinds of contradiction between sources and missed the third in all five runs. That is why a human must sign off.

Evidence: [evaluation.md](../evaluation.md), sections "When two sources disagree" and "Earlier measurements"; [system overview](../../finora-system-overview.md), section 12.

### 3. How do you protect buyers’ personal data?

> Names are replaced with "Người A" (Person A), "Người B" (Person B). Phone numbers, addresses and account numbers are removed before the data goes to AI. Each account can access only its assigned retailers, and every decision is logged. The competition version runs on simulated data. Before using real data, we still need production-grade multi-factor authentication, encryption for file storage, a contract with the AI provider and impact assessment documentation.

If pressed, be frank about two weaknesses: the detector may miss unfamiliar names, and images sent to cloud OCR are not masked. This OCR feature is optional and must be switched off for real data until a contract is in place.

**If asked "Do you use VPBank’s security systems?"**

> We have not connected to them yet because this is the competition version. But the team based the design on what VPBank has publicly disclosed: the 2022 edition of ISO 27001, centralised login through CIAM, SmartOTP for signing and its own AI platform, CAIP. In the competition version, logs are already sealed so checks can detect tampering, backups are encrypted with AES-256, and all libraries are scanned for vulnerabilities. At deployment, the team will replace the connectors, not rewrite the system.

Evidence: [information security](../../quality/security.md), section "Compatibility with VPBank’s existing systems"; [AI data terms](../../legal/ai-data-terms.md); BRD §9.6; [system overview](../../finora-system-overview.md), sections 11, 12 and 16.

### 4. Where will you deploy it? Why not go straight to an overseas cloud provider such as AWS?

> The law does not prohibit it. State Bank of Vietnam Circular 09/2020 allows cloud computing subject to conditions: a risk assessment, provider selection under Article 34 and a contract under Article 35. But transferring personal data abroad requires additional impact assessment documentation under Law 91/2025. That is why the team chose domestic hosting as the default and compared 18 options. On VPBank’s existing platform, CapEx is VND 744 million, three-year OpEx is VND 2,585 million, base NPV is positive at VND 189.5 million and ROI is 17.1%. A small-scale domestic cloud deployment gives a positive NPV of VND 95.2 million. Contracting directly with AWS Singapore for the same capacity gives a negative NPV of VND 159.5 million. VPBank already has 28 applications on AWS, so if the bank lets us share that environment, we treat it as the first option. To raise ROI, we can trade fee income for payment flows: offer free AI to retailers who receive payments into VPBank accounts and expand to 100 accounting firms. Base ROI rises to 39.1%. These figures are assumptions. The low scenario still makes a loss.

Also make clear that the competition version currently runs on a single machine and calls an AI model hosted outside the system, so it uses only simulated data.

Evidence: BRD F.9.6.4; [AI data terms](../../legal/ai-data-terms.md), section "Legal steps before using real data". Comparison of 18 deployment options: [deployment-capex-opex.md](../../quality/deployment-capex-opex.md).

### 5. How many orders can the system process? How good are the results?

> The financial calculations use rules. We measured 12,000 orders from 200 retailers in 51.5 seconds using a single laptop core. With 50 users making calls at the same time, no calls failed. AI runs only on cases that need investigation, not on every order. Across four demo cases, the median time was 14 seconds to investigate and 16 seconds to draft a recommendation. The median time for the six reconstructed incidents was 25 seconds. As for quality, all 2,400 orders produced a result, and 50 out of 50 sample rows from the organisers matched. Of these, 41 rows had an amount and 42 had a date to check against.

For 82 of the 2,400 orders, a forecast was not yet possible. The system explicitly records why. The sample of 50 orders has not yet been used to check the causes of mismatches.

Evidence: BRD §11.1, D.2 and D.3; [evaluation.md](../evaluation.md).

### 6. How much does AI cost? Do you use a cheaper model for easy tasks?

> Calculating amounts, looking up contracts and recommending channels do not involve AI, so there are no model costs for these tasks. A case that uses AI costs about VND 500, below the VND 1,000 the team budgeted in the financial model. The team tested four models on 23 difficult cases. The cheapest GPT model cost just VND 78 and handled all four demo orders correctly, but could not solve any of the difficult cases. So the team proposes using a cheaper model for routine cases and a more powerful model only when payments have yet to be linked to orders. This brings the cost down to about VND 175 per case if 80% of cases are routine. The competition version still uses one model for both agents and a separate model solely for risk scoring.

Evidence: [model comparison](../../quality/model-tiers.md); BRD §11.3 and Table 54; [financial model](../financial-model.xlsx), Unit economics sheet; [prompt-engineering.md](../prompt-engineering.md), section "Model and parameters".

### 7. The low scenario shows a loss of nearly VND 2 billion. Why go ahead?

> That figure assumes we press ahead for the full three years. The low scenario reduces labour by just 10%, while the pilot requires at least 20%, so we would stop immediately after the pilot. The loss would then be VND 180 million, of which VND 135 million is for the prototype. We would not spend the remaining VND 609 million under the base scenario or VND 654 million under the growth plan.

Evidence: BRD F.11.5.3, §11.7 and Table 58.

### 8. Why should VPBank do this?

> VPBank has about 200,000 small and medium-sized business customers and already has NEOBiz to bring Finora to them. If receiving payments through VPBank makes reconciliation easier, customers have a reason to use VPBank as their main account. In the base scenario, each active customer contributes about VND 402,000 a year after service costs. This is the team's assumption, which the pilot will test.

Evidence: BRD §1.1, §1.7.2 and Table 125.

### 9. Where will the 5,500 businesses come from?

> The team assumes 3,000 will come from VPBank's existing customers and 2,500 from accounting services firms. No such partnership agreements have been signed yet. With existing customers alone, the base NPV is about negative VND 644 million, so securing partners is a requirement, not an optional extra.

Evidence: BRD Tables 53 and 58; [financial model](../financial-model.xlsx), Scenarios sheet.

### 10. Is the 55/55 result credible when the team built the cases itself?

> The incidents are real, with page references and quotations. The cases are simulated: the team made up the names, codes, dates and most of the amounts. This is the set the team used to improve the system, not a blind test. In the early runs, the agent made no incorrect matches but could not solve the cases consistently. So the team addressed the causes and counted a case only if all five runs were correct. The result shows that the agent consistently solves these eleven cases correctly. It does not yet tell us its real-world accuracy rate. The next step is a blind assessment using real cases during the 8-week pilot.

Evidence: [six reconstructed incidents](../../../datasets/incident-cases/README.md), section "How to interpret the results"; BRD §11.6 and §11.7.

### 11. Does Finora favour VPBank when recommending a change of channel?

> No. Both shops on the slide were advised to keep their current channel. Finora always shows the closest VPBank alternative and the fee threshold VPBank would have to beat. Rules generate the recommendation without calling AI, and the business owner decides.

Evidence: BRD §10.3 to §10.5; [README](../../../README.md#business-owner-lê-hàs-two-shops).

### 12. Why not let AI issue refunds automatically to save time?

> The case brief requires AI to make proposals only, with a named approver for every action. If a refund is issued in error or twice, it is very difficult to recover the money. For the VND 931,000 order, Mai still has to check for pending refund instructions before signing.

You can also mention that Article 3 of Circular 53/2026/TT-NHNN states that AI does not replace human authority and responsibility.

Evidence: case brief, section 6.4; BRD §9.3 and D.5; [Circular 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf).

### 13. What does it mean for the agent to "learn"? Is the model retrained?

> No. The model stays the same. What changes is the lesson: a short statement confirmed by an accountant that applies only to that shop and can be withdrawn. Before saving a lesson on how to match payments, the agent must correctly solve the case the accountant has just solved, using only that lesson and without seeing the answer. Code compares the results. The AI does not grade itself. If the results differ, the lesson is not saved. If a lesson corrects the cause and there is no possible match to test, it is explicitly marked as unverified and still requires human confirmation. Advice such as "lấy đơn cũ hơn" (pick the older order) is discarded because it amounts to guessing. The team once added a self-training step using simulated orders, but removed it after measuring no change in results.

Evidence: [prompt-engineering.md](../prompt-engineering.md); [C03](../../components/c03-ai-verification.md).

### 14. Other tools also use AI for reconciliation. What makes Finora different?

> Many tools already read payment descriptions, make suggestions, learn from corrections and know when to stop. The team does not see those as differentiators. There are two things the team has not seen in the public documentation it has read: identifying the single piece of evidence that distinguishes between possible matches that all add up to the full amount, and requiring the agent to solve the original case again before saving a lesson. Finora also reruns reconciliation for the entire shop for each possible match before proposing it. The team has not run any other product on the same set of cases, so it does not claim Finora is more accurate.

Evidence: [gaps in existing products](../../brd/research/investigation-gap.md).

### 15. Why use another AI to check what the first AI says?

> Writers find it hard to spot their own mistakes. The Investigation Agent looks for a solution, while the verification layer asks just one question: does the evidence support this conclusion? It receives both the agent's reasoning and the evidence the agent reviewed. The team deliberately introduced 26 incorrect match proposals. The verification layer held back all 26 and passed 44 of the 45 reports with no errors deliberately introduced. It can only hold back or pass a report. It cannot change amounts or take the place of the person who signs.

Evidence: [value of the verification layer](../../quality/output-check.md).

## Keeping the figures in step

The financial figures on slides 9 and 10 match Chapter 11 of the BRD, Appendix E and `financial-model.xlsx`. The "Growth plan" column comes from BRD F.11.5.3 and [growth-plans.md](../../quality/growth-plans.md). After editing the slides, rerun `build.py` and then `export_pptx.py`. The notes in the .pptx and HTML versions (N key) come from this file for the English version and from [script-vi.md](script-vi.md) for the Vietnamese version.
