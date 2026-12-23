# How many orders can Finora process, and how accurate is it?

Measured on 22 Dec 2026 on a laptop (Intel i5-12500H, 16 GB RAM) using simulated data from the case brief. Reconciliation ran on **one CPU core**.

**Conclusion.** Finora reconciled **12,000 orders from 200 stores in 51 seconds**, or about 233 orders per second. Each store’s results remained unchanged when the workload increased fivefold. AI does not run on every order: only 23% of orders became cases, and the rules identified the cause in 546/550 of those cases.

## Rules-based reconciliation

| Workload | Read and validate files | Calculate amounts and find mismatches | Write to database | Total | Throughput | Stores with different results |
|---|---:|---:|---:|---:|---:|---:|
| 40 stores, 2,400 orders, 550 cases | 1.7 seconds | 0.7 seconds | 3.1 seconds | **5.5 seconds** | 436 orders/second | 0 |
| 200 stores, 12,000 orders, 2,750 cases | 12.5 seconds | 4.6 seconds | 34.4 seconds | **51.5 seconds** | 233 orders/second | 0 |

- **Disk writes are the bottleneck**, accounting for two thirds of the total time. The median time to calculate amounts was just 0.02 seconds per store.
- **Quality test under increased load.** The 200-store dataset consists of five copies of the dataset from the case brief. Each copy must produce the same case count, causes, statuses and amounts as the original. No store showed any differences.
- **Variation between runs.** With the laptop running on battery power and nearly out of RAM, the same workload of 12,000 orders took 72 seconds. Another run was excluded because the laptop went to sleep partway through.

**Extrapolation.** At 233 orders per second, one CPU core can process about 840,000 orders per hour. The base scenario has 4,400 active stores in year three. If each store reloads 60 orders per day, that gives 264,000 orders, which would take about 19 minutes. This is an extrapolation, not a test at that scale.

## Concurrent users

Each user makes continuous API calls without pausing. Real users sometimes pause to read, so each thread here generates more load than a real user.

| Threads making continuous calls | Requests per second | 95% of cases opened within | 95% of progress checks completed within | Failed requests |
|---:|---:|---:|---:|---:|
| 5 | 125 | 0.13 seconds | 0.10 seconds | 0 |
| 20 | 167 | 0.43 seconds | 0.26 seconds | 0 |
| 50 | 437 | 0.25 seconds | 0.22 seconds | 0 |

In the first test, 10 requests were rejected at 50 threads because the connection queue had only 5 slots. The queue size was increased to 128 in [server.py](../../src/backend/api/server.py), and the repeat test recorded 0 rejections. The 20-thread test was slower than the 50-thread test because the laptop was running other tasks at the time.

## AI processing

| Question | Answer |
|---|---|
| How many orders need AI? | 2,400 orders generated 550 cases (23%). Of these, 219 payments were still in transit and only needed monitoring |
| How long does one case take? | A median of 14 seconds to investigate and 16 seconds to draft a proposal, measured across four demo cases |
| How many cases per hour? | About 440 cases with four cases running concurrently, extrapolated from the two figures above |
| What limits capacity? | The model provider’s API rate limit. When eight cases ran concurrently, Gemini rejected requests and Finora fell back to the rules. Scaling up requires a dedicated quota |
| Do users have to wait for AI? | No. The rules provide amounts, due dates and evidence immediately. The AI explanation follows |

## Quality

| Test | Result | What it shows |
|---|---|---|
| 50 practice orders with answers supplied in the case brief | 50/50 rows matched: 41/41 amounts and 42/42 dates for which answers were supplied, with both fields blank in eight rows | The rules calculate amounts correctly against the case brief |
| 2,400 orders from the case brief | 100% had a result. Forecasts were not yet possible for 82 orders, with reasons recorded | No orders were missed |
| 4 incident cases with sufficient evidence to make a match, five runs per case | The rules left all 4 open. AI was correct in 20/20 runs | AI resolved the cases the rules left open, with consistent results across runs |
| 7 incident cases where no match should be made, five runs per case | Correctly left open or rejected in 35/35 runs | AI did not guess |
| 12 orders after the accountant taught Finora a custom recording convention | From 0/12 to 12/12 | Finora learned from the accountant |

The last three rows use simulated cases and do not measure accuracy on real data. [Six reconstructed incidents](../../datasets/incident-cases/README.md). See the [evaluation report](../submission/evaluation.md) for details.

## Limitations

- One process and SQLite. Sufficient for the 12-store pilot. Two or more processes require PostgreSQL, which has not been benchmarked.
- The larger workload uses replicated data, not data from genuinely different stores.
- Performance has not been measured for a single store with tens of thousands of orders per month or for concurrent writes by multiple accountants.

## Rerunning the evaluation

```bash
python -B scripts/measure_capacity.py --part orders --copies 1 5
python -B scripts/measure_capacity.py --part users
```

Each command takes about one minute and makes no model calls. Raw figures are in [capacity-results.json](capacity-results.json).
