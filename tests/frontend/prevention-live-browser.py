"""Trace C02 -> Terra submission -> Gemini Decision -> both APIs -> DOM on disposable services.

Run from root with PYTHONPATH=src, FINORA_LIVE_AI=1 and FINORA_LIVE_DECISION2=1.
No prompts, provider responses or credentials are logged.
"""
from contextlib import ExitStack
import json
import os
from pathlib import Path
from runpy import run_path
import sys
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from backend.agents import gemini_decision, llm
from backend.prevention.agent import OWNER_FIELDS, OUTPUT_TOOL
from backend.resolution.api import sync_cases


CASES = {
    'MCH-018': ('WEB', 'ONEPAY', 'SHIPPING_OMITTED', 70000),
    'MCH-011': ('WEB', 'MOMO', 'STALE_FEE_SCHEDULE', 4264),
    'MCH-033': ('WEB', 'GHTK', 'COD_NOT_REMITTED', 1259485),
    'MCH-038': ('POS', 'BANK_TRANSFER', 'TRANSFER_UNMATCHED', 278000),
    'MCH-037': ('POS', 'VIETQR', 'REFUND_NOT_SYNCED', 278000),
}


def exercise(browser, mid):
    channel, partner, cause, amount = CASES[mid]
    recovery_only = os.getenv('FINORA_TEST_RECOVERY_ONLY') == '1' and mid == 'MCH-033'
    unrelated = os.getenv('FINORA_TEST_UNRELATED_SWITCH') == '1' and mid == 'MCH-037'
    wrong_title = 'Thử phân bổ sang MoMo'
    challenge = recovery_only or (mid == 'MCH-018' and os.getenv('FINORA_TEST_BAD_MEASURE') == '1')
    criterion = 'structural_fit' if recovery_only else 'measure_fit'
    tracking_title = 'Theo dõi tiền COD GHTK theo từng vận đơn'
    wrong_measure = 'Đếm số lượt thích bài viết quảng cáo của cửa hàng trong tháng.'
    start = run_path(str(Path(__file__).with_name('receipts-browser.py')))['local_service']
    sent, reviewed, errors, investigations = [], [], [], []
    complete, score = llm.OpenAICompatibleLLM.complete, gemini_decision.score_checks

    def submit(model, agent, messages, tools, *, timeout):
        reply = complete(model, agent, messages, tools, timeout=timeout)
        if agent == 'prevention_policy':
            assert tools[0]['function']['name'] == 'ask_policy'
            data = json.loads(messages[-1]['content'])
            print(mid, 'policy plan', data['channel'], data['focus']['partner'], flush=True)
        if agent == 'investigation':
            investigations.append(agent)
        if agent == 'prevention':
            assert model.model == 'cx/gpt-6.1-terra'
            context = json.loads(messages[-1]['content'])
            calls = reply.get('tool_calls') or []
            if len(calls) == 1 and calls[0]['function']['name'] == OUTPUT_TOOL:
                args = json.loads(calls[0]['function']['arguments'])
                if (unrelated and (args.get('plan_vi') or {}).get('cause_code') == 'FEE_NOT_ACCRUED'
                        and 'revision' not in context):
                    # Replay the old causal error without a price lookup, so the semantic gate itself must catch it.
                    args['plan_vi'].update(title=wrong_title,
                        owner='Với đơn ví mới, thử mời khách chọn MoMo và giữ ZaloPay đối chứng.',
                        impact='Nếu MoMo ghi đủ phí hơn, có thể tránh sai lệch như '
                               + context['impact_facts']['process_change']['amount'] + ' trong nhóm đơn này.',
                        comparison='Nếu MoMo ghi phí đủ hơn, cửa hàng sẽ ít phải tìm các khoản phí bị sót.')
                    args['plan_vi'].pop('fee_comparison_id', None)
                    calls[0]['function']['arguments'] = json.dumps(args, ensure_ascii=False)
                elif challenge and context['channel'] == channel and 'revision' not in context:
                    # Test-only fault injection. All model requests and reviews still go over the network.
                    assert args['decision'] == 'process_change'
                    if recovery_only:
                        # Regression case based on a previously accepted card. This only reacts to old shipments.
                        args['rationale_vi'] = 'Cửa hàng còn các khoản tiền thu hộ chưa ghi nhận từ GHTK.'
                        args['plan_vi'] = dict(
                            cause_code=cause, current_title='Khách đã trả tiền nhưng cửa hàng chưa nhận được tiền thu hộ GHTK',
                            current='Một số vận đơn GHTK trên website có ghi nhận thu hộ nhưng chưa thấy tiền chuyển về theo kỳ dự kiến.',
                            current_effect='Khoản tiền chưa nhận làm giảm vốn khả dụng của cửa hàng.',
                            title=tracking_title,
                            owner='Lập danh sách các vận đơn GHTK còn chờ, đối chiếu và liên hệ hãng để hỏi từng khoản.',
                            impact='Phát hiện những khoản chưa nhận để trao đổi sớm với hãng.',
                            comparison='Thay vì xem tiền về theo đợt, kiểm tra từng vận đơn chưa nhận.',
                            tradeoff='Nhân viên cần thêm thời gian đối chiếu từng khoản.',
                            measure='So sánh tỷ lệ vận đơn GHTK chưa nhận tiền giữa các kỳ tương đương.')
                    else:
                        args['plan_vi']['measure'] = wrong_measure
                    calls[0]['function']['arguments'] = json.dumps(args, ensure_ascii=False)
                sent.append((context, args))
        return reply

    def check(data, questions):
        try:
            scores = score(data, questions)
        except gemini_decision.DecisionError as exc:
            print(mid, 'gate error', exc.code, 'checks', len(questions), flush=True)
            raise
        doc = json.loads(data)
        if 'observations' in doc.get('facts', {}) and 'rationale_fit' in questions:
            reviewed.append((doc, scores))
        return scores

    with ExitStack() as stack:
        stack.enter_context(patch.object(llm.OpenAICompatibleLLM, 'complete', submit))
        stack.enter_context(patch.object(gemini_decision, 'score_checks', check))
        api, url = start(stack, mid=mid)
        _, release = api.binding(mid)
        sync_cases(api.workflow.store, release)
        base = url.split('?')[0]
        path = f'{base}api/merchants/{mid}/recommendations'

        def login(account):
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            stack.callback(page.close)
            page.on('pageerror', lambda error: errors.append(type(error).__name__))
            assert page.request.post(base + 'api/session', data={'account_id': account}).ok
            return page

        owner = login('ACC-LEHA')
        with owner.expect_response(lambda r: r.url.endswith('/recommendations?view=owner')) as reply:
            owner.goto(base + '?shop=' + mid + '#owner-prevention')
        cold = reply.value.json()
        assert cold['preview'] and cold['preparing']
        assert all(r['decision'] is None and not r['verified_plan'] for r in cold['items'])
        expect(owner.locator('#oo-base')).to_be_visible()
        expect(owner.locator('[data-verified-plan]')).to_have_count(0)
        expect(owner.locator('[data-preparation] strong')).to_have_count(0, timeout=225000)
        ready = owner.request.get(path + '?view=owner').json()
        assert not ready['preview'] and not ready['preparing'], (mid, len(sent), len(investigations), ready['retryable'])
        clerk = login('ACC-MAI')
        raw = clerk.request.get(path).json()
        assert ready['release_id'] == raw['release_id'] == release.release_id
        rows = raw['recommendations']
        for row in rows:
            trace = row.get('trace', {})
            receipt = trace.get('decision_review', {})
            print(mid, row['channel'], row['source'], row['decision'], trace.get('stop_reason'),
                  trace.get('policy_stage'), trace.get('plan_errors', []),
                  receipt.get('verdict'), receipt.get('error'), [c['code'] for c in receipt.get('checks', ()) if c['score'] >= .2],
                  {k:v.get('reason') for k,v in trace.get('narrative', {}).items() if v.get('reason')},
                  [(a.get('verdict'), a.get('issues')) for a in trace.get('attempts', [])], flush=True)
            if row['source'] == 'ai':
                assert receipt['mode'] == 'enforce' and not receipt['blocking'] and receipt['verdict'] == 'pass'
                assert receipt['model'] == 'gemini-decision-2'
                assert receipt['gate_name'] == 'Improve and Prevent Quality Gate'
                assert trace['tools'] == [dict(tool=OUTPUT_TOOL, status='ok', ref=None)]
            else:
                assert not row['verified_plan'] and not row['plan_vi'] and row['decision'] is None
        print(mid, 'Terra submissions', len(sent), 'Gemini Decision responses', len(reviewed), flush=True)
        item = next(r for r in ready['items'] if r['channel'] == channel)
        raw_item = next(r for r in rows if r['channel'] == channel)
        plans = item['issue_plans']
        expected = {cause} | {'MCH-037': {'FEE_NOT_ACCRUED'}, 'MCH-038': {'CHARGEBACK'}}.get(mid, set())
        print(mid, 'approved', [(p['verified_plan']['code'], 'fee_comparison' in p['verified_plan'],
                               'vpbank' in p['verified_plan']) for p in plans], flush=True)
        assert {p['verified_plan']['code'] for p in plans} == expected, mid
        assert len(plans) == len(expected) == len(raw_item['issue_plans'])
        assert investigations, mid
        if unrelated:
            repair = next(c['revision'] for c, _ in sent if c.get('revision', {}).get(
                'previous', {}).get('plan_vi', {}).get('title') == wrong_title)
            issues = {i['code'] for i in repair['issues']}
            print(mid, 'unrelated wallet trial rejected by', sorted(issues), flush=True)
            assert {'title_fit', 'cause_fit'} <= issues
            assert wrong_title not in str(raw) and wrong_title not in str(ready)
        if challenge:
            assert 1 <= raw_item['trace']['revisions'] <= 3
            first = raw_item['trace']['attempts'][0]
            assert criterion in first['issues'], first['issues']
            revision = next(c['revision'] for c, a in sent if 'revision' in c)
            issue = next(i for i in revision['issues'] if i['code'] == criterion)
            assert issue['quality_level'] == first['quality_levels'][criterion]
            print(mid, criterion, 'corrected after level', issue['quality_level'], flush=True)
            suppressed = tracking_title if recovery_only else wrong_measure
            assert suppressed not in str(raw) and suppressed not in str(ready)
        def visible(root, plan):
            expect(root).to_be_visible(timeout=15000)
            toggles = root.locator('details.od-more > summary').all()
            for toggle in toggles:
                toggle.click()
            text = root.inner_text()
            keys = [k for k in (*OWNER_FIELDS, 'vpbank', 'accountant') if k in plan]
            assert all(plan[k] in text for k in keys), (mid, [k for k in keys if plan[k] not in text])
            assert 'Quy trình hiện tại' not in text
            assert root.locator('.rb-tradeoff > b').inner_text() == 'Rủi ro'
            assert root.locator('.rb-benefits > b').inner_text() == 'Lợi ích'
            if ref := plan.get('vpbank_reference'):
                assert root.locator('[data-plan-vpbank-source]').get_attribute('href') == ref['source']
            if fee := plan.get('fee_comparison'):
                assert fee['source'] in root.locator('[data-plan-fees]').inner_text()
            assert all(plan[k] in root.locator('[data-plan-current]').inner_text() for k in OWNER_FIELDS[:3])
            assert all(plan[k] in root.locator('.rb-improve').inner_text() for k in OWNER_FIELDS[3:])
            for toggle in toggles:
                toggle.click()

        def selector(plan):
            return f'[data-verified-plan][data-plan-code="{plan["code"]}"][data-plan-partner="{plan["partner"]}"]'

        expect(owner.locator('#oo-base [data-verified-plan]')).to_have_count(len(expected), timeout=15000)
        for toggle in owner.locator('.od-books:not([open]) > summary').all():
            toggle.click()
        for issue in plans:
            plan = issue['verified_plan']
            code = plan['code']
            raw_plan = next(i['verified_plan'] for i in raw_item['issue_plans'] if i['verified_plan']['code'] == code)
            assert 'accountant' not in plan
            assert raw_plan['accountant'].strip() and raw_plan['accountant'] != plan['owner']
            if code == cause:
                assert plan['partner'] == partner and issue['process_trial']['amount_vnd'] == amount
                card = owner.locator('#oo-base ' + selector(plan))
            context, args = next((c, a) for c, a in reversed(sent) if c['channel'] == channel
                                 and (a.get('plan_vi') or {}).get('cause_code') == code)
            rail = next(r for r in context['metrics'] if all(r[k] == plan[k] for k in ('method', 'partner')))
            assert rail['signal']['code'] == code and rail['signal']['amount_vnd'] == issue['process_trial']['amount_vnd']
            assert not {'accountant', 'title', 'order_refs', 'batch_ids'}.intersection(rail['signal'])
            doc, scores = next((d, s) for d, s in reversed(reviewed) if d['facts']['channel'] == channel
                               and (d['facts'].get('process_signal') or {}).get('code') == code)
            assert doc['facts']['process_signal'] == rail['signal']
            assert doc['facts']['case_evidence'] == context['case_evidence']
            assert doc['facts']['policy_answers'] == context['policy_answers'] and 'policy_fit' in scores
            print(mid, 'C12', len(context['policy_answers']), 'answers',
                  max(q['batch'] for q in context['policy_questions']), 'batches', flush=True)
            if mid == 'MCH-033':
                fees = {a['partner']: a['processing_fee_vnd'] for a in context['policy_answers']
                        if a['topic'] == 'processing_fee'}
                assert fees['GHTK'] == fees['GHN'] == fees['JNT'] == 63210
            evidence = context['case_evidence']
            investigation, policy = evidence['investigation'], evidence['policy']
            print(mid, code, 'cases', investigation['case_count'], 'investigated', investigation['reviewed'],
                  'C12 checks', policy['checked'], 'disputed', investigation['disputed'],
                  'with VPBank', bool(plan.get('vpbank')), 'fees', bool(plan.get('fee_comparison')), flush=True)
            assert investigation['order_count'] >= 2
            assert investigation['case_count'] >= 1 and policy['checked'] >= 1
            if mid == 'MCH-018':
                assert investigation['reviewed'] == 2
            assert {'cause_fit', 'structural_fit', 'benefit_fit', 'measure_fit', 'tradeoff_fit', 'current_effect_fit'} <= scores.keys()
            assert not any(c.isdigit() for c in plan['current_title'])
            facts = context['impact_facts']['process_change']
            if facts['basis'] == 'verified_book_difference':
                assert plan['impact'].count(facts['amount']) == 1
            if mid == 'MCH-037' and code == 'FEE_NOT_ACCRUED':
                assert 'vpbank_fit' in scores and 'title_fit' in scores and 'fee_comparison' not in plan
                assert plan['vpbank_reference']['fit'] == 'different_payment_flow'
                assert 'MerchantQR' in plan['vpbank'] and 'MoMo' not in plan['owner']
                assert not context['fee_comparisons']
                assert any(a.get('scope') == 'future_qr_payments_only' for a in context['policy_answers'])
            proof = owner.locator('#oo-base ' + selector(plan) + ' [data-plan-evidence]').inner_text()
            assert facts['amount'].split()[0] in proof and f"{rail['signal']['affected']}/{rail['signal']['total']} đơn" in proof
            assert args['decision'] == issue['decision'] == 'process_change'
            for k in (*OWNER_FIELDS, 'vpbank'):
                assert doc['narrative']['plan_vi'].get(k) == plan.get(k) == raw_plan.get(k)
                if k in plan:
                    assert args['plan_vi'][k] == plan[k]
            assert args['rationale_vi'] == doc['narrative']['rationale_vi'] == issue['approved_rationale']
            if args['plan_vi'].get('fee_comparison_id'):
                fee_id = args['plan_vi']['fee_comparison_id']
                assert context['fee_comparisons'][fee_id] == plan['fee_comparison'] == raw_plan['fee_comparison']
                assert doc['facts']['fee_comparison'] == dict(plan['fee_comparison'], id=fee_id)
            if mid == 'MCH-033':
                assert 'vpbank' not in plan
            visible(owner.locator('#oo-base ' + selector(plan)), plan)
        for width in (1366, 390):
            owner.set_viewport_size({'width': width, 'height': 900})
            assert owner.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            if folder := os.getenv('FINORA_TEST_SCREENS'):
                # Anchor the fixed mobile navigation below all content in a full-page capture.
                height = owner.evaluate('document.documentElement.scrollHeight')
                owner.set_viewport_size({'width': width, 'height': height})
                owner.screenshot(path=Path(folder) / f'{mid}-{width}.png', animations='disabled', full_page=True)
                owner.set_viewport_size({'width': width, 'height': 900})
        card.locator('a.oc-plan-link').click()
        before = len(sent), len(reviewed)
        for reload in (False, True):
            if reload:
                owner.reload()
            for issue in plans:
                plan = issue['verified_plan']
                visible(owner.locator('#oc-plan ' + selector(plan)), plan)
        clerk.goto(base + '?shop=' + mid + '#improvements')
        for issue in raw_item['issue_plans']:
            plan = issue['verified_plan']
            visible(clerk.locator('#ip-channels ' + selector(plan)), plan)
        if mid == 'MCH-011':
            target = clerk.locator('#ip-channels [data-plan-partner="MOMO"][data-plan-code="STALE_FEE_SCHEDULE"]')
            expect(target.locator('.ip-order')).to_have_count(2)
            if folder := os.getenv('FINORA_TEST_SCREENS'):
                target.screenshot(path=Path(folder) / 'momo-accountant.png', animations='disabled')
            target.locator('[data-suggest-open]').click()
            note = 'Em đề xuất thử quy trình này với các lô MoMo từ kỳ tới. Anh chị xem giúp trước khi áp dụng cho cả nhóm.'
            clerk.locator('[data-suggest-dialog] textarea').fill(note)
            clerk.locator('[data-suggest-send]').click()
            expect(target.locator('[data-suggest-status]')).to_contain_text('Đã gửi')
            owner.goto(base + '?shop=' + mid + '#owner-prevention')
            inbox = owner.locator('[data-owner-group="sent"] [data-plan-partner="MOMO"]')
            expect(inbox.locator('[data-suggested-by]')).to_contain_text('Kế toán Nguyễn Thu Mai đề xuất')
            expect(inbox.locator('[data-suggest-note]')).to_have_text(note)
            for width in (1366,390):
                owner.set_viewport_size({'width':width,'height':900})
                assert owner.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                if folder := os.getenv('FINORA_TEST_SCREENS'):
                    height = owner.evaluate('document.documentElement.scrollHeight')
                    owner.set_viewport_size({'width':width,'height':max(height,900)})
                    inbox.screenshot(path=Path(folder) / f'momo-owner-{width}.png', animations='disabled')
            inbox.locator('[data-suggest-seen]').click()
            expect(inbox).to_contain_text('Bạn đã xem')
            clerk.reload()
            expect(target.locator('[data-suggest-status]')).to_contain_text('Chủ đã xem')
        assert (len(sent), len(reviewed)) == before
        assert not errors, errors
        print(mid, 'PASS', cause, amount, 'tool = review = owner = accountant; reload reused approved run', flush=True)


if __name__ == '__main__':
    if not all(os.getenv(k) == '1' for k in ('FINORA_LIVE_AI', 'FINORA_LIVE_DECISION2')):
        raise SystemExit('This test needs both live model flags.')
    os.environ.update(FINORA_AI_MODE='live', FINORA_DECISION2_MODE='enforce',
                      AGENT_MODEL='cx/gpt-6.1-terra', GEMINI_DECISION_MODEL='gemini-decision-2')
    with sync_playwright() as engine:
        browser = engine.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        try:
            failures = []
            for mid in sys.argv[1:] or CASES:
                try:
                    exercise(browser, mid)
                except Exception as exc:
                    import traceback
                    failures.append(mid)
                    frames = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == __file__]
                    print(mid, 'FAIL', type(exc).__name__, frames, flush=True)
            if failures:
                raise SystemExit('Check failed for ' + ', '.join(failures))
        finally:
            browser.close()
