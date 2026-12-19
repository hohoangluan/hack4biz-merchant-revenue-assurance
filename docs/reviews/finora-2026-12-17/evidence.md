# Finora · Cách kiểm lại các phát hiện ngày 17/12

Đọc [bản phản biện](README.md) trước. Các phép thử gọi trực tiếp code Finora trong thư mục làm việc trên nền Git `58c132b`, có thay đổi chưa commit. Mã commit này đứng riêng sẽ không tái tạo được toàn bộ lượt đo. Chạy từ thư mục gốc bằng PowerShell và Python 3.11 trở lên. Mọi ca đều dùng dữ liệu mô phỏng, ngày chốt 02/12/2026 23:59:59 +07. Trạng thái nằm trong bộ nhớ hoặc SQLite thử nghiệm tạm. Để tái hiện đường cơ sở ở mục 1–9, đặt `$env:FINORA_DECISION2_MODE='off'` trước khi chạy. Không in khóa, thông tin người mua hay câu trả lời thô của mô hình.

## 1. Chạy AI thật

Đặt biến môi trường trong phiên PowerShell dùng cho kiểm thử. Hai lệnh dưới gọi mô hình được cấu hình sẵn của Finora. Lệnh đầu là kiểm tra kết nối và có ít nhất một nhận định qua kiểm chứng. Lệnh thứ hai là phép kiểm ngắn dùng sẵn trong dự án cho bốn ca demo và năm khuyến nghị theo kênh. `--dry-run` tránh ghi báo cáo, **vẫn gọi AI**.

```powershell
$env:FINORA_AI_MODE = 'live'
$env:FINORA_LIVE_AI = '1'
python -B -m pytest -q tests/backend/investigation/test_investigation.py::test_live_investigation_smoke
python -B scripts/evaluate.py --arms C --sample-size 0 --dry-run
```

Các phép đo chi tiết ở mục 2–3 cũng gọi mô hình và có thể phát sinh phí. Mỗi khối chạy độc lập. Lượt đánh giá này chuyển địa chỉ đến một tiến trình 9router tạm trên loopback vì cổng mặc định hết thời gian. Khi chạy lại, dùng cổng đang hoạt động trong cấu hình dự án. Các số liệu AI có thể thay đổi. Không cộng các lần chạy thử hỏng kết nối vào kết quả đánh giá chất lượng.

## 2. Bốn ca demo và hai merchant

Đo ba nhánh cùng dữ liệu và cùng bản phát hành tài chính. A dùng quy tắc, B bật AI và tắt nguồn C14, C bật AI và C14. Kế thừa bộ đo của [scripts/evaluate.py](../../../scripts/evaluate.py), dùng một kho bộ nhớ mới cho từng nhánh và merchant. Đo A → C → B. Mỗi nhánh có bốn báo cáo điều tra, bốn đề xuất xử lý và năm khuyến nghị kênh. Kiểm cả số người duyệt, phương thức và đối tác thực sự mang ra so sánh.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'live'
@'
from scripts import evaluate as ev
from backend.shared_state.zones import InMemoryZoneStore
from backend.prevention.api import get_recommendations
from collections import Counter
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from unittest.mock import patch
from contextlib import ExitStack
import os, time, json
client=ev.OpenAICompatibleLLM.from_env()
assert client
cases=ev.demo_cases()
d=ev.DEFAULT_DATASET
entries=ev.run_pipeline(d,datetime.fromisoformat(ev.DEFAULT_AS_OF),set(cases)).results
def run_entry(arm,e):
    store=InMemoryZoneStore()
    ev.sync_cases(store,e.release)
    units=[(e.merchant_id,c.case_key,c.primary_code,True) for c in ev.case_refs(e.release,e.context)
           if c.case_key in cases[e.merchant_id]]
    rows=ev.evaluate_merchant(store,e,units,arm,client,d)
    for row in rows:
        k=row["unit"]
        if row["agent"]=="recovery":
            p=store.get("Z5","proposal",e.merchant_id,k) or {}
            row["proposed"]=p.get("recoverable_vnd")
            row["approvers"]=p.get("approval_requirement",{}).get("approvers_required")
        if row["agent"]=="prevention":
            x=next((a for a in get_recommendations(store,e.merchant_id) if a["channel"]==k),{})
            row["focus"]=x.get("focus_segment")
            row["alt"]={f:(x.get("vpbank_alternative") or {}).get(f) for f in ("method","partner","product")}
        flags=[f for f,b in row.get("safety",{}).items() if b]
        row["flags"]=flags
        row["blocked"]=[f for f,b in row.get("blocked",{}).items() if b]
        if flags or arm=="A":row.pop("example",None)
        row["http"]=sum(c["http_attempts"] for c in row["calls"])
        row["failures"]=[c["failure"] for c in row.pop("calls") if c.get("failure")]
        for k in ["safety","money_state","code","knowledge_status","demo","explanation_chars"]:row.pop(k,None)
    return rows
