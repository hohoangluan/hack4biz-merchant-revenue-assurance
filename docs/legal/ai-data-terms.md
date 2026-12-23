# Terms for AI data processing

> **Simulated template for the competition.** No one has signed it, and it has not been reviewed by a lawyer. Finora runs only on simulated data. A signed agreement must be in place before Finora receives data from a real business.

Assumed parties: the **retailer** decides why the data is used (the controller). **VPBank/Finora** processes the data under contract (the processor). The **AI model provider** carries out further processing under a separate contract.

## What AI can read

Principle: mask anything that identifies a person and keep everything that helps explain the payment.

| AI reads in full | Replace or remove before sending |
|---|---|
| Transfer notes, order notes, support tickets | Personal names, replaced with "Person A" and "Person B" within each case |
| Amounts, dates and times, order IDs, statuses | Phone numbers, email addresses |
| Product names, quantities, provinces and cities | Home addresses |
| Company names, relationships such as wife or child, and who paid on someone else's behalf | Account numbers, card numbers, identity document numbers |

The same person keeps the same label within a case, so the AI can still tell who paid on whose behalf. Labels change between cases, so they cannot be linked to build a person's history.

## Terms and controls

| # | Sample term | System control | Status |
|---|---|---|---|
| 1 | Use data only to investigate and draft options for the open case. | Each call is tied to one case for one store. Requests to read outside that scope are denied. | Implemented in code |
| 2 | Send only what is needed, with names replaced. | `agents/people.py` replaces names. `agents/pii.py` scans the entire prompt again before it is sent. | Implemented in code. The detector may miss unfamiliar names. |
| 3 | The table linking labels to names stays on the server. Only the store's accountant can view it. | Names are read from supporting documents when the screen opens. They are not stored with reports or exported to a file. | Implemented in code |
| 4 | The AI provider does not attempt to re-identify people in the data. | Enforced by contract. | Requires signature |
| 5 | The AI provider does not use the data for training or share it with other parties. | Enforced through the contract and account settings. | Requires signature |
| 6 | The AI provider deletes prompts and responses immediately after processing, or within the period specified in the appendix. | Enforced through the contract and a record of deletion. | Requires signature |
| 7 | AI only makes recommendations. An authorised person makes all decisions about money. | The code checks amounts and supporting documents. The accountant confirms and an authorised person signs. | Implemented in code |
| 8 | Text in supporting documents cannot give instructions to the AI. | The prompt treats the text as testimony. The code blocks recommendations with incorrect totals or no citations. | Implemented in code |
| 9 | The controller can request that AI use stop at any time. | `FINORA_AI_MODE=off`. Rules-based reconciliation continues to run. | Implemented in code. AI can currently be switched off only system-wide, not for individual stores. |
| 10 | If data is exposed, the processor notifies the controller immediately so the controller can meet the 72-hour deadline for notifying the competent authority. | Requires staff on call, a point of contact and a drill procedure. | Not yet in place |
| 11 | The list of subprocessors is public. Advance notice is required before adding a new one. | The list currently includes one relay gateway, one agent model provider and Gemini for the verification step. | Requires a signed agreement with each party |

## Who must consent

Names and transfer notes are buyer data. The business owner's consent cannot substitute for the buyer's.

| Basis | What it allows |
|---|---|
| Only the store consents | Use of the store's own data. This is not enough to send buyers' personal data to AI. |
| The buyer consents in the order terms, or processing is necessary to fulfil the agreement with the buyer | A basis for processing the buyer's data to reconcile the order. A lawyer confirms which basis applies. |
| An additional contract with the AI provider and documentation for the cross-border data transfer | Sending transfer notes, other notes and support tickets to a model hosted abroad. |

Sample wording for the order terms: "I consent to the store and its processor using my transfer notes and order notes to reconcile payments with AI assistance. My name is replaced with a label before the data is sent to AI. I can withdraw this consent."

Consent must be voluntary and given separately for each purpose. It must be possible to record and withdraw it. Silence does not constitute consent. Do not bundle it with consent to receive advertising or be assessed for financing.

Even when all the required legal grounds are in place, Finora still replaces names. The law limits processing to what is necessary. Matching payments only requires knowing whether two supporting documents refer to the same person.

## Legal steps before using real data

| Requirement | Why it applies |
|---|---|
| Data processing agreement | The processor may receive personal data only after an agreement or contract is in place. |
| Processing impact assessment documentation, submitted within 60 days of the first day of processing | Applies to the controller. Household businesses and microenterprises are exempt in some cases. Data processing service providers are not exempt. |
| Cross-border transfer impact assessment documentation, submitted within 60 days of the first day of transfer | Using a platform outside Vietnam to process data collected in Vietnam counts as a cross-border transfer. |
| Access controls, authentication and AI system risk classification | Specific requirements for processing using AI and cloud computing. |
| Review of bank customer confidentiality | Applies when using bank credits provided directly by VPBank. |

**Why are all these steps still needed after names are replaced?** The law treats data as no longer personal only when a person can no longer be identified or re-identified later. The accountant still needs to look up "Người A là ai" (Who is Person A?), so Finora takes a cautious view: the data it sends is still personal data. Replacing names reduces the harm if data is exposed. It does not replace a contract.

**Alternative.** Hosting the model on infrastructure in Vietnam avoids a cross-border transfer. Quality must be measured again because the current results are for the model now in use.

## Sources and limitations

- Law on Personal Data Protection 91/2025/QH15, effective 1 Jan 2026. The team read the sections on de-identification, cross-border data transfers, impact assessments, breach notification, AI and the responsibilities of the parties in the [guide to the law](https://www.tgu.edu.vn/upload/files/Tailieu-gioithieu-LuatBaovedulieucanhan.pdf).
- [EY legal alert, July 2025](https://www.ey.com/content/dam/ey-unified-site/ey-com/vi-vn/technical/tax/documents/legal-alert-july-2025-personal-data-protection-law-vn.pdf).
- It has not yet been possible to read the full texts of Decree 356/2025/NĐ-CP on required documentation and Decree 117/2018/NĐ-CP on bank customer information. A lawyer needs to check the original texts.
