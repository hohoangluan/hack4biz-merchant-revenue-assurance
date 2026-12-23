# Where should Finora be hosted, how much will it cost and which option is best?

Calculated on 22 Dec 2026 using the [financial model](../submission/financial-model.xlsx). We tested **18 deployment options** and **864 plans**, each under 9 market scenarios, for a total of 7,776 runs. AWS was included for comparison only and has not been deployed.

**Conclusions**

1. **Best option: host Finora on VPBank’s existing platform.** CapEx of VND 744 million, three-year OpEx of VND 2,585 million, base-case NPV of +VND 189.5 million, ROI of 17.1% and payback in 29.6 months.
2. **Fallback: domestic cloud with a compact configuration, using the bank’s existing firewall and logging system.** Base-case NPV of +VND 95.2 million and ROI of 13.6%.
3. **Decision threshold: infrastructure costs must stay below approximately VND 12.6 million per month.** Above this threshold, base-case NPV turns negative. Under the current plan, AWS, Azure, Oracle and buying our own servers all fall short.
4. **How to increase both profitability and adoption: offer free AI to retailers who receive payments into VPBank accounts.** This pays off if the share of payment flows redirected to VPBank rises from 35% to over 44%, or to 41% if AI is used only for difficult cases. The [growth plan](growth-plans.md) also uses partnerships to drive growth: base-case ROI is 39.1%.

> In the low scenario, **every** option makes a loss. The choice of cloud provider cannot offset weak demand. That is why we are requesting only VND 180 million for an initial pilot.

## Can Finora be hosted on AWS?

**The law does not prohibit it, but the requirements are stringent.** Before using cloud services for customer data, the bank must meet all the requirements below. Overseas cloud services carry additional obligations.