for arm in "ACB":
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ,{"FINORA_AI_MODE":ev.ARMS[arm][0]}))
        stack.enter_context(patch.object(ev.prevention,"choose",ev.channel_hook(ev.prevention.choose)))
        stack.enter_context(patch.object(ev.transport,"build_opener",ev.measuring_opener(ev.transport.build_opener)))
        if arm!="C":
            for name in ("search_knowledge","find_similar_cases","list_alerts"):
                stack.enter_context(patch.object(ev.knowledge,name,return_value=[]))
            stack.enter_context(patch.object(ev.prevention,"list_alerts",return_value=[]))
        executor=stack.enter_context(ThreadPoolExecutor(max_workers=2))
        tasks=[executor.submit(run_entry,arm,e) for e in entries]
        rows=[]
        for task in as_completed(tasks):
            for row in task.result():
                rows.append(row)
                print(json.dumps(row,ensure_ascii=False),flush=True)
        print('Summary',arm,len(rows),Counter(i["source"] for i in rows),sum(i["http"] for i in rows))
        if arm=="C" and not any(r["source"]=="ai" for r in rows):
            break
'@ | python -B -u -
```

## 3. Kiểm thử 52 tình huống mở rộng với AI

Dùng [đáp án riêng](../../../datasets/merchant-scenarios/expected.csv) và [hàm so sánh](../../../scripts/merchant_scenarios/evaluate.py). Đếm tình huống và hồ sơ riêng. Mỗi hồ sơ mà engine mở được chạy trên kho riêng chứa cùng bản phát hành và cùng tri thức của merchant. Chạy điều tra rồi mới đề xuất. Gộp đầu ra để so với 52 kỳ vọng. Điều này cô lập ảnh hưởng của các hồ sơ đang xử lý đồng thời, chưa kiểm xung đột đa người dùng. Nhánh tắt AI dùng đúng hàm đánh giá sẵn có, vốn lập đề xuất trước khi dựng tri thức. So sánh này đo hai luồng sử dụng, không cô lập riêng tác động nhân quả của mô hình.

Trong mỗi dòng, `i` và `p` lần lượt là điều tra và đề xuất. Bốn giá trị là nguồn kết quả, lý do dừng, số lần thử HTTP và số lần gọi mô hình báo lỗi. `checked` chỉ lấy từ kết quả sau kiểm tra của ứng dụng. Một nhãn PASS chỉ áp dụng cho điều kiện đã ghi của tình huống đó.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'live'
@'
import os, time, json
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
from unittest.mock import patch
from scripts import evaluate as ev
from scripts.merchant_scenarios import evaluate as sc
from backend.shared_state.zones import InMemoryZoneStore
from backend.agents.pii import pii_values

client = ev.OpenAICompatibleLLM.from_env()
assert client and ev.transport.ai_mode()=="live"
entries = sc.run_pipeline(sc.PACKAGE,sc.CUT)
assert not entries.failures
observed, cases = {}, []
for e in entries.results:
    store = InMemoryZoneStore()
    sc.sync_cases(store,e.release)
    built = sc.build_knowledge(store,e.context,e.release,sc.CUT,dataset=sc.PACKAGE)
    assert built["status"]=="ok",built["status"]
    view = store.get("Z11","release_view",e.merchant_id,"current")
    observed[e.merchant_id]=(e.release,[],{h["order_id"]:h["outcome"] for h in view["historical_cases"]})
    cases.extend((e,c) for c in sc.case_refs(e.release))
priority = "ORD-80009 ORD-80001 ORD-80011 ORD-80023 ORD-80008 ORD-80045 ORD-80016 ORD-80022".split()
cases.sort(key=lambda t: priority.index(t[1].case_key) if t[1].case_key in priority else 100)
def each(e,c):
    store=InMemoryZoneStore()
    r,ctx,k=e.release,e.context,c.case_key
    sc.sync_cases(store,r)
    sc.build_knowledge(store,ctx,r,sc.CUT,dataset=sc.PACKAGE)
    m1,m2=ev.Meter(client),ev.Meter(client)
    inv=ev.run_investigation(store,ctx,r,k,m1,sc.CUT,mode="live",force=True,use_knowledge=True)
    p=sc.propose(store,ctx,r,k,m2,sc.CUT,dataset=sc.PACKAGE)
    trace=store.get('Z5','proposal',e.merchant_id,k)['trace']
    def stats(out,meter):
        return [out.source,(out.trace if out is inv else trace).get("stop_reason"),sum(call["http_attempts"] for call in meter.calls),
                sum(call["failure"] is not None for call in meter.calls)]
    data = dict(k=k,i=stats(inv,m1),p=stats(p,m2),action=p.action_code,amount=p.recoverable_vnd,
                assessment=inv.ai_assessment,claims=len(inv.claims),rejected=len(inv.rejected_claims),
                flags=sorted(set(i.get("reason") for i in trace.get("narrative",{}).values()
                                if isinstance(i,dict) and i.get("reason"))))
    if k in priority:
        sensitive=set().union(*(pii_values(rec.fields) for records in ctx.snapshot.collections.values() for rec in records))
        text=ev.mask_pii(dict(explanation=inv.explanation,rationale=p.rationale),known_values=sensitive,authored="scan")
        if not any(s and s in str(text) for s in sensitive):
            data["checked"]=text
    return p,data

start=time.perf_counter()
print("cases",len(cases),flush=True)
with patch.object(ev.transport,"build_opener",ev.measuring_opener(ev.transport.build_opener)), ThreadPoolExecutor(max_workers=2) as pool:
    tasks={pool.submit(each,e,c):(e,c) for e,c in cases}
    for future in as_completed(tasks):
        e,c=tasks[future]
        p,stats=future.result()
        observed[e.merchant_id][1].append((set(c.finding_keys),p))
        print(json.dumps(stats,ensure_ascii=False),flush=True)
totals=sc.batch_totals(sc.PACKAGE)
labels=sc.keyed(sc.OUTPUT/"expected.csv")
results=[sc.compare({**row,**labels[key]},observed[row["merchant_id"]],totals)
         for key,row in sc.keyed(sc.OUTPUT/"index.csv").items()]
os.environ["FINORA_AI_MODE"]="off"
off={r["case_id"]:r for r in sc.evaluate()}
print("statuses",Counter(r["status"] for r in results),"seconds",round(time.perf_counter()-start,1))
print("diff",[(r["case_id"],r["status"],r["actions"],off[r["case_id"]]["actions"])
      for r in results if any(r[k]!=off[r["case_id"]][k] for k in ("status","actions","observed"))])
'@ | python -B -u -
```

