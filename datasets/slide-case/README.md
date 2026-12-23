# Case on slide 6: the point-of-sale system failed to record the payment

Two orders for VND 450,000 each were placed one minute apart. A fault in the point-of-sale system meant neither was marked as paid. The bank statement shows one payment of VND 450,000.

| Case | Transfer note | Correct answer | Rules | Investigation Agent (real AI, 5 runs) |
|---|---|---|---|---|
| S1 | "chuyen khoan ao mau kem size M nha" (Bank transfer for the cream-coloured shirt, size M) | The order for the cream-coloured shirt | Leave open | Proposed the correct order 5/5 |
| S2 | "CK" (Bank transfer) | Leave open | Leave open | Left open 5/5 |

Run on 23 Dec 2026. See [results.json](results.json) for each run. In S2, the second validation layer blocked the explanation in at least one run. The case was still left open.

The shop, names, items and times are simulated. This case was created for illustration, not to measure accuracy.

```bash
python -B -m scripts.hard_cases.slide --live   # requires an AI key and Gemini Decision 2 in enforce mode
```