| Requirement | Domestic cloud | Overseas cloud | Legal basis |
|---|---|---|---|
| Risk assessment, classification of activities and contingency plan | Yes | Yes | [Circular 09/2020](https://caselaw.vn/van-ban-phap-luat/thong-tu-09-2020-tt-nhnn-an-toan-he-thong-thong-tin-hoat-dong-ngan-hang-dwr85), Article 33 |
| The provider must be a company, hold international security certification and have infrastructure that complies with Vietnamese law | Yes | Yes, harder to demonstrate | Article 34 |
| Contract terms: data return and deletion, maximum downtime and annual independent audit | Yes | Yes | Article 35 |
| Public disclosure of the city and country where data centres outside Vietnam are located | Not applicable | Yes | Article 35 |
| Impact assessment documentation for cross-border transfers of personal data | No, if the AI model is also hosted in Vietnam | Yes | Law 91/2025, Decree 356/2025 |
| Storage of user data in Vietnam | Requirement met | An additional copy in Vietnam or a legal opinion is needed | Law on Cybersecurity 116/2025 |

The competition version calls the AI model through a gateway outside Vietnam, so it **processes simulated data only**. Hosting servers in Vietnam is not enough: the AI component also requires a contract or a domestically hosted model. The team has not yet obtained a legal opinion.

**VPBank already uses AWS.** The bank [migrated 28 applications to AWS in 11 months and set up disaster recovery for 78 systems](https://aws.amazon.com/solutions/case-studies/vpbank-migration-case-study/). The article does not specify the hosting region or the types of data involved. This means the "VPBank platform" in the table below could itself be an AWS environment already approved by the bank. In that case, Finora would use the existing contract, firewall and monitoring systems rather than procure AWS services separately, as in the "AWS" rows in the table.

## Eighteen deployment options

For each cloud provider, we modelled two server sizes and two ways of using shared infrastructure.

- **Compact:** servers with 2 CPUs and 4 GB. **Large:** servers with 4 CPUs and 16 GB. Both configurations include two application servers, a database with a standby instance, a replica at a second site and a test environment. [Capacity measurements](capacity.md) show that the compact configuration has enough processing capacity for the base scenario.
- **Shared:** use the bank’s existing firewall and logging system. **Dedicated:** pay for both separately.

Amounts in VND million. CapEx and OpEx cover three years. OpEx includes VND 45 million in pilot costs.

| Option | Monthly infrastructure cost | CapEx | OpEx | Base-case NPV | Base-case ROI | Payback | Year 3 cost-to-income ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| **VPBank platform** | 6.0 | 744 | 2,585 | **+189.5** | 17.1% | 29.6 months | 49% |
| **GreenNode compact, shared** | 7.4 | 799 | 2,634 | **+95.2** | 13.6% | 30.7 months | 49% |
| AWS Singapore compact, shared | 12.4 | 909 | 2,815 | −159.5 | 4.7% | 33.9 months | 52% |
| Oracle compact, shared | 12.5 | 909 | 2,818 | −162.1 | 4.6% | 33.9 months | 52% |
| GreenNode compact, dedicated | 15.1 | 854 | 2,911 | −181.5 | 3.6% | 34.3 months | 54% |
| GreenNode large, shared | 21.5 | 799 | 3,143 | −312.3 | −1.1% | Not yet | 57% |
| Azure Singapore compact, shared | 19.8 | 909 | 3,082 | −373.5 | −2.3% | Not yet | 57% |
| Oracle compact, dedicated | 20.2 | 964 | 3,095 | −439.1 | −3.9% | Not yet | 57% |
| AWS compact, dedicated | 20.2 | 964 | 3,096 | −439.5 | −3.9% | Not yet | 57% |
| Oracle large, shared | 25.6 | 909 | 3,291 | −540.3 | −7.1% | Not yet | 60% |
| Azure compact, dedicated | 27.9 | 964 | 3,372 | −660.5 | −10.1% | Not yet | 61% |
| GreenNode large, dedicated | 43.4 | 854 | 3,933 | −999.7 | −18.5% | Not yet | 70% |
| Oracle large, dedicated | 45.8 | 964 | 4,017 | −1,177.3 | −21.7% | Not yet | 72% |
| AWS large, shared | 50.1 | 909 | 4,173 | −1,247.0 | −23.3% | Not yet | 74% |
| Azure large, shared | 52.6 | 909 | 4,263 | −1,318.7 | −24.6% | Not yet | 75% |
| Buy our own servers | 34.5 | 1,700 | 3,611 | −1,588.1 | −26.6% | Not yet | 65% |
| AWS large, dedicated | 78.1 | 964 | 5,181 | −2,108.5 | −36.5% | Not yet | 90% |
| Azure large, dedicated | 81.4 | 964 | 5,300 | −2,204.3 | −37.7% | Not yet | 92% |

Low and high scenarios for the three options worth considering:

| Option | Low-scenario NPV | Low-scenario ROI | High-scenario NPV | High-scenario ROI | High-scenario payback |
|---|---:|---:|---:|---:|---:|
| VPBank platform | −1,918.0 | −92.3% | 14,261.2 | 381.3% | 4.2 months |
| GreenNode compact, shared | −2,012.4 | −92.6% | 14,166.8 | 371.5% | 4.6 months |
| AWS compact, shared | −2,267.1 | −93.4% | 13,912.1 | 346.0% | 5.3 months |

**How to read this table**

- Sharing the bank’s infrastructure matters more than the choice of cloud provider. Paying separately for the firewall and logging system alone turns a profit into a loss for the compact GreenNode configuration.
- Choosing large servers from the outset, before they are needed, reduces NPV by approximately VND 400 million to VND 1.5 billion.
- Buying our own servers more than doubles CapEx, and we still have to pay staff to operate them.
- The VND 6 million cost of the VPBank platform is an **assumption**, not yet confirmed. If VPBank allocates more than VND 12.6 million per month, the conclusion changes.

## What criteria does the bank use to assess CapEx and OpEx?

| Criterion | Bank's question | VPBank platform | Shared domestic cloud | Shared AWS Singapore | Purchase hardware |
|---|---|---|---|---|---|
| Legal compliance and data | Is the documentation complete? Where is the data held? | Good | Good, requires a contract under Article 35 | Requires additional documentation for cross-border data transfers | Good |
| Three-year cost | Will total expenditure increase? | VND 3,329 million | VND 3,433 million | VND 3,724 million | VND 5,311 million |
| NPV, payback | Does the investment pay back at a 12% discount rate? | Yes | Yes | Not yet | Not yet |
| Upfront capital | How much capital is tied up before the results are known? | VND 744 million | VND 799 million | VND 909 million | VND 1,700 million |
| Cost-to-income ratio | Will it worsen the overall ratio? VPBank's ratio in 2025 was [24.8%](https://www.kbsec.com.vn/pic/Service/KBSV_Baocaocapnhat_VPB_20260226.pdf) | 49% in year 3 | 49% | 52% | 65% |
| Scalability | What is lost if the pilot stops? | Little | Little, billed monthly | Little | Hardware expenditure |
| Vendor lock-in | Can we switch providers? | Low | Low if standard PostgreSQL is used | Low if proprietary services are avoided | Low |

Finora's cost-to-income ratio of 49% in the third year is still above the bank-wide ratio of 24.8%. The high scenario gives 14%. The project should be presented as an investment in customer retention and higher balances, not as a cost-saving measure.

**Accounting treatment.** Monthly cloud rental is OpEx. Cloud service configuration and customisation costs are also generally expensed unless they create an asset controlled by the bank ([IFRS Interpretations Committee decision, Mar 2021](https://www.ifrs.org/news-and-events/updates/ifric/2021/ifric-update-march-2021/)). Finora software owned by the bank may be capitalised. VPBank's accountants decide the accounting treatment.

### Cost breakdown

| CapEx, VND 744 million | | Fixed OpEx, VND 38.5 million per month | |
|---|---:|---|---:|
| Reused prototype | 135 | Half a full-time operations role | 22.5 |
| Feature completion, NEOBiz, fee collection | 360 | Infrastructure and redundancy | 6.0 |
| Security and compliance | 165 | Monitoring and retesting | 6.0 |
| Acceptance and recovery | 84 | Partner coordination | 4.0 |

There are also costs that vary with customer numbers: VND 5,000 per store per month, VND 10,000 for AI per paid subscription month and VND 60,000–180,000 per new customer.

## Finding the best plan

The search tool combines 18 deployment options × 4 price points × 4 partner network sizes × 3 AI cost levels. Each plan is tested under the low, base and high scenarios and at three levels of customer price sensitivity. **87 out of 864 plans** are profitable in the base scenario at all three levels of price sensitivity.

### Pricing: keep VND 99,000 for now, no reduction yet

Base-scenario NPV on the VPBank platform, in VND million. Figures in brackets show the worst case if customers respond to pricing differently from expected.

| AI cost per case | VND 49,000 | VND 69,000 | VND 99,000 | VND 149,000 |
|---|---:|---:|---:|---:|
| VND 500 | 246.7 (95.6) | 231.9 (149.3) | 212.2 (**212.2**) | 187.5 (104.9) |
| VND 1,000, currently used in the model | 193.9 (61.0) | 196.9 (121.1) | 189.5 (**189.5**) | 173.6 (94.1) |
| VND 2,000 | 88.3 (−8.2) | 126.9 (64.8) | 144.1 (**144.1**) | 145.8 (72.3) |
| Paying stores in year 3 | 614 | 407 | 264 | 162 |

Price makes little difference to NPV: the gap is less than VND 25 million at the cost level currently used. Reducing the price to VND 69,000 attracts 143 more paying customers with comparable profit, so it is worth testing if the aim is to increase user numbers. VND 99,000 is the survey's reference price, so this column does not change with price elasticity.

### Partners: the biggest lever

| Number of accounting partners | 0 | 25 | 50 | 75 |
|---|---:|---:|---:|---:|
| VPBank platform | −643.7 | −227.1 | +189.5 | +606.2 |
| Small shared GreenNode deployment | −738.0 | −321.4 | +95.2 | +511.8 |
| Small shared AWS deployment | −992.8 | −576.1 | −159.5 | +257.1 |

Base-scenario NPV, in VND million. Each partner brings in 50 eligible businesses. No partners have signed yet. With 75 partners, AWS is also profitable, but still trails the VPBank platform by about VND 349 million.

### Free AI for stores that receive payments through VPBank

The bank's biggest benefit is the increase in balances, not the VND 99,000 fee. It could therefore waive the fee in exchange for payment flows: stores that choose VPBank to receive payments get free access to AI.

| Share of stores switching payment flows | 35%, current assumption | 40% | 45% | 50% |
|---|---:|---:|---:|---:|
| NPV, AI at VND 1,000 per case | −208.9 | 18.0 | 244.8 | 471.7 |
| NPV, AI at VND 500 per case | −61.7 | 182.9 | 427.6 | 672.2 |
| Stores with access to AI in year 3 | 1,712 | 1,918 | 2,125 | 2,332 |

- NPV matches that of the current fee model when the switching rate reaches **43.8%** (AI at VND 1,000) or **40.6%** (AI at VND 500).
- The number of stores using AI rises from 264 to about 2,000. This is the strongest customer acquisition lever among the options tested.
- **Risk:** the incentive may reward customers who were already planning to switch. A comparison with a group not offered the incentive is essential. Finora's channel recommendations must remain neutral, and the incentive must be clearly disclosed to business owners.

## Recommendations

| Stage | Deployment environment | Expenditure | Conditions for proceeding |
|---|---|---|---|
| 8-week pilot, 12 SMEs | VPBank test environment or a small domestic cloud deployment | VND 180 million | Meet the pilot thresholds in BRD 11.7. Obtain an actual infrastructure quote |
| Launch | VPBank platform | VND 609 million | Infrastructure costs below VND 12.6 million per month. A list of partners who have signed |
| Fallback | Small shared domestic cloud deployment | Additional VND 55 million upfront | VPBank cannot provide the platform |
| Scale-up | Increase server capacity when measurements indicate a need | Monthly | Load exceeds 70% for four weeks |

**When should we choose AWS?** When VPBank allows Finora to share its existing AWS environment and the additional cost is below VND 12.6 million per month. A separate AWS subscription requires at least around 60 partners. Switching is then feasible because Finora uses standard components: Python, Node and a relational database.

## Pricing sources and assumptions

| Item | Price | Source or assumption |
|---|---|---|
| GreenNode, 30 days, excluding VAT | 2×4 server: VND 567,600. 4×16 server: VND 1,905,600. PostgreSQL 2×4: VND 1,096,000. PostgreSQL 4×16: VND 3,464,000 | [Price list](https://greennode.ai/pricing), accessed 22 Dec 2026 |
| Next-generation firewall, monthly | 2 CPUs: VND 5,640,000. 4 CPUs: VND 11,400,000 | [FPT Cloud](https://fptcloud.com/bang-gia/) |
| AWS Singapore, hourly | t4g.medium USD 0.0424. m7g.xlarge USD 0.204. PostgreSQL with redundancy USD 0.203 and USD 0.937 | [EC2](https://aws.amazon.com/ec2/pricing/on-demand/), [RDS](https://aws.amazon.com/rds/postgresql/pricing/). Hourly rates before commitment discounts |
| Azure Southeast Asia, hourly | B2s USD 0.0528. D4as v5 USD 0.216. PostgreSQL USD 0.122 per vCore | [Public pricing API](https://prices.azure.com/api/retail/prices) |
| Oracle Cloud, hourly | E5 USD 0.03 per OCPU, USD 0.002 per GB. PostgreSQL USD 0.098 per OCPU | [Price list](https://www.oracle.com/cloud/price-list/) |
| Dell R660xs server | VND 107,700,000 per server | [Phong Vũ](https://phongvu.vn/c/may-chu-server-dell) |
| Exchange rate | VND 26,250 per USD | [Vietcombank selling rate on 12 Dec 2026](https://thoibaotaichinhvietnam.vn/ty-gia-usd-hom-nay-12-12-usd-trong-nuoc-giam-trai-chieu-the-gioi-nhieu-thanh-vien-fed-du-bao-tang-lai-suat-3-lan-208429.html) |

**Team assumptions, to be replaced with quotations:** VAT of 10% is not recoverable. Storage and bandwidth add 10%. Legal and security work adds 1 to 4 person-months at VND 55 million per person-month: 1–2 for domestic deployment, 3–4 for overseas deployment. The hardware purchase option includes four servers, plus 50% for RAM, drives and warranty, VND 200 million for a firewall, VND 12 million per month for colocation and half of one operator’s time. Overseas cloud options use the same firewall price as domestic options. The team has not yet compared Google Cloud because it could not access the pricing page, or Viettel IDC and VNPT because it does not yet have price lists covering all components.

All other business metrics come from the financial model and are mostly team hypotheses.

## Rerunning the evaluation

```bash
python -B scripts/deployment_scenarios.py --write
```

The command takes about two seconds to run. The first option must produce exactly the NPV published in the BRD, or the command will stop. The source figures are in [deployment-scenarios.json](deployment-scenarios.json).