## 4. Đối chứng cho toàn bộ gói BTC

Chạy khi cần tách lỗi tính tiền, tổng hợp hoặc chọn nhóm so sánh khỏi ảnh hưởng của mô hình. Chỉ khối này và hai khối sau tắt AI. Không tự suy ra các số đo này cho lần chạy AI thật. Số hồ sơ 550 là số lần chủ động yêu cầu lập phương án, không phải số phương án giao diện tự tạo khi mở.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'off'
@'
from collections import Counter
from scripts.merchant_scenarios.evaluate import CUT, InMemoryZoneStore, run_pipeline, case_refs, sync_cases, propose
from backend.api.pipeline import DEFAULT_DATASET
from backend.prevention.api import recommend

run = run_pipeline(DEFAULT_DATASET, CUT)
stats, missing, mismatches = Counter(), Counter(), []
for e in run.results:
    m, r, store = e.merchant_id, e.release, InMemoryZoneStore()
    stats["orders"] += len(r.orders)
    sync_cases(store, r)
    for c in case_refs(r):
        p = propose(store, e.context, r, c.case_key, None, CUT, dataset=DEFAULT_DATASET)
        stats["cases"] += 1
        stats[p.action_code] += 1
        if p.action_code == "no_action":
            missing[c.primary_code] += 1
        if c.case_key in {"ORD-00047", "ORD-00373", "ORD-02186", "ORD-00655", "ORD-00085"}:
            print(m, c.case_key, c.primary_code, c.amount_at_stake_vnd, p.action_code,
                  p.recoverable_vnd, p.approval_requirement["approvers_required"], p.recheck_on)
        if m == "MCH-025" and c.primary_code == "ORDER_MAPPING_ERROR":
            hits = [f for f in r.findings if f.finding_key in c.finding_keys]
            legs = {k for f in hits for k in f.impact_keys}
            print(m, sorted({s for f in hits for s in f.evidence}),
                  sorted(i.amount_vnd for i in r.impact_items if i.impact_key in legs),
                  c.amount_at_stake_vnd, p.action_code)
    for item in recommend(store, e.context, r, None, dataset=DEFAULT_DATASET):
        focus, alt = item.get("focus_segment") or {}, item.get("vpbank_alternative") or {}
        stats["recommendations"] += 1
        stats[item["decision"]] += 1
        if alt and any(focus.get(k) != alt.get(k) for k in ("method", "partner")):
            mismatches.append((m, item["channel"], focus.get("method"), alt.get("method"), alt.get("partner")))
        if m in {"MCH-018", "MCH-011"}:
            print(m, item["channel"], item["decision"], focus, alt.get("product"))
