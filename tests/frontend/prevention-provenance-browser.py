"""Three isolated services. Script both transports and verify API-to-DOM fidelity for both roles."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from backend.agents import gemini_decision
from backend.agents.fake import ScriptedLLM
from backend.orchestrator.prevention_evidence import policy_reader
from backend.prevention.api import recommend


HERE = Path(__file__).parent
MID = 'MCH-018'
CURRENT = ('current_title', 'current', 'current_effect')
SOLUTION = ('title', 'owner', 'impact', 'comparison', 'tradeoff', 'measure')
FIELDS = CURRENT + SOLUTION
service = run_path(str(HERE / 'receipts-browser.py'))['local_service']
fixture = run_path(str(HERE.parent / 'backend/prevention/submission.py'))
submit, shipping = fixture['submit'], fixture['SHIPPING']
rejected = dict(
    decision='process_change',
    rationale_vi='Phí thanh toán là điểm cần cải thiện cho các lô giao hàng.',
    plan_vi=dict(cause_code='SHIPPING_OMITTED', title='Đổi biểu phí thanh toán',
                 current_title='Chi phí xử lý thanh toán qua OnePay làm giảm tiền về',
                 current='Cửa hàng đang trả phí cho giao dịch thanh toán thẻ.',
                 current_effect='Phí thẻ làm tăng chi phí xử lý giao dịch.',
                 comparison='Phí xử lý có thể thấp hơn hiện nay nếu có chiết khấu.',
                 tradeoff='Có thể phát sinh thêm thời gian đàm phán.',
                 owner='Đàm phán lại phí thanh toán thẻ với đối tác.',
                 impact='Cắt giảm chi phí thanh toán thẻ.',
                 measure='So chi phí thẻ giữa hai kỳ.',
                 accountant='Đọc biểu phí thẻ của kỳ trước.'))


def check_heading(card, plan, expected, orders):
    title = card.locator('[data-plan-current] h3')
    expect(title).to_be_visible()
    assert title.text_content() == plan['current_title']
    assert not any(char.isdigit() for char in title.text_content())
    assert title.evaluate('(el) => el.scrollWidth <= el.clientWidth + 1')
    evidence = card.locator('[data-plan-current] h3 + [data-plan-evidence]')
    expect(evidence).to_be_visible()
    expect(evidence).to_contain_text(f'{expected} ở {orders} đơn')
    expect(evidence.locator('.rb-sum')).to_have_text(expected)
    assert evidence.locator('.rb-sum').evaluate('(el) => el.getClientRects().length === 1')
    assert evidence.evaluate('(el) => el.scrollWidth <= el.clientWidth + 1')
    current = card.locator('[data-plan-current]').inner_text()
    assert current.count(expected) == current.count(orders+' đơn') == 1
    expect(card.locator('.rb-benefits > b')).to_have_text('Lợi ích')
    expect(card.locator('.rb-tradeoff > b')).to_have_text('Rủi ro')
    for field in ('impact', 'comparison', 'tradeoff'):
        detail = card.locator(f'[data-plan-{field}]')
        assert detail.text_content() == plan[field]
        assert detail.evaluate('(el) => el.scrollWidth <= el.clientWidth + 1 && el.scrollHeight <= el.clientHeight + 1')
    if expected.replace('₫', 'đ') in plan['impact']:
        expect(card.locator('[data-plan-impact] .rb-sum')).to_have_text(expected.replace('₫', 'đ'))
    expect(card.locator('.rb-facts')).to_contain_text('Doanh thu nhóm')


def check(browser, outcome):
    block = outcome == 'blocked'
    retry = outcome != 'approved'
    with ExitStack() as stack:
        api, url = service(stack, mid=MID)
        base = url.split('?')[0]
        submissions = [fixture['KEEP'], *([rejected] if retry else []), rejected if block else shipping]
        model = ScriptedLLM({'prevention': [submit(**reply) for reply in submissions]})
        reviews = []

        def score(data, questions):
            if 'cause_fit' in questions:
                reviews.append(json.loads(data)['narrative']['plan_vi']['title'])
                if reviews[-1] == rejected['plan_vi']['title']:
                    return {name: 1.0 if name == 'cause_fit' else 0.01 for name in questions}
            return dict.fromkeys(questions, 0.01)

        with patch.object(gemini_decision, 'score_checks', score):
            recommend(api.workflow.store, *api.binding(MID), model)
        assert len(model.calls) == len(submissions)
        assert reviews == list(dict.fromkeys(reply['plan_vi']['title'] for reply in submissions[1:]))
        assert all(call['tools'][0]['function']['name'] == 'submit_improvement' for call in model.calls)
        if retry:
            revised = json.loads(model.calls[-1]['messages'][-1]['content'])
            assert revised['channel'] == 'WEB'
            assert revised['revision']['decision'] == 'process_change'
            assert revised['revision']['issues'][0]['code'] == 'cause_fit'
            assert revised['revision']['previous']['plan_vi']['title'] == rejected['plan_vi']['title']
        errors = []

        def login(account):
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            stack.callback(page.close)
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.set_default_timeout(10000)
            assert page.request.post(base+'api/session', data={'account_id': account}).ok
            return page

        owner, clerk = login('ACC-LEHA'), login('ACC-MAI')
        endpoint = base + 'api/merchants/' + MID + '/recommendations'
        raw = clerk.request.get(endpoint).json()['recommendations']
        public = owner.request.get(endpoint+'?view=owner').json()['items']
        web, row = (next(r for r in rows if r['channel'] == 'WEB') for rows in (public, raw))
        assert row['trace']['decision_review']['verdict'] == ('block' if block else 'pass')
        assert row['trace']['revisions'] == int(retry)
        assert rejected['plan_vi']['title'] not in json.dumps([row,web],ensure_ascii=False)
        if retry:
            assert row['trace']['attempts'][0]['verdict'] == 'block'
            assert row['trace']['attempts'][0]['issues'] == ['cause_fit']
        if block:
            assert row['trace']['stop_reason'] == 'repeated_submission'
        assert web['process_trial']['amount_vnd'] == 70000
        assert web['process_trial']['events'] == web['process_trial']['affected'] == 2
        assert web['process_trial']['total'] == 8
        plan = shipping['plan_vi']
        for item in (web, row):
            if block:
                assert item['source'] == 'fallback' and item['decision'] is None and not item['verified_plan']
            else:
                assert item['source'] == 'ai' and item['decision'] == 'process_change'
                for field in FIELDS:
                    assert item['verified_plan'][field] == plan[field]
        if not block:
            assert row['verified_plan']['accountant'] == plan['accountant']
            assert 'accountant' not in web['verified_plan']

        owner.goto(base + '?shop=' + MID + '#owner-prevention')
        overview = owner.locator('#oo-base .oc-opportunity')
        heading = '70.000 ₫ ở 2/8 đơn' if block else plan['current_title']
        expect(overview).to_contain_text(heading)
        overview.locator('.oc-plan-link').click()
        detail = owner.locator('#oc-plan')
        expect(detail).to_contain_text(heading)
        clerk.goto(base + '?shop=' + MID + '#improvements')
        channels = clerk.locator('#ip-channels')
        expect(channels).to_contain_text('OnePay')
        for page, target in [(owner, detail), (clerk, channels)]:
            for width in (1366, 390, 320):
                page.set_viewport_size({'width': width, 'height': 900})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
                if not block:
                    card = target.locator('[data-verified-plan]')
                    check_heading(card, plan, '70.000 ₫', '2/8')
                    left = card.locator('.rb-main').bounding_box()
                    right = card.locator('.rb-improve').bounding_box()
                    benefits = card.locator('.rb-benefits').bounding_box()
                    cost = card.locator('.rb-tradeoff').bounding_box()
                    for first, second in ((left, right), (benefits, cost)):
                        if width == 1366:
                            assert second['x'] >= first['x'] + first['width'] - 1
                        else:
                            assert second['y'] >= first['y'] + first['height'] - 1
            page.reload()
            expect(target).to_contain_text('OnePay')
        owner.locator('.oo-back').click()
        expect(overview).to_contain_text(heading)

        def compare(target, accountant=False):
            for field in (*FIELDS,'accountant'):
                expect(target).not_to_contain_text(rejected['plan_vi'][field])
            expect(target).not_to_contain_text(rejected['rationale_vi'])
            if block:
                expect(target.locator('[data-verified-plan]')).to_have_count(0)
                expect(target).to_contain_text('Chưa có đề xuất đã duyệt')
                for field in (*FIELDS,'accountant'):
                    expect(target).not_to_contain_text(plan[field])
                return
            expect(target.locator('[data-verified-plan]')).to_have_count(1)
            card = target.locator('[data-verified-plan]')
            expect(card).to_have_attribute('data-plan-partner', 'ONEPAY')
            expect(card).to_have_attribute('data-plan-code', plan['cause_code'])
            check_heading(card, plan, '70.000 ₫', '2/8')
            expect(card.locator('.rb-main')).to_contain_text('Toàn kênh')
            for field in CURRENT:
                expect(card.locator('[data-plan-current]')).to_contain_text(plan[field])
            for field in SOLUTION:
                expect(card.locator('.rb-improve')).to_contain_text(plan[field])
            expect(card.locator('[data-plan-vpbank]')).to_have_count(0)
            if accountant:
                expect(target.locator('[data-verified-plan]')).to_contain_text(plan['accountant'])
            else:
                expect(target).not_to_contain_text(plan['accountant'])

        compare(owner.locator('#oo-base'))
        compare(channels, accountant=True)
        overview.locator('.oc-plan-link').click()
        compare(detail)
        expect(detail.locator('.oc-drivers .oc-gate')).to_have_count(0 if block else 1)
        if not block:
            expect(detail.locator('.oc-gate')).to_contain_text('Improve and Prevent Quality Gate')
        expect(detail.locator('.oc-opportunity')).not_to_contain_text('Quality Gate')
        detail.locator('[data-section=decision] > summary').click()
        expect(detail.locator('#ow-strategy select')).to_have_value('' if block else 'process_change')
        if block:
            expect(detail.locator('#oc-trial [data-copy-request]')).to_have_count(0)
        else:
            note = detail.locator('#oc-trial [data-copy-request]').get_attribute('data-copy-request')
            assert all(plan[key] in note for key in FIELDS)
            assert '70.000 ₫ ở 2/8 đơn' in note
            assert rejected['plan_vi']['title'] not in note
            detail.locator('#ow-strategy select').select_option('keep')
            expect(detail.locator('#oc-trial')).not_to_contain_text(plan['title'])
        assert not errors, errors
        assert len(model.calls) == len(submissions)
        print('PASS scripted prevention', outcome, flush=True)


def check_separate_issues(browser):
    """Only the wallet issue gets the C12-verified QR alternative, neither is a fee-saving switch."""
    mid = 'MCH-037'

    def ask(partner, *topics):
        questions = [dict(topic=topic, partner=partner, question='Điều kiện nào áp dụng cho nhóm đơn này?')
                     for topic in ('agreement_conditions', *topics)]
        questions.append(dict(topic='bank_capability', partner='VPBANK', question='Dịch vụ hỗ trợ đối soát ra sao?'))
        return dict(tool_calls=[dict(id='consult', type='function', function=dict(
            name='ask_policy', arguments=json.dumps(dict(questions=questions))))])

    with ExitStack() as stack:
        api, url = service(stack, mid=mid)
        base = url.split('?')[0]
        store, binding = api.workflow.store, api.binding(mid)
        refund = dict(
            cause_code='REFUND_NOT_SYNCED', current_title='Khách đã nhận tiền hoàn nhưng doanh thu VietQR vẫn bị tính dư',
            current='Các lô hoàn tiền VietQR chưa cập nhật đủ trên sổ.',
            current_effect='Doanh thu trên sổ có thể bị ghi cao.',
            title='So lịch sử hoàn tiền trước khi khóa sổ', owner='Ghép giao dịch hoàn với mã đơn VietQR.',
            impact='Tránh ghi dư doanh thu như khoản hoàn 278.000 đ trong kỳ.',
            comparison='Ghi nhận khoản hoàn làm rõ doanh thu thực, không tạo thêm tiền về.',
            tradeoff='Ghi trùng khoản hoàn sẽ làm hụt doanh thu trên sổ.', measure='So tỷ lệ đơn hoàn còn lệch giữa hai kỳ.')
        wallet = dict(
            cause_code='FEE_NOT_ACCRUED', current_title='Sổ chưa ghi đủ phí thanh toán ví ZaloPay',
            current='Phí thanh toán ví chưa được hạch toán đủ theo bảng kê.',
            current_effect='Chi phí báo cáo thấp hơn chi phí thực tế.',
            title='Rà phí ví theo từng giao dịch', owner='Đối chiếu phí ví ZaloPay với chứng từ trước khi chốt.',
            impact='Tránh bỏ sót 3.684 đ chi phí như kỳ này.', comparison='Lợi nhuận phản ánh đủ phí, tiền thực thu không đổi.',
            tradeoff='Ghi phí trùng làm giảm lợi nhuận trên sổ.', measure='So tỷ lệ giao dịch thiếu phí giữa hai kỳ.',
            vpbank='Với đơn QR mới, VPBank MerchantQR giúp theo dõi giao dịch. Cần xác minh dữ liệu phí trước khi thử.')
        model = ScriptedLLM({'prevention_policy': [ask('VIETQR'), ask('ZALOPAY', 'processing_fee')],
                             'prevention': [submit(decision='process_change', rationale_vi=p['current'], plan_vi=p)
                                            for p in (refund, wallet)]})
        with patch.object(gemini_decision, 'score_checks', lambda data, q: dict.fromkeys(q, 0.01)):
            recommend(store, *binding, model, ask_policy=policy_reader(*binding))
        assert [c['agent'] for c in model.calls] == ['prevention_policy', 'prevention'] * 2
        for account, route, container in [('ACC-LEHA', 'owner-prevention', '#oo-base'),
                                           ('ACC-MAI', 'improvements', '#ip-channels')]:
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            stack.callback(page.close)
            assert page.request.post(base+'api/session', data={'account_id': account}).ok
            owner = account == 'ACC-LEHA'
            endpoint = f'{base}api/merchants/{mid}/recommendations' + ('?view=owner' if owner else '')
            row, = page.request.get(endpoint).json()['items' if owner else 'recommendations']
            issues = {p['verified_plan']['partner']: p['verified_plan'] for p in row['issue_plans']}
            assert set(issues) == {'VIETQR', 'ZALOPAY'}
            ref = issues['ZALOPAY']['vpbank_reference']
            assert ref['product'] == 'MerchantQR' and ref['fit'] == 'different_payment_flow'
            assert ref['source'].startswith('https://www.vpbank.com.vn/')
            page.goto(f'{base}?shop={mid}#{route}')
            for root in ([container, '#oc-plan'] if owner else [container]):
                cards = page.locator(root+' [data-verified-plan]')
                expect(cards).to_have_count(2)
                for partner, plan, total, orders in [('VIETQR', refund, '278.000 ₫', '2/9'),
                                                       ('ZALOPAY', wallet, '3.684 ₫', '2/5')]:
                    card = page.locator(f'{root} [data-plan-partner="{partner}"]')
                    expect(card).to_have_count(1)
                    check_heading(card, plan, total, orders)
                    expect(card.locator('[data-plan-evidence]')).to_contain_text('Lệch sổ')
                    for name in FIELDS:
                        assert issues[partner][name] == plan[name]
                        expect(card).to_contain_text(plan[name])
                    expect(card.locator('[data-plan-fees]')).to_have_count(0)
                    if partner == 'ZALOPAY':
                        expect(card.locator('[data-plan-vpbank] p')).to_have_text(plan['vpbank'])
                        link = card.locator('a[data-plan-vpbank-source]')
                        expect(link).to_be_visible()
                        expect(link).to_have_attribute('href', ref['source'])
                        expect(link).to_have_attribute('rel', 'noopener noreferrer')
                    else:
                        expect(card.locator('[data-plan-vpbank]')).to_have_count(0)
                if root == '#oo-base':
                    cards.last.locator('.oc-plan-link').click()
                if root == '#oc-plan':
                    expect(page.locator('#ow-strategy')).to_have_count(1)
                    expect(cards.first).to_have_attribute('data-plan-partner', 'ZALOPAY')
                    page.reload()
                    expect(cards.first).to_have_attribute('data-plan-partner', 'ZALOPAY')
                    expect(cards).to_have_count(2)
        print('PASS scripted prevention, multiple issues in one channel', flush=True)


def check_long_title(browser):
    mid = 'MCH-033'
    plan = dict(
        cause_code='COD_NOT_REMITTED',
        current_title='GHTK đã thu hộ nhưng chưa chuyển đủ tiền về cho cửa hàng sau hạn thanh toán',
        current='GHTK đã thu hộ nhưng tiền chưa về đủ sau hạn chuyển theo vận đơn.',
        current_effect='Cửa hàng chưa nhận đủ tiền bán hàng.',
        title='Đối chiếu tiền thu hộ theo hạn từng vận đơn',
        owner='Thử theo dõi các vận đơn đến hạn với hãng và so sánh lịch chuyển tiền của hãng khác.',
        impact='Phát hiện các khoản chuyển chậm sớm hơn.',
        comparison='Theo hạn từng vận đơn giúp nhận ra dòng thiếu khi tổng tiền cả đợt khó đối chiếu.',
        tradeoff='Cần thời gian theo dõi bảng kê thu hộ.',
        emphasis=[dict(field='current_title', text='chưa chuyển đủ tiền', style='risk'),
                  dict(field='title', text='thu hộ', style='highlight'),
                  dict(field='owner', text='theo dõi các vận đơn', style='strong'),
                  dict(field='tradeoff', text='Cần thời gian', style='note')],
        measure='So tỷ lệ vận đơn được chuyển đủ tiền đúng hạn giữa hai kỳ.')
    with ExitStack() as stack:
        api, url = service(stack, mid=mid)
        base = url.split('?')[0]
        inputs = [submit(**fixture['KEEP']) for _ in range(3)]
        inputs.append(submit(decision='process_change', rationale_vi=plan['current'], plan_vi=plan))
        model = ScriptedLLM({'prevention': inputs})
        with patch.object(gemini_decision, 'score_checks', lambda data, q: dict.fromkeys(q, 0.01)):
            rows = recommend(api.workflow.store, *api.binding(mid), model)
        web = next(r for r in rows if r['channel'] == 'WEB')
        assert web['decision'] == 'process_change', web['trace'].get('stop_reason')
        assert web['process_trial']['amount_vnd'] == 1259485
        for account, route, root in [('ACC-LEHA', 'owner-prevention', '#oo-base'),
                                      ('ACC-MAI', 'improvements', '#ip-channels')]:
            page = browser.new_page(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce')
            stack.callback(page.close)
            assert page.request.post(base+'api/session', data={'account_id': account}).ok
            page.goto(f'{base}?shop={mid}#{route}')
            card = page.locator(root+' [data-plan-partner="GHTK"]')
            expect(card).to_be_visible(timeout=15000)
            for mark in plan['emphasis']:
                styled = card.locator('.ai-'+mark['style'])
                expect(styled).to_have_count(1)
                assert styled.text_content() == mark['text']
                expect(card).to_contain_text(plan[mark['field']])
            expect(card.locator('.ai-note')).to_have_css('font-style','italic')
            assert card.locator('.ai-risk').evaluate('(el) => getComputedStyle(el).color !== getComputedStyle(el.parentNode).color')
            for width in (1366, 390, 320):
                page.set_viewport_size({'width': width, 'height': 900})
                check_heading(card, plan, '1.259.485 ₫', '2/3')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                if out := os.getenv('FINORA_TEST_SCREENS'):
                    card.locator('.rb-main').screenshot(path=Path(out) / f'cod-{route}-{width}.png',
                                                        animations='disabled')
            expect(card.locator('[data-plan-vpbank]')).to_have_count(0)
        print('PASS scripted prevention, long title and single-line currency', flush=True)


if __name__ == '__main__':
    with patch.dict(os.environ, FINORA_AI_MODE='cached', FINORA_DECISION2_MODE='enforce'), sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, channel=os.getenv('FINORA_BROWSER', 'msedge'))
        for outcome in ('approved','blocked','revised'):
            check(browser, outcome)
        check_separate_issues(browser)
        check_long_title(browser)
        browser.close()
