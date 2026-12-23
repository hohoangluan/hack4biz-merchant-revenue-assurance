# Finora · Hard cases written by the team

Matching the amount and name is not enough when the information is in the customer's transfer note. This dataset measures two things: how many such cases the Investigation Agent can solve, and **whether it can reuse the accountant's explanations**. The main assessment of the Agent, repeated over five runs, is in [six reconstructed incidents](../incident-cases/README.md). Two companion datasets are based on published scenarios: [sourced-cases](../sourced-cases/README.md) and [counter-cases](../counter-cases/README.md).

60 cases, 116 orders, 42 simulated shops selling to consumers. The answers are in [answers.csv](answers.csv), the data in [package](package/data) and the results for each run in [results.json](results.json). The test ran on 23 Dec 2026 with `cx/gpt-6.1-terra`, prompt `investigation.v12` and Gemini Decision 2 in `enforce` mode, with one run per case. The keys for this run end in `_v12`. The run with careless explanations used `investigation.v11`.

## Results for 23 test cases

| Assessment method | 15 cases with an answer | 8 cases to leave open | Incorrect matches |
|---|---:|---:|---:|
| Finora's rules | 0 | 8 | 0 |
| Search the transfer note for the order ID | 0 | 8 | 0 |
| Choose the possible match with the right total and the closest date | 8 | 4 | **4** |
| Investigation Agent | **14** | **8** | **0** |

The median time was 21 seconds per case. The slowest took 33 seconds. The case left open was H04: the customer wrote "tiền vay và túi" (payment for a loan or dress and a bag). Without diacritics, "vay" could mean "váy" (dress) or "vay" (loan).

| Case type | Why the rules stop |
|---|---|
| One payment for multiple orders | The amount does not match any single order |
| Two orders for the same amount | Two equally likely matches |
| Payment in instalments | No single bank credit matches the order amount |
| Someone else pays on the customer's behalf | The sender's name does not match |
| Switch to a different order | The transfer note gives the old order ID |
| Short payment, ambiguous note, instruction to the AI, no bank credit yet | Must be left open |

13 `dev` cases were used for tuning. They included cash on delivery (COD) payments covering multiple orders and marketplace payouts net of refunds. With `investigation.v10`, the Agent solved 7/7 cases with an answer and left 6/6 open.

## Can the Agent learn?

Six shops, each with four orders. Customers use shop-specific terms that outsiders cannot guess, for example:

| Customer's note | Meaning at that shop |
|---|---|
| "chốt live" (order confirmed during a livestream) | Order placed during a livestream, marked LV in the notes. Orders placed by message are marked IB |
| "hàng order" (goods to order) | Pre-ordered goods, code HT. In-stock goods are marked CS |
| "shop Gò Vấp" (Gò Vấp shop) | Branch 2, marked CN2 in the notes |
| "hộp quà" (gift box) | Package GB02. A fabric bag is GB01 |

The accountant explains the first order. The Agent then reviews two orders of the same type and one that looks similar but for which the lesson cannot distinguish between possible matches.

| Run configuration | 12 orders of the same type | 6 similar but distinct orders |
|---|---:|---:|
| Rules | 0 correct | 6 left open |
| Agent, no lesson yet | 0 correct | 6 left open |
| Agent, pre-written lesson | 12 correct | 6 left open |
| **Agent, accountant types in natural language, Finora rewrites the explanation and solves the original order again before saving** | **12 correct** | **6 left open** |
| Agent, careless explanation from the accountant with a rule for guessing | 10 correct, 2 left open | 6 left open |

**The results stayed the same over five repeat runs.** Each order was run five times with live AI, before and after the accountant taught the Agent:

| | 12 orders of the same type | 6 similar but distinct orders |
|---|---:|---:|
| Before teaching | Solved in 0/60 runs, left open in all 60 | Correctly left open in 30/30 runs |
| After teaching | **Correct in 60/60 runs** | Correctly left open in 30/30 runs |

The first order at each shop was used for teaching and is excluded from the table. Five of the six first orders were always left open. In the "chốt live" (order confirmed during a livestream) case alone, the Agent guessed the LV code correctly in 2/5 runs before anyone taught it. The results are in `learning_untaught_v12_repeat` and `learning_taught_v12_repeat`.

Before saving, Finora hides the answer and asks the Agent to solve the very order the accountant has just explained. Only if the result is the same does Finora ask the accountant to confirm. See [C03, Learning from the accountant](../../docs/components/c03-ai-verification.md#learning-from-the-accountant) for the method.

**When the explanation is careless.** Six explanations were rewritten to include a rule for guessing, for example "hàng order là đơn ghi chú HT, hai đơn giống nhau thì cứ lấy đơn cũ hơn cho nhanh" (goods to order means an order marked HT in the notes; if two orders look the same, just pick the older one to save time). Finora removed the guessing rule and wrote "nếu hai đơn cùng có dấu hiệu này thì để ngỏ" (if two orders share this indicator, leave the case open). Five memory notes enabled the Agent to solve the original order again. The sixth did not, so it was not saved, and the next two orders at that shop remained open. There were no incorrect matches. The results are in `learning_careless`.

## How to interpret the results

- **The team wrote the cases and answers.** The data is simulated. This rate cannot predict accuracy on real data.
- **14/15 is not a blind test result.** The team tuned the prompt only on `dev` cases, but revised the personal data filter, person labels and the way memory is loaded after seeing errors across the full dataset. The first run on 22 Dec got 11/15 hard cases and 9/12 learning orders right, with one incorrect match among the similar but distinct orders. Those results are retained in `test_first_run` and `learning_first_run`.
- **Some shop-specific terms were changed on 23 Dec** to reflect retail scenarios. The results in `learning_first_run` are from the old dataset.
- **The accountant in the learning test is simulated.** The team wrote the explanations and a script performed the confirmation step.
- **A proposed payment match is only a proposal.** The balance does not change until supporting documents are available and the accountant processes the match.

## Rerunning the evaluation

```bash
python -B -m scripts.hard_cases.build                          # regenerate the data and answers
python -B -m scripts.hard_cases.evaluate                       # methods that do not use AI
python -B -m scripts.hard_cases.evaluate --live --split test   # 23 test cases
python -B -m scripts.hard_cases.evaluate --live --split learning
python -B -m scripts.hard_cases.evaluate --live --split learning --taught --repeat 5
python -B -m scripts.hard_cases.evaluate --live --split learning --untaught --repeat 5
python -B -m scripts.hard_cases.evaluate --live --split learning --taught --loose   # careless explanations
```

The live version requires a key in `.env` and `FINORA_DECISION2_MODE=enforce`. Add `--write` to write `results.json`. Use no more than 4 threads: with 8 threads, Gemini rate-limited the calls and many cases fell back to rules-based reports.