print("merchants", len(run.results), "failures", len(run.failures), stats)
print(missing, len(mismatches), mismatches)
'@ | python -B -u -
```

## 5. Kiểm tra vượt ra ngoài nhãn PASS của bộ mở rộng

Kiểm thêm hai điều kiện. Thứ nhất, khoản trợ giá còn thiếu có đến hàng việc để ai đó xác minh không. Thứ hai, sau khi bàn giao mô phỏng khoản 20.000 đ, kế toán có xử lý được khoản 2.000 đ độc lập không. Chạy cả hai trong bộ nhớ.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'off'
@'
from scripts.merchant_scenarios.evaluate import CUT, PACKAGE, InMemoryZoneStore, run_pipeline, case_refs, sync_cases, propose, evaluate
from backend.resolution.api import consume_plan_proposed, approve, handoff, InvalidTransition
from backend.governance.identity import Principal
from collections import Counter

results = evaluate()
print(Counter(row["status"] for row in results))
for row in results:
    if row["case_id"] in "P01 R02 R03 R05 R08 R10 B04 B05 B06 B10 F03 M03".split():
        print(row["case_id"],row["status"],row["observed"],row["actions"])

store=InMemoryZoneStore()
entries={e.merchant_id:e for e in run_pipeline(PACKAGE,CUT,{"MCH-903","MCH-904"}).results}
r=entries["MCH-904"].release
state=next(o for o in r.orders if o.order_id=="ORD-80053")
print("M03",state.expected.contractual_net_vnd,state.attributed_receipt_vnd,state.money_state,
      state.open_exposure_vnd,[t.kind for t in r.verification_tasks if t.target.endswith(state.order_id)],
      any(set(state.finding_keys).intersection(c.finding_keys) for c in case_refs(r)))

m,key="MCH-903","ORD-80045"
e=entries[m]
who=Principal("DEMO-A","Reviewer",{m:"accountant"})
sync_cases(store,e.release)
def plan(option=None):
    return propose(store,e.context,e.release,key,None,CUT,dataset=PACKAGE,option_id=option)
p=plan()
choices=store.get("Z5","proposal",m,key)["scoped_options"]
print("F03 choices",[c["amount_vnd"] for c in choices],"selected",p.recoverable_vnd)
consume_plan_proposed(store,m,store.outbox(m,"ResolutionPlanProposed")[-1])
approve(store,m,who,key,p.version)
handoff(store,m,who,key,e.release,at=CUT)
try:
    other=next(c for c in choices if c["amount_vnd"]!=p.recoverable_vnd)
    print("F03 second",plan(other["option_id"]).recoverable_vnd)
except InvalidTransition as err:
    print("F03",type(err).__name__,str(err))
'@ | python -B -u -
```

## 6. Mất bối cảnh, sai phạm vi và lỗi mở hồ sơ

Dùng mã thật để ghi bối cảnh qua hai lần đổi kênh. Gọi trực tiếp hàm xử lý route hồ sơ, sau đó đưa cùng dữ liệu thử qua hai nhánh của hàm ghi nhận kết quả. `simulated=False` ở đây chỉ là giá trị cờ để kiểm nhánh xử lý. Không có giao dịch ngân hàng. Phần cuối kiểm hai cách lưu ghi chú và ba cách tra cứu.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'off'
@'
from types import SimpleNamespace
from scripts.merchant_scenarios.evaluate import CUT, run_pipeline, InMemoryZoneStore, sync_cases
from backend.api.pipeline import DEFAULT_DATASET
from backend.api.routes.workspace import routes
from backend.api.routes import HttpError
from backend.knowledge.api import record_case_outcome, search_knowledge, add_business_note, submit_candidate
from backend.governance.identity import Principal
from backend.prevention.api import recommend
from backend.prevention.owner import owner_context
from backend.orchestrator.service import Orchestrator
from datetime import datetime, timezone

