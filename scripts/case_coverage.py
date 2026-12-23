"""List the rule-based action, owner and approvals of every case in the BTC package. No model is called.

python -B scripts/case_coverage.py            # print the summary
python -B scripts/case_coverage.py --write    # also save docs/quality/case-coverage.md and .csv
"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.stdout.reconfigure(encoding='utf-8')

from backend.api.pipeline import evaluate_snapshot
from backend.cli import DEFAULT_AS_OF
from backend.channel_review.api import recommend
from backend.common.paths import DEFAULT_DATASET
from backend.contracts.cases import case_refs
from backend.data_integration.service import ingest_package
from backend.financial_intelligence.context import EvaluationContext
from backend.governance.approval import approval_requirement
from backend.policy_catalog import build_policy
from backend.recovery.context import bind_context
from backend.recovery.fallback import fallback
from backend.recovery.policy import options_for
from backend.shared_state.zones import InMemoryZoneStore

OUT = ROOT / 'docs/quality/case-coverage'
AS_OF = datetime.fromisoformat(DEFAULT_AS_OF)
KIND = {'claim': 'Tra soát đối tác', 'claim_customer': 'Nhắc khách trả nốt', 'refund': 'Hoàn tiền khách', 'chargeback_response': 'Phản hồi tranh chấp thẻ',
        'book_correction': 'Sửa sổ', 'request_data': 'Xin chứng từ, 0 đồng', 'wait_and_recheck': 'Hẹn kiểm lại',
        'no_action': 'Không cần xử lý tiền'}
FIELDS = ('merchant_id', 'case_key', 'primary_code', 'cause_status', 'money_state', 'action', 'amount_vnd', 'owner',
          'counterparty', 'approvals', 'recheck_on')


def rows():
    orders, found = Counter(), []
    snapshots = ingest_package(DEFAULT_DATASET, receipt_id='RCPT-COVERAGE', received_at=AS_OF).snapshots
    for mid, snapshot in sorted(snapshots.items()):
        ctx = EvaluationContext(snapshot, build_policy(snapshot), AS_OF)
        release = evaluate_snapshot(ctx).release
        orders['all'] += len(release.orders)
        orders['conclusion'] += sum(bool(row.primary_code and row.money_state and row.books_state) for row in release.orders)
        for row in release.orders:
            expected = row.expected
            known = expected.contractual_net_vnd is not None and expected.expected_payout_date is not None
            orders['forecast' if known else 'explained' if expected.reason else 'silent'] += 1
        store = InMemoryZoneStore()
        store.require_active_release = lambda *_: None  # Nothing is stored; only this release exists here.
        advice = recommend(store, ctx, release)
        orders['merchants'] += 1
        orders['advised'] += bool(advice) and all(row['decision'] and row['keep_review'] and row['vpbank_note'] for row in advice)
        orders['channels'] += len(advice)
        for ref in case_refs(release):
            options = options_for(ctx, bind_context(ctx, release, ref.case_key), set())
            choice = fallback(options, release.release_id)['option_id']
            option = next(item for item in options if item.selection_id(release.release_id) == choice)
            action = option.action
            books = action.involves_books or any(item.involves_books for item in option.obligations)
            schedule = action.kind in ('wait_and_recheck', 'no_action')  # Recorded in the diary, nothing to hand off.
            needed = 0 if schedule else approval_requirement(SimpleNamespace(
                recoverable_vnd=option.amount_vnd, involves_books=books, action_kind=action.kind))['approvers_required']
            found.append(dict(
                merchant_id=mid, case_key=ref.case_key, primary_code=ref.primary_code, cause_status=ref.cause_status,
                money_state=ref.money_state,
                action='claim_customer' if action.kind == 'claim' and option.responsible_party == 'customer' else action.kind, amount_vnd=option.amount_vnd,
                owner=option.workflow_owner or '', counterparty=option.responsible_party or '', approvals=needed,
                recheck_on=option.recheck_on or option.deadline or ''))
    return orders, found


def dong(amount):
    return f'{amount:,}'.replace(',', '.')


def report(found):
    groups = defaultdict(list)
    for row in found:
        groups[row['action']].append(row)
    lines = ['| Hành động theo quy tắc | Hồ sơ | Số tiền đề nghị, đồng | 0 chữ ký | 1 chữ ký | 2 chữ ký |', '|---|---:|---:|---:|---:|---:|']
    for kind in KIND:
        items = groups.pop(kind, [])
        if items:
            signed = Counter(row['approvals'] for row in items)
            lines.append(f"| {KIND[kind]} | {len(items)} | {dong(sum(row['amount_vnd'] for row in items))} | {signed[0]} | {signed[1]} | {signed[2]} |")
    assert not groups, groups.keys()
    codes = defaultdict(Counter)
    for row in found:
        codes[row['primary_code']][KIND[row['action']]] += 1
    causes = ['| Mã chính | Hồ sơ | Hành động |', '|---|---:|---|']
    for code, actions in sorted(codes.items(), key=lambda item: (-item[1].total(), item[0])):
        causes.append(f"| `{code}` | {actions.total()} | {', '.join(f'{name} {count}' for name, count in actions.most_common())} |")
    return lines, causes


def page(count, found, lines, causes):
    orders = count['all']
    transit = sum(row['money_state'] == 'in_transit' for row in found)
    return '\n'.join([
        '# Mọi hồ sơ đều có hành động, người phụ trách và mức duyệt', '',
        f'**Kết luận.** {dong(orders)} đơn của Ban tổ chức sinh {len(found)} hồ sơ. Cả {len(found)} hồ sơ có một hành động theo quy tắc, '
        f'một nhóm phụ trách và số chữ ký cần có. {transit} hồ sơ là tiền còn trong hạn, chỉ hẹn kiểm lại. '
        f'{len(found) - transit} hồ sơ còn lại cần tra soát, hoàn khách, sửa sổ hoặc xin chứng từ.', '',
        '## Từ đơn đến khuyến nghị', '',
        '| Bước | Kết quả |', '|---|---:|',
        f"| Đơn có số tiền và ngày dự kiến nhận | {dong(count['forecast'])}/{dong(orders)} |",
        f"| Đơn chưa dự báo được, có ghi lý do | {count['explained']}/{dong(orders)} |",
        f"| Đơn có kết luận về tiền, sổ và mã nguyên nhân | {dong(count['conclusion'])}/{dong(orders)} |",
        f"| Hồ sơ có hành động, nhóm phụ trách và mức duyệt | {len(found)}/{len(found)} |",
        f"| Cửa hàng có khuyến nghị cho mọi kênh, kèm câu trả lời về VPBank | {count['advised']}/{count['merchants']} |",
        f"| Kênh bán được xét | {count['channels']} |", '',
        '## Theo hành động', '', *lines, '',
        'Số tiền sửa sổ là giá trị bút toán cần sửa, không phải tiền thu hồi. Hồ sơ xin chứng từ mang giá trị 0 đồng vì chưa đủ căn cứ '
        'để đòi hay trả. Khi nạp chứng từ mới, quy tắc tính lại hành động.', '',
        '## Theo nguyên nhân', '', *causes, '',
        '## Phạm vi của phép kiểm', '',
        '- Bảng cho biết hành động do **quy tắc** chọn tại mốc chốt 02/12/2026. Đây cũng là phương án dùng khi AI lỗi.',
        '- Bảng không chứng minh hai Agent AI đã chạy trên mọi hồ sơ. Kết quả với AI thật nằm ở [báo cáo đánh giá](../submission/evaluation.md).',
        '- Số chữ ký tính theo từng hồ sơ. Khi các hồ sơ liên quan cộng lại vượt 1.000.000 đồng, hệ thống yêu cầu hai người (R08).',
        '- Chữ ký chỉ có sau khi người có tên duyệt. Chưa hồ sơ nào trong bảng được coi là đã duyệt hoặc đã thu tiền.', '',
        f'Danh sách {len(found)} hồ sơ: [case-coverage.csv](case-coverage.csv). Chạy lại: `python -B scripts/case_coverage.py --write`.', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--write', action='store_true')
    options = parser.parse_args()
    total, found = rows()
    assert all(row['owner'] for row in found), 'A case has no owner'
    assert not total['silent'], f"{total['silent']} orders have neither a forecast nor a reason"
    text = page(total, found, *report(found))
    print(text)
    if options.write:
        OUT.with_suffix('.md').write_text(text, encoding='utf-8', newline='\n')
        with open(OUT.with_suffix('.csv'), 'w', encoding='utf-8-sig', newline='') as file:
            writer = csv.DictWriter(file, FIELDS)
            writer.writeheader()
            writer.writerows(found)
