"""Real HTTP and database, disposable copies of one shop."""
import base64
import io

from test_case_flow import call
from test_refund_receipts import baseline, stack, MID, PARTIAL  # noqa: F401
from backend.api.server import FinoraApi

API = f'/api/merchants/{MID}/source-import/'
SAMPLE = 'Mã dòng sao kê;Mã cửa hàng;Ngày hạch toán;Số tiền;Mã tham chiếu\nBB-900;MCH-011;02/12/2026;60.000;INCOMING-A\n'


def item(csv=SAMPLE, source='bank_statement'):
    raw = csv.encode() if isinstance(csv,str) else csv
    return dict(source=source,data=base64.b64encode(raw).decode('ascii'))


def stage(stack, data, cutoff='2026-12-02', **options):
    status, result = call(stack.url, API+'inspect',{'file':data})
    assert status == 200 and not result.get('errors'), result
    head = stack.client.active_release(MID)
    body = dict(files=[dict(data,mapping=result['mapping'],**options)],cutoff=cutoff,release_id=head['release_id'])
    status, response = call(stack.url, API+'preview',body)
    assert status == 200, response
    assert stack.client.active_release(MID)==head
    return response,dict(body,confirm=True,preview_id=response.get('preview_id'))


def test_preview_commit_mapping_retry_reload_and_receipts(stack):
    result,body = stage(stack,item())
    assert result['can_apply'], result
    assert result['summary'][0]['counts']=={'add':1}
    assert call(stack.url,API+'apply',dict(body,confirm=False))[0] == 409
    assert call(stack.url,API+'apply',body,actor=None)[0]==401
    assert call(stack.url,API+'apply',body,actor='ACC-LEHA')[0]==409
    status,done=call(stack.url,API+'apply',body)
    assert status==200 and done['applied'],done
    assert call(stack.url,API+'apply',body)[1]['duplicate']
    assert call(stack.url,API+'inspect',dict(file=item()))[1]['saved']
    _,command=stack.preview(PARTIAL)
    assert stack.post('apply',command)[1]['applied']
    api=FinoraApi(stack.client,account_stores=((MID,'owner'),))
    api.sync()
    snap=api.binding(MID)[0].snapshot
    assert next(r for r in snap.records('bank_statement') if r.key=='BB-900').get('amount_vnd')==60000
    assert snap.snapshot_version==3


def test_wrong_shop_duplicate_invalid_date_conflict_and_no_silent_overwrite(stack):
    for text in (SAMPLE.replace(MID,'MCH-018'), SAMPLE.replace('02/12','03/12'), SAMPLE.replace('60.000','60.5'),
                 SAMPLE + SAMPLE.splitlines()[1].replace('60.000','70.000')):
        response,_ = stage(stack,item(text))
        assert response['errors'] and not response['can_apply']
    _,body=stage(stack,item(SAMPLE+SAMPLE.splitlines()[1]))
    assert call(stack.url,API+'apply',body)[1]['applied']
    changed=item(SAMPLE.replace('60.000','61.000'))
    result,_=stage(stack,changed)
    assert result['errors']
    result,command=stage(stack,changed,correction=True)
    assert result['summary'][0]['changes'][0]['amounts']['amount_vnd']==['60000','61000']
    assert call(stack.url,API+'apply',command)[1]['applied']


def test_xlsx_no_formula_and_no_promotion_of_missing_sources(stack):
    from openpyxl import Workbook
    workbook=Workbook()
    sheet=workbook.active
    for line in SAMPLE.splitlines():
        sheet.append(line.split(';'))
    out=io.BytesIO()
    workbook.save(out)
    result,_=stage(stack,item(out.getvalue()),'2026-12-03')
    assert result['can_apply'] and 'payments' in result['incomplete'],result
    sheet['D2']='=1+1'
    out=io.BytesIO()
    workbook.save(out)
    assert call(stack.url,API+'inspect',{'file':item(out.getvalue())})[1]['errors']


def test_period_extension_has_to_be_explicit_and_can_be_confirmed_later(stack):
    _, command = stage(stack, item(), '2026-12-03')
    assert call(stack.url, API+'apply', command)[1]['applied']
    result, command = stage(stack, item(), '2026-12-03', complete=True)
    assert result['can_apply'] and 'bank_statement' not in result['incomplete']
    assert result['summary'][0]['confirmed_until'] == '2026-12-03'
    assert call(stack.url, API+'apply', command)[1]['applied']
    assert stage(stack, item(), '2026-12-03', complete=True)[0]['duplicate']
    header = item(SAMPLE.splitlines()[0] + '\n')
    assert stage(stack, header, '2026-12-04', complete=True)[0]['errors']
    answer, command = stage(stack, header, '2026-12-04', complete=True, empty_period=True)
    assert answer['can_apply'] and not answer['errors']
    assert call(stack.url, API+'apply', command)[1]['applied']
    view = call(stack.url, '/api/owner/dashboard', actor='ACC-LEHA')[1]
    assert view['end'] == '2026-12-04'
    assert stack.api.binding(MID)[0].snapshot.coverage['bank_statement'].usable_window.end.isoformat() == view['end']


def test_split_bank_columns_and_ambiguous_shop_codes(stack):
    raw = 'Mã dòng sao kê;Mã cửa hàng;Ngày giao dịch;Ghi có;Ghi nợ\n'
    rows = 'IN-1;MCH-011;01/12/2026;45.000;0\nOUT-1;MCH-011;02/12/2026;;10.000\n'
    result, command = stage(stack, item(raw + rows))
    assert result['can_apply'] and call(stack.url, API+'apply', command)[1]['applied']
    amounts = {r.key: r.get('amount_vnd') for r in stack.api.binding(MID)[0].snapshot.records('bank_statement')}
    assert (amounts['IN-1'], amounts['OUT-1']) == (45000, -10000)
    for invalid in ['100;200', '0;0', '-10;0', ';', ';abc']:
        assert stage(stack, item(raw + 'NO;MCH-011;01/12/2026;' + invalid))[0]['errors']
    ambiguous = item(SAMPLE.replace('Mã cửa hàng', 'merchant_id;MÃ SHOP').replace(MID, 'MCH-018;MCH-018'))
    assert call(stack.url, API+'inspect', {'file': ambiguous})[1]['errors']
    malicious = dict(command, files=[dict(ambiguous, mapping={}, bind_shop=True)],
                     release_id=stack.client.active_release(MID)['release_id'])
    for operation in ['preview', 'apply']:
        assert call(stack.url, API + operation, malicious)[1]['errors']


def test_untrusted_suggestions_do_not_allow_unsupported_fields(monkeypatch):
    from backend.api.column_mapping import propose_columns
    from backend.agents.llm import OpenAICompatibleLLM
    from backend.governance import output_guard
    class Model:
        def complete(self, agent, messages, tools, **kw):
            assert 'buyer@example.com' not in str(messages)
            return {'content':'{"mapping":{"bank_ref":0,"unknown":2,"balance_after_vnd":1}}'}
    monkeypatch.setenv('FINORA_AI_MODE','live')
    monkeypatch.setattr(OpenAICompatibleLLM,'from_env',lambda: Model())
    monkeypatch.setattr(output_guard,'review_output',lambda *a,**k:{'verdict':'block'})
    assert propose_columns('bank_statement',['Số tham chiếu','buyer@example.com'],{}) == ({},'review')