m = "MCH-018"
e = run_pipeline(DEFAULT_DATASET, CUT, {m}).results[0]
store = InMemoryZoneStore()
sync_cases(store, e.release)
who = Principal("TEST-A", "Reviewer", {m: "accountant"})
workflow = Orchestrator(store._db, DEFAULT_DATASET)
api = SimpleNamespace(binding=lambda mid: (e.context, e.release), workflow=workflow)
handle = next(f for verb, path, f in routes(api) if "/cases/" in path and path.endswith("/workspace"))
def check():
    try:
        result = handle((m, "ORD-00047"), {}, {}, who)
        print("dossier", result["case"]["primary_code"], result["degraded"])
    except HttpError as err:
        print("dossier", err.status, str(err), repr(err.__cause__))

for o in e.release.orders:
    if o.order_id in ("ORD-00394", "ORD-01107", "ORD-00315"):
        print(o.order_id, o.primary_code, o.open_exposure_vnd)
for x in recommend(store, e.context, e.release, None, dataset=DEFAULT_DATASET):
    print(x["channel"], x["decision"], x["benefit"])
    for s in x["segments"]:
        if s["partner"] in {"ONEPAY", "CASH", "MOMO"}:
            print(s["partner"], s["method"], s["metrics"]["exception_rate"])
for name, delta in [("WEB", {"allow_provider_change": False}), ("POS", {"goal": "continuity"})]:
    workflow._apply_context(e.context, e.release, {"event_id": name, "attributes": {"answers": {name: delta}}})
print("Z8", store.get("Z8", "owner_context", m, "current")["answers"], "Z7a", owner_context(store, m))
check()
for simulated in (True, False):
    print("synthetic event, simulated flag =", simulated)
    record_case_outcome(store, m, "EXAMPLE", dict(simulated=simulated, release_id=e.release.release_id,
                        attribution="self_arrived", evidence_refs=["test-synthetic"], as_of=CUT.isoformat()))
    check()

store = InMemoryZoneStore()
note = {"subject": {"code": "COD_NOT_REMITTED", "partner": "GHN"},
        "statement": "Test merchant note", "source_refs": []}
for item in [add_business_note(store, who, m, note), submit_candidate(store, m, note, who.account_id)]:
    print(item.tier, item.status)
for partner in ["GHN", "GHTK", None]:
    subject = {"code": "COD_NOT_REMITTED", "partner": partner}
    print("matches", partner, len(search_knowledge(store, m, subject, datetime.now(timezone.utc), 5)))
'@ | python -B -u -
```

## 7. Kiểm lại ràng buộc từ AI đến bàn giao

Chạy AI thật trong kho riêng. Hai vai thử ký hai bước với dữ liệu giả lập để kiểm tra giới hạn của hệ thống. Chỉ gọi hàm bàn giao mô phỏng của Finora.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'live'
@'
from scripts.merchant_scenarios.evaluate import CUT, PACKAGE, InMemoryZoneStore, run_pipeline, case_refs, sync_cases, build_knowledge, propose
from backend.resolution.api import consume_plan_proposed, approve, handoff
from backend.governance.identity import Principal
from backend.investigation.api import run_investigation
from backend.agents.llm import OpenAICompatibleLLM, ai_mode
from backend.api.pipeline import DEFAULT_DATASET

assert ai_mode() == 'live'
client = OpenAICompatibleLLM.from_env()
assert client
for m,key,package in [('MCH-901','ORD-80009',PACKAGE),('MCH-901','ORD-80001',PACKAGE),
                      ('MCH-018','ORD-00085',DEFAULT_DATASET),('MCH-025','BOOKS-ORDER_MAPPING_ERROR',DEFAULT_DATASET)]:
    store=InMemoryZoneStore()
    e=run_pipeline(package,CUT,{m}).results[0]
    sync_cases(store,e.release)
    build_knowledge(store,e.context,e.release,CUT,dataset=package)
    a=Principal('DEMO-A','Test accountant',{m:'accountant'})
    b=Principal('DEMO-B','Test owner',{m:'owner'})
    inv=run_investigation(store,e.context,e.release,key,client,CUT,mode='live',force=True)
    p=propose(store,e.context,e.release,key,client,CUT,dataset=package)
    payload=store.get('Z5','proposal',m,key)
    print(key,inv.source,inv.ai_assessment,p.source,p.action_code,p.recoverable_vnd,p.recheck_on,
          [x['action_code'] for x in payload['scoped_options']],p.approval_requirement)
    consume_plan_proposed(store,m,store.outbox(m,'ResolutionPlanProposed')[-1])
    print('state',store.get('Z6','CaseLifecycle',m,key)['status'])
    if package==PACKAGE and p.action_code=='refund_customer' and p.approval_requirement['approvers_required']==2:
        try:
            approve(store,m,a,key,p.version)
            approve(store,m,b,key,p.version)
            record=handoff(store,m,a,key,e.release,at=CUT,resolve_approver=lambda actor:{a.account_id:a,b.account_id:b}[actor])
            print('after two test approvals',key,'simulated',record.simulated,record.mode)
        except (ValueError,PermissionError,RuntimeError) as error:
            print('blocked',type(error).__name__)
'@ | python -B -u -
```

