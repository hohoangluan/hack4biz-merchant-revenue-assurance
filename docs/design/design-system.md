# Interface design system

Current screenshots are in [section 5 of the submission package](../submission/ui/README.md).

## Store owner navigation

The sidebar shows only icons. Labels appear on hover or keyboard focus. **Công việc** (Work) and **Kinh doanh** (Business) are grouped together. **Thiết lập và hỗ trợ** (Settings and support) is in a separate group, and the account profile is at the bottom. On mobile, the five main items are Dòng tiền (Cash flow), Hộp duyệt (Approval inbox), Cửa hàng (Stores), Cải tiến (Improvements) and Quyền (Permissions). The incoming payments calendar and differences for the period are under Dòng tiền (Cash flow).

**Operational improvements.** The screen suggests starting with common errors. The advisory template separates the owner's tasks, the accountant's checks, how to measure results and when to stop.

| Screen | How to use it |
|---|---|
| Phân tích cửa hàng (Store analysis) | Select a store to see revenue and open items. Both charts use the same source names to compare where sales revenue comes from and where money is still missing. |
| Lịch tiền về (Incoming payments calendar) | Select a day to see which stores are expected to receive payments. The seven-day total is at the bottom of the calendar. |
| Cải tiến vận hành (Operational improvements) | See recurring errors, how to fix them, how to measure results and when to switch partners. |
| Đề xuất cho kế toán (Recommendations for accountants) | See the status of each sales channel, review the proposed action and open the relevant supporting documents in the case. |

## Four sections for business owners

Business owners have four sections on both desktop and mobile. Dark green highlights money received or the preferred option. Metrics always show the observation period, scope and unit. Each screen clearly labels simulated amounts, self-set targets and actual results.

| Screen | What the owner decides |
|---|---|
| Dòng tiền (Cash flow) | Check money received, amounts still missing, refunds due to customers and how much can be spent over the next seven days. |
| Hộp duyệt (Approval inbox) | Confirm the correct version, supporting evidence and first approver. Choose whether to sign or request a review. |
| Cải tiến vận hành (Operational improvements) | Review rule-based recommendations for each channel and check the assumptions and the closest VPBank option. |
| Quyền dữ liệu (Data permissions) | Grant or revoke permissions by store and purpose. |

On mobile, the short navigation label is **Cải tiến** (Improvements). The screen title remains **Cải tiến vận hành** (Operational improvements). The main routes are `#owner`, `#owner-approvals`, `#owner-prevention` and `#owner-consent`. The old link `#owner-channels` opens Cải tiến vận hành (Operational improvements). The detail screen has a **Tất cả phương án** (All options) button. The match rate on a recommendation covers only the group of transactions shown next to it. Owners can view data for the whole channel via **So sánh số liệu** (Compare figures).

## General conventions

The current interface serves **accountants** and **business owners**.

| Role | What to do first |
|---|---|
| Store owner | Review money received, overdue amounts, refunds due to customers and cases awaiting approval. Select a store to narrow down the differences. |
| Accountant | Open cases that need action and check the supporting documents and next step. Cases involving customer money come before items involving store funds. |

| Component | Current convention |
|---|---|
| Background and text | Background `#e7e5e1`, cards `#fbf9fa`, text `#191918`, secondary text `#61635f`, dividers `#e8e6e4`. Be Vietnam Pro with tabular figures. |
| Highlights | Mint green marks the total receivable and the selected area. Primary buttons are black. Each status has its own label, icon and colour. Refunds due to customers are always shown separately. |
| Navigation | From 761px upwards, the sidebar always uses icons with tooltips and no longer has an expanded mode. At 760px and below, navigation is at the bottom and uses labels. `Ctrl K` or `⌘ K` opens order lookup. |
| Business owner | Keep the selected period of 28, 7, 3 or 1 days when switching stores. Differences are grouped by order date and money received by credit date. Accountant alerts and cases awaiting approval are shown by store, regardless of the selected period. |
| Charts and tables | Bars count only the part of each week within the selected period. Select a channel to pin its amount to the centre of the chart. Open **Chi tiết** (Details) to see all comparison columns, fees and non-sales credits. Simulated amounts are shown separately from money received after resolution. |
| Accountant | The overview reads finalised amounts from `/view` and statuses from `/workspace` for the same version. For cases in the queue requiring two signatures, check the first step in the case. If it cannot be read, show **Chưa xác minh** (Not verified). |
| Interactions | Select a case count to open the corresponding filtered view. Select a card in Đối soát (Reconciliation) to apply a filter. Select it again to clear the filter. When switching tabs or cases on the Đối soát (Reconciliation) screen, drafts remain in memory. Save edits before leaving the screen or reloading the page. |
| Motion | Play the page transition only when switching screens. Show the correct amount from the start. Support `prefers-reduced-motion`. |

The source code is in `src/frontend/public/`. Shared colours are in `css/tokens.css`, and navigation is in `js/components/chrome.js`. Run `node tests/frontend/run.mjs` and `python tests/frontend/owner-browser.py` with the frontend running.
