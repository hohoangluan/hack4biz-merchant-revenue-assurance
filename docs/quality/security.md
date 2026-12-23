# Information security at Finora

This document answers three questions: how Finora protects data, which standards it follows and what is still missing before it can accept real data. Checked on 22 Dec 2026.

**Conclusion.** The competition version is secure enough for simulated data on a single machine. It is **not yet** ready to accept real data. [Eight tasks](#eight-tasks-before-accepting-real-data) remain, the most substantial being multi-factor authentication, encryption of data at rest and a contract with the AI provider. Finora does not yet have ISO 27001 certification and has not undergone independent penetration testing.

## Applicable standards

| Legislation or standard | Why it applies | Status |
|---|---|---|
| [Circular 09/2020/TT-NHNN](https://caselaw.vn/van-ban-phap-luat/thong-tu-09-2020-tt-nhnn-an-toan-he-thong-thong-tin-hoat-dong-ngan-hang-dwr85) | Security of banking information systems, including the use of third-party providers and cloud computing | In force. A [draft replacement](https://cafef.vn/ngan-hang-tang-cuong-kiem-soat-nguy-co-lo-lot-du-lieu-188261103113048294.chn) is expected to take effect on 1 Mar 2027 |
| [Circular 53/2026/TT-NHNN](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/10/53-nhnn.signed.pdf) | Safety and risk management when using AI in banking | From 15 Nov 2026. Some provisions apply from 1 Jan and 1 Sep 2027 |
| Law on Personal Data Protection 91/2025/QH15, Decree 356/2025/NĐ-CP | Buyers’ names and transfer notes | From 1 Jan 2026 |
| Law on Cybersecurity 116/2025/QH15 | System security levels and user data storage | From 1 Jul 2026 |
| ISO/IEC 27001:2022, Annex A | The control framework VPBank maintains ([2025 annual report](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf)) | Voluntary |
| OWASP API Security Top 10 (2023), OWASP Top 10 for LLM Applications (2025) | Technical checklists. Circular 53 explicitly names OWASP for language models and requires the latest version | Voluntary, except where required by Circular 53 |

## Alignment with VPBank’s existing systems

Finora **is not yet connected** to any VPBank system. The table uses VPBank’s public disclosures as design benchmarks so that deployment requires only replacing the connectors, not rewriting the system.

| What VPBank has disclosed | What the competition version implements | On deployment at VPBank |
|---|---|---|
| Maintains ISO/IEC 27001:2022 and PCI DSS 4.0.1 ([2025 report](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=41), PDF page 41) | Each control is checked against Annex A. Finora neither accepts nor stores card numbers, so it falls outside the card data scope of PCI DSS | Undergo assessment by VPBank’s information security division |
| Centralised CIAM login for business customers (same source, page 41) | A separate session layer in [session.py](../../src/backend/api/session.py). Finora manages store-level permissions | Replace the account selection screen with CIAM login |
| Transaction authentication using biometrics, OTP and SmartOTP ([notice dated 12 Sep 2025](https://www.vpbank.com.vn/tin-tuc/tin-vpbank/2025/thong-bao-cua-vpbank-lien-quan-den-su-co-an-ninh-mang-tai-cic)) | Two different people sign when the amount exceeds VND 1,000,000 or a book correction is involved | Require SmartOTP authentication for each signature |
| CAIP, an in-house AI platform hosted on private cloud infrastructure that can connect to models from AWS, Microsoft and Google (2025 report, [page 46](https://www.vpbank.com.vn/-/media/vpbank-latest/5nha-dau-tu/bao-cao-thuong-nien/2025/annual-report-2025.pdf#page=46)) | Model calls use a single endpoint that follows a common standard and can be changed via `AGENT_API_URL`. Buyer data is masked before transmission | If CAIP makes a compatible interface available, point the endpoint to CAIP to keep AI calls within the bank’s infrastructure |
| Reduced attack surface, a software bill of materials (SBOM) and traceable component origins ([Chainguard](https://get.chainguard.dev/hubfs/Web%20Content%20Assets/Customer%20Stories/VPBank%20trusts%20Chainguard%20to%20secure%20critical%20financial%20infrastructure.pdf)) | The web server uses no external libraries. Finora includes an [SBOM](sbom.json) and commands to scan for vulnerabilities and exposed keys | Package the application using the bank’s signed base images |
| Disaster recovery for 78 critical systems ([AWS](https://aws.amazon.com/solutions/case-studies/vpbank-migration-case-study/)) | Backups encrypted with AES-256-GCM, with commands to restore and verify them | Incorporate Finora into the bank’s backup schedule and secondary site |
| Open API platform on OpenShift ([MongoDB, 2025](https://mongodb.com/blog/post/innovation/vpbank-builds-openapi-platform-with-mongodb)) | The API has an [OpenAPI 3.1 specification](../submission/openapi.yaml) | Register the API with the bank’s API gateway |

VPBank’s internal technical details are not public. The last column sets out the team’s proposals. VPBank has not confirmed them.

## Proposed classification

| Question | Team’s proposal | Basis |
|---|---|---|
| What is the system security level? | **Level 2** for the pilot. Reassess for **Level 3** when the bank commits to 24/7 operation | Circular 09, Article 5. VPBank makes the decision |
| What is the AI risk level? | **Outside the high-risk category** under Article 4 because the AI neither executes transactions on its own nor makes credit decisions | Circular 53, Article 4, Clause 2. The classification must be approved by the competent authority within the bank |
| What types of data are involved? | Personal information (names, accounts, transactions) and internal store information | Circular 09, Article 4 |

## Controls already implemented in the code

| Risk | What Finora does | Evidence | Standard |
|---|---|---|---|
| Viewing another store’s data | The API checks the user’s role afresh on every request. AI tools can read data only for the current store and the open case | [server.py](../../src/backend/api/server.py), [test_store_access.py](../../tests/backend/api/test_store_access.py) | ISO A.5.15, A.8.3 · API1, API5 · Circular 09, Article 28 |
| One person approving a payment alone | Two different people must sign when the amount exceeds VND 1,000,000 or a book correction is involved. AI has no authority to sign | [approval.py](../../src/backend/governance/approval.py), [test_governance.py](../../tests/backend/governance/test_governance.py) | ISO A.5.3 · LLM06 · Circular 53, Articles 3 and 5 |
| Disclosure of buyer data to the model | Replace names with labels, remove phone numbers, email addresses, postal addresses and account numbers, then scan again before sending | [people.py](../../src/backend/agents/people.py), [pii.py](../../src/backend/agents/pii.py), [test_people.py](../../tests/backend/agents/test_people.py) | ISO A.8.11 · LLM02 · Law 91/2025 |
| Supporting documents contain fake instructions for the AI | Text in supporting documents is treated as a statement, not an instruction. Conclusions without supporting evidence are rejected | [validate.py](../../src/backend/investigation/validate.py), [fake instruction case](../examples/showcase/README.md) | LLM01 · Circular 53 Article 6 |
| AI reports an incorrect amount | The code locks the amount. The AI's output is checked against rules, then scored for risk by another model | [decision_review.py](../../src/backend/governance/decision_review.py) | LLM05, LLM09 · Circular 53 Article 6 |
| AI calls tools beyond its permissions | Nine read-only tools, with a maximum of 8 calls and 6 rounds. No tools can write data, transfer money or make network calls | [tools.py](../../src/backend/investigation/tools.py) | LLM06, LLM10 · Circular 53 Article 7 Clause 4 |
| AI failure | `FINORA_AI_MODE=off` disables AI. Reconciliation continues using rules | [llm.py](../../src/backend/agents/llm.py) | Circular 53 Article 9 |
| Alteration or deletion of audit trails | The database rejects requests to modify or delete log entries. Each entry is sealed with a SHA-256 hash linked to the previous entry, so even direct changes to the file are detected and the affected entry is identified | [store.py](../../src/database/store.py), [test_audit_chain.py](../../tests/database/test_audit_chain.py) | ISO A.8.15 · Circular 53 Articles 8, 10 |
| Session hijacking and forged requests | Cookies are signed with HMAC-SHA256, use `HttpOnly` and `SameSite=Strict`, and expire after 8 hours. The API accepts only JSON. When HTTPS is available, `FINORA_COOKIE_SECURE=1` enables the `Secure` flag | [session.py](../../src/backend/api/session.py) | ISO A.8.5 · API2 · Circular 09 Article 30 |
| Code injection into web pages | CSP allows only Finora's own code to run. `nosniff` is enabled and page embedding is blocked. The interface escapes characters before displaying them | [server.mjs](../../src/frontend/server.mjs), [security.test.mjs](../../tests/frontend/security.test.mjs), [escape.test.mjs](../../tests/frontend/escape.test.mjs) | ISO A.8.26 · API8 |
| Request flooding and login guessing | Limits of 1,200 requests per minute per session and 60 login attempts per minute per address. Requests exceeding these limits return 429. Size limits of 64 KiB, 3 MiB and 8 MiB | [server.mjs](../../src/frontend/server.mjs), [server.py](../../src/backend/api/server.py) | API4 · LLM10 |
| Key exposure | Keys are stored only in environment variables. The packaging step rejects submissions containing keys or personal file paths | [package_submission.py](../../scripts/package_submission.py) | ISO A.5.17 |
| Exposure to external networks | Both ports listen only on `127.0.0.1` | [server.py](../../src/backend/api/server.py) | ISO A.8.20 |
| Use of data for unintended purposes | Consent is separate for each purpose and can be withdrawn. Consent to reconciliation does not authorise the use of data for lending | [consent.py](../../src/backend/governance/consent.py) | Law 91/2025 · ISO A.5.34 |
| Loss or disclosure of backups | Backups are encrypted with AES-256-GCM and cannot be opened if the key is wrong or even one bit has been altered. The `verify` command performs a test restore, then checks the database and logs | [backup_store.py](../../scripts/backup_store.py) | ISO A.8.13, A.8.24 · Circular 09 Article 22 |
| Vulnerable libraries | List every library and its version, then check against the public OSV vulnerability database | [security_scan.py](../../scripts/security_scan.py), [sbom.json](sbom.json) | ISO A.8.8 · LLM03 |
| Power loss during a write | On sudden shutdown during a transaction, saved data remains intact and no partial records are left | [check_service_resilience.py](../../scripts/check_service_resilience.py) | ISO A.5.30 |

Added on 22 Dec 2026: rate limiting, CSP, the `Secure` flag, connection queuing, log sealing, encrypted backups and library scanning.

**Limitations of log sealing.** Anyone with full control of the data file and source code can recalculate the entire chain. The final hash in the chain must therefore be kept elsewhere. The backup command prints this hash for separate storage.

**Library scan on 22 Dec 2026.** The first scan found published vulnerabilities in Pillow 11.3 and cryptography 49. The team raised the minimum versions to Pillow 13 and cryptography 50, then reran the full test suite. One warning remains for Pillow 13.0 (GHSA-rr9w-vmjp-9cg9), with no patch available yet. The vulnerability is in ImageMath, which Finora does not use. No keys were found in the source code.

The diagram of the security layers is on [page 6 of the architecture document](../architecture/finora-system-architecture.pdf).

## Eight tasks before accepting real data

| # | Outstanding gap | Action required | Basis |
|---|---|---|---|
| 1 | Login consists only of selecting a demo account | Bank single sign-on (OIDC), multi-factor authentication and separate administrator accounts | Circular 09 Articles 28, 29 · ISO A.5.16, A.8.2, A.8.5 |
| 2 | The live SQLite database and files are not encrypted (only backups are encrypted). No HTTPS yet | PostgreSQL and encrypted file storage, keys held by the bank, TLS on all connections | Circular 09 Article 39 · ISO A.8.24 |
| 3 | No contract with the AI provider yet | A contract, impact assessment documentation, or a model hosted in Vietnam. See [sample terms](../legal/ai-data-terms.md) | Law 91/2025 · Circular 09 Articles 33–35 · Circular 53 Article 8 |
| 4 | Logs are stored on the application server | Forward logs to a central monitoring system. Level 2: online access for at least 1 month, backups for 6 months. Level 3: 3 months and 1 year respectively | Circular 09 Article 26 · ISO A.8.15, A.8.16 |
| 5 | No incident response procedure yet | On-call staff, designated contacts and drills. See [proposed procedure](#proposed-incident-response-procedure) | Circular 09 Articles 45–48 · Circular 53 Article 9 |
| 6 | No penetration testing yet | Independent testing of the application and AI components in line with OWASP guidance, library scanning at every release | Circular 09 Article 42 · Circular 53 Article 6 |
| 7 | AI can only be disabled system-wide, not for individual stores | Switches by store and by feature | Circular 53 Article 5 |
| 8 | Backups are still run manually. No second site yet | Schedule automatic backups and keep keys in the bank's key vault. Proposed targets: no more than 15 minutes of data loss and service restored within 4 hours | Circular 09 Articles 22, 49–52 · ISO A.8.13 |

The budget for this work is already included in CapEx: VND 165 million for security and compliance, VND 84 million for acceptance and recovery. Using an overseas cloud provider would cost more. See the [comparison of deployment locations](deployment-capex-opex.md).

**The remaining risks must be stated clearly.** The name detector may miss an unusual name. Cloud OCR sends unmasked images, so it must be disabled for real data until a contract is in place. Session signatures become invalid on restart if `FINORA_SESSION_SECRET` is not set.

## Proposed incident response procedure

| Step | Target timeframe | Action |
|---|---|---|
| Detection | 15 minutes | Monitoring alert or user report |
| Containment | 30 minutes | Disable AI, lock sessions and lock the affected store. Reconciliation switches to rules |
| Notification | As soon as the incident is confirmed | Notify the data owner and VPBank’s security contact in time to meet the 72-hour deadline for notifying the competent authority in the event of a personal data breach |
| Recovery | 4 hours | Restore the latest backup and check the snapshot ID against the logs |
| Lessons learnt | 5 business days | Record the cause, damage and remedial action. Reassess the AI risk level |

The timeframes in the table are the team’s targets, except for the 72-hour deadline.

## Recheck

```bash
node --test tests/frontend/security.test.mjs tests/frontend/escape.test.mjs
python -m pytest -q tests/backend/governance tests/backend/agents tests/backend/api/test_store_access.py
python -m pytest -q tests/database/test_audit_chain.py tests/database/test_backup.py
python -B scripts/check_service_resilience.py
python -B scripts/security_scan.py
```