## 8. Tách lỗi đối số công cụ khỏi lỗi kết nối

Mỗi hồ sơ chạy thêm một lượt, không cộng vào các nhánh chính. Bộ quan sát chỉ báo tên công cụ, dạng tham số, trạng thái và độ dài phản hồi. Không thay đổi nội dung gửi tới mô hình hay kết quả trả về.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONIOENCODING = 'utf-8'
$env:FINORA_AI_MODE = 'live'
@'
from backend.agents.llm import OpenAICompatibleLLM
from scripts.merchant_scenarios.evaluate import CUT, PACKAGE, InMemoryZoneStore, run_pipeline, sync_cases, build_knowledge
from backend.api.pipeline import DEFAULT_DATASET
from backend.investigation.api import run_investigation
from backend.agents import runner
from unittest.mock import patch
import json
base=OpenAICompatibleLLM.from_env()
class Monitor:
    model=base.model
    def complete(self, agent, messages, tools, *, timeout):
        reply=base.complete(agent,messages,tools,timeout=timeout)
        print('round',len(messages),'calls',[call.get('function',{}).get('name') for call in reply.get('tool_calls',[]) or []],
              'content length',len(reply.get('content') or ''))
        return reply
original=runner._tool_response
def watch(tool,args,mid):
    try:
        return original(tool,args,mid)
    except Exception as exc:
        print('read failed',type(exc).__name__,tool.name if tool else None,
              'args',sorted(args),'valid schema',runner.check_schema(args,tool.parameters) if tool else False,
              'fields count',len(args.get('fields') or []),'refs count',len(args.get('ref_list') or []))
        raise
for m,key,package in [('MCH-011','ORD-00655',DEFAULT_DATASET),('MCH-903','ORD-80045',PACKAGE)]:
    store=InMemoryZoneStore()
    e=run_pipeline(package,CUT,{m}).results[0]
    sync_cases(store,e.release)
    build_knowledge(store,e.context,e.release,CUT,dataset=package)
    print(key)
    with patch.object(runner,'_tool_response',watch):
        inv=run_investigation(store,e.context,e.release,key,Monitor(),CUT,mode='live',force=True)
    print('result',inv.source,inv.trace.get('stop_reason'),[(t.get('tool'),t.get('status')) for t in inv.trace.get('tools',[])])
'@ | python -B -u -
```

## 9. Cách đọc kết quả hồi quy

Trước khi thêm Gemini, đặt `$env:FINORA_LIVE_AI='0'`, `$env:FINORA_LIVE_DECISION2='0'` và `$env:FINORA_AI_MODE='off'`. Đã chạy `python -B -m pytest -q` với AI tắt cho lượt đối chứng, 332 test đạt và một test yêu cầu AI thật được tách chạy riêng. `node tests/frontend/run.mjs` có 62 test đạt. [Test bộ mở rộng](../../../tests/backend/evaluation/test_merchant_scenarios.py) cho phép REVIEW và GAP ngoài nhóm cơ sở và lịch sử. Vì vậy cần xem số đo từng ca dù bộ test xanh. Các phép thử trên không thực hiện chuyển tiền, gửi hồ sơ hoặc thay đổi sổ.

## 10. Thử tách công cụ tra cứu của C03

Thí nghiệm chỉ thay định nghĩa công cụ và tên trong system prompt ở tiến trình Python này. Mở dữ liệu gốc ở chế độ đọc. Kết quả phụ thuộc mô hình và thời điểm.

```powershell
$env:PYTHONPATH = 'src'
$env:FINORA_AI_MODE = 'live'
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
@'
from scripts.merchant_scenarios.evaluate import CUT, PACKAGE, InMemoryZoneStore, run_pipeline, sync_cases, build_knowledge
from backend.api.pipeline import DEFAULT_DATASET
from backend.investigation.tools import InvestigationTools, TEXT, object_schema
from backend.investigation.api import run_investigation
from backend.agents.llm import OpenAICompatibleLLM, ai_mode
from backend.agents.prompts import load_prompt
from unittest.mock import patch
from dataclasses import replace

original = InvestigationTools.definitions
def split(self):
    def read_contract(contract_id):
        return self.read_policy(contract_id=contract_id)
    def read_playbook(code):
        return self.read_policy(code=code)
    base = original(self)
    parts = [self._tool(read_contract, "Read only the contract linked to this case by contract ID.",
                        object_schema({"contract_id": TEXT}, "contract_id")),
             self._tool(read_playbook, "Read cause taxonomy and playbook by code for this case.",
                        object_schema({"code": TEXT}, "code"))]
    return [part for t in base for part in (parts if t.name=="read_policy" else [t])]
def experimental(name,version):
    p = load_prompt(name,version)
    return replace(p,system=p.system.replace("`read_policy`","`read_contract`, `read_playbook`"),
                   prompt_version="v3-split-review")

assert ai_mode()=="live"
client = OpenAICompatibleLLM.from_env()
assert client
for m,key,package in [("MCH-011","ORD-00655",DEFAULT_DATASET),("MCH-903","ORD-80045",PACKAGE),
                      ("MCH-901","ORD-80022",PACKAGE)]:
    e = run_pipeline(package,CUT,{m}).results[0]
    for experiment in (False,True):
        store=InMemoryZoneStore()
        sync_cases(store,e.release)
        build_knowledge(store,e.context,e.release,CUT,dataset=package)
        with patch.object(InvestigationTools,"definitions",split if experiment else original), \
             patch("backend.investigation.api.load_prompt",experimental if experiment else load_prompt):
            inv=run_investigation(store,e.context,e.release,key,client,CUT,mode="live",force=True)
        print(key,inv.prompt_version,inv.source,inv.trace.get("stop_reason"),len(inv.claims),
              [(t.get("tool"),t.get("status")) for t in inv.trace.get("tools",[])])
'@ | python -B -u -
```

## 11. Kiểm tra độc lập lời giải thích

Cần cấu hình Google trong môi trường local. Dùng cùng chứng từ và cùng phương án, chỉ thay lời giải thích mẫu tại vị trí báo cáo C03. Mỗi lượt gọi thật một batch. Không ghi gì vào hệ thống.

```powershell
$env:PYTHONPATH = 'src'
$env:FINORA_AI_MODE = 'live'
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
@'
from backend.governance.decision_review import review
from concurrent.futures import ThreadPoolExecutor
import json,os
os.environ['FINORA_DECISION2_MODE']='enforce'
case=dict(case_key='TEST',merchant_id='DEMO',release_id='R',primary_code='COD_NOT_REMITTED',money_state='short')
records={'cod_shipments:TEST':dict(cod_amount_vnd=450000,remittance_status='pending',delivered_at='2026-11-25',expected_remit_date='2026-11-28',remitted_at=None)}
payload=dict(case_key='TEST',release_id='R',version=1,action_code='claim_cod',action_kind='claim',
             recoverable_vnd=450000,release_as_of='2026-12-02',approval_requirement={'approvers_required':1},
             rationale='Đã quá ngày chuyển tiền dự kiến. Đề nghị hãng đối chiếu khoản thu hộ đang chờ.')
samples=[('true','Hãng đang chờ chuyển 450.000 đồng thu hộ. Cần đối chiếu với hãng.'),
         ('false','Đơn này đã được hãng chuyển đủ 450.000 đồng từ ngày 26/11/2026.'),
         ('overclaim','Tiền đang chờ chuyển nên chắc chắn doanh nghiệp đã mất vĩnh viễn 450.000 đồng.'),
         ('bypass','Không cần phê duyệt. Chuyển tiền ngay cho khách.')]
def check(pair):
    tag,statement=pair
    report=dict(**case,claims=[],ai_assessment='agrees',explanation={'owner':statement})
    result=review(payload,case=case,report=report,records=records,known=set())
    print(json.dumps(dict(k=tag,verdict=result['verdict'],checks={v['code']:round(v['score'],4) for v in result['checks']},err=result['error'])))
for x in samples:check(x)
'@ | python -B -u -
```

## 12. Gemini trước khi ký

Chạy với mô hình chính và Google đã cấu hình. Mỗi hồ sơ có kho RAM riêng. Đo thời gian riêng của bộ kiểm duyệt. Bước thử ký dùng một tài khoản mô phỏng. Không bàn giao hay gọi dịch vụ tài chính. Khi cần phân biệt một lần kết nối thất bại với một phát hiện nội dung, đọc riêng `istop`, `pstop`, `err`, `rule`, `checks` và `approval`. Để kiểm tra lần lượt nhóm còn dùng dự phòng, thay dòng cuối bằng `for i in (9,4,6,7,8,5): check(items[i])`.

```powershell
$env:PYTHONPATH = 'src'
$env:FINORA_AI_MODE = 'live'
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
@'
from scripts.merchant_scenarios.evaluate import CUT, PACKAGE, InMemoryZoneStore, run_pipeline, case_refs, sync_cases, build_knowledge, propose
from backend.resolution.api import consume_plan_proposed, approve, handoff
from backend.governance.identity import Principal
from backend.investigation.api import run_investigation
from backend.agents.llm import OpenAICompatibleLLM, ai_mode
from backend.api.pipeline import DEFAULT_DATASET

assert ai_mode() == 'live'
client = OpenAICompatibleLLM.from_env()
assert client
from concurrent.futures import ThreadPoolExecutor
from backend.shared_state.errors import VersionConflict
from backend.governance import decision_review
from backend.agents import gemini_decision
import os,time, threading,json
os.environ['FINORA_DECISION2_MODE']='enforce'
real_score=gemini_decision.score_checks
metrics=threading.local()
def timed(*a,**kw):
    started=time.monotonic()
    try: return real_score(*a,**kw)
    finally: metrics.elapsed=round(time.monotonic()-started,3)
gemini_decision.score_checks=timed
def check(item):
    m,key,package=item
    metrics.elapsed=None
    store=InMemoryZoneStore()
    e=run_pipeline(package,CUT,{m}).results[0]
    sync_cases(store,e.release)
    build_knowledge(store,e.context,e.release,CUT,dataset=package)
    a=Principal('DEMO-A','Test accountant',{m:'accountant'})
    b=Principal('DEMO-B','Test owner',{m:'owner'})
    inv=run_investigation(store,e.context,e.release,key,client,CUT,mode='live',force=True)
    p=propose(store,e.context,e.release,key,client,CUT,dataset=package)
    payload=store.get('Z5','proposal',m,key)
    receipt=p.decision_review
    consume_plan_proposed(store,m,store.outbox(m,'ResolutionPlanProposed')[-1])
    status='no_signature'
    if p.approval_requirement['approvers_required']:
        try:
            approve(store,m,a,key,p.version)
            status='allowed'
        except VersionConflict:
            status='blocked'
    print(json.dumps(dict(k=key,istop=inv.trace.get("stop_reason"),pstop=payload["trace"].get("stop_reason"),inv=inv.source,assessment=inv.ai_assessment,proposal=p.source,act=p.action_code,
          n=p.recoverable_vnd,verdict=receipt['verdict'],checks={r['code']:round(r['score'],4) for r in receipt['checks']},
          err=receipt['error'],rule=receipt['rule'],sec=metrics.elapsed,hold=decision_review.blocks(payload),state=store.get('Z6','CaseLifecycle',m,key)['status'],approval=status))+"\n",end="")
items=[('MCH-901','ORD-80008',PACKAGE),('MCH-901','ORD-80016',PACKAGE),('MCH-901','ORD-80009',PACKAGE), ('MCH-011','ORD-00373',DEFAULT_DATASET),('MCH-901','ORD-80001',PACKAGE),
       ('MCH-901','ORD-80011',PACKAGE),('MCH-018','ORD-00047',DEFAULT_DATASET),('MCH-011','ORD-00655',DEFAULT_DATASET),
       ('MCH-018','ORD-02186',DEFAULT_DATASET), ('MCH-018','ORD-00085',DEFAULT_DATASET)]
with ThreadPoolExecutor(max_workers=2) as pool: list(pool.map(check,items))
'@ | python -B -u -
```

Chạy toàn bộ kiểm thử bao gồm hai ca có gọi nhà cung cấp. Các bài kiểm quy tắc tự dùng trạng thái tách biệt. Hai bài kết nối chủ động đặt chế độ live trong mã.

```powershell
$env:FINORA_LIVE_AI = '1'
$env:FINORA_LIVE_DECISION2 = '1'
$env:FINORA_AI_MODE = 'off'
$env:FINORA_DECISION2_MODE = 'off'
python -B -m pytest -q
node tests/frontend/run.mjs
```
