# Sổ kiểm chứng · Finora ngày 15/12/2026

[Phiếu chấm](README.md) · [Hành trình](merchant-journeys.md) · [Kiến trúc](bank-architecture.md)

**Phạm vi.** Bản làm việc trên nhánh `feat/mvp-completion`, HEAD `58c132b` cộng thay đổi cục bộ. Đây chưa phải một bản phát hành đã đóng gói. Khi kiểm tra có 65 tệp được theo dõi trong `src/` khác HEAD và 42 tệp nguồn chưa được Git theo dõi. Các con số phản ánh bản trên máy tại lần rà soát. Không kiểm tra trạng thái nộp trên form hay clone GitHub bên ngoài.

- **Nguồn chuẩn** là [PDF gốc](../../competition/H4B%20S1_Round%202_Topic%202_Case.pdf) trang 3–7 và gói BTC. Không tìm được bản giải đáp chính thức công khai để đối chiếu. Mốc dữ liệu 02/12/2026 23:59:59 +07. Dữ liệu tổng hợp có chủ đích, không dùng để suy ra tỷ lệ mất tiền ngoài thị trường.
- **Đã kiểm trực tiếp** bằng ba dịch vụ với DB mới, AI tắt, engine `c02-core-0.1.3`, lựa chọn vai và dữ liệu thực từ gói đề, không dùng mock giao diện. Thử Edge ở 1440, 768 và 390 px trên một số luồng. Đọc PDF, BRD xuất DOCX, kiểm 10 trang trong PPTX, số liệu lưu trong workbook, lấy mẫu khung hình MP4 và đối chiếu kịch bản. Không tuyên bố đã rà từng khung hình, mọi giao diện hoặc xác minh độc lập cả 36 nguồn thị trường.
- **Đã chạy** `python -B -m pytest -q` được 330 đạt, 1 bỏ qua do cần gọi AI trực tiếp. `node tests/frontend/run.mjs` có 60 kiểm tra đạt. [Bộ practice](../../../tests/backend/financial_intelligence/test_forecast_practice.py#L16) khớp 50/50 cặp số ròng và ngày dự kiến, kể cả ô trống. Điều này không đánh giá độ chính xác của AI hoặc toàn bộ nguyên nhân.
- **Đã chạy riêng** 52 tình huống mở rộng trên 56 đơn ở bốn merchant mô phỏng. 25 PASS, 20 REVIEW và 7 GAP. [Kiểm thử tích hợp bộ này](../../../tests/backend/evaluation/test_merchant_scenarios.py) cho phép REVIEW/GAP ở nhiều ca, nên bộ test chung xanh và lỗi nghiệp vụ có thể cùng tồn tại. Danh sách kỳ vọng có mục riêng cho từng ca, tránh quy đổi thành một tỷ lệ đúng chung.
- **Kế thừa có ghi nguồn** cho kết quả AI trong [evaluation.md](../../submission/evaluation.md) và [agent-output-review.md](../../design/agent-output-review.md). Không chạy lại AI trực tiếp, phỏng vấn, triển khai, quay video hoặc thay đổi code.

## 1. Bốn ca API đã đọc lại

| Đơn | Kết luận và hành động quan sát | Chốt phê duyệt | Video đang lưu |
|---|---|---|---|
| MCH-018 / ORD-00047 | COD quá hạn, J&T 436.000 − 17.540 = 418.460 đ, `claim_cod` | 1 | 00:10–00:32 |
| MCH-011 / ORD-00373 | Hai lần thu, `refund_customer` 931.000 đ. Tiền ròng thừa 922.807 đ được trình bày riêng | 2 do tác động sổ | 00:32–01:49 |
| MCH-018 / ORD-02186 | 120.990 đ trong hạn, `wait_and_recheck` ngày 04/12, chưa đòi | 0 vì không có hành động thực thi | 01:49–02:09 |
| MCH-011 / ORD-00655 | Trừ phạt 15.000 đ cần đối chất, `dispute_penalty`. Chưa xác minh hạn gửi | 1 | 02:09–02:42 |

Số liệu xem [README / Testing](../../../README.md#testing). Về phần kênh, khi AI tắt MCH-018 giữ POS và thay quy trình WEB, MCH-011 giữ Shopee, TikTok và WEB. Ở phút 03:01 video AI trực tiếp chọn điều chỉnh quy trình Shopee. Cả hai có thể cùng giữ nhà cung cấp. Ghi rõ phần được phép thay đổi, chế độ, phiên bản chính sách và mục tiêu. Dùng một bản thu nhất quán để giám khảo thấy đúng căn cứ cho lựa chọn đang trình bày.

## 2. Những trường hợp dễ lọt khỏi demo

| Phép kiểm | Dữ liệu quan sát | Cách đọc |
|---|---|---|
| 40 merchant, 2.400 đơn, gọi lập đề xuất từng hồ sơ trên trạng thái mới | 550 hồ sơ, 219 `wait_and_recheck`, 17 `no_action`, 314 thuộc những hành động còn lại | Hồ sơ có thể gộp nhiều đơn. 550 là số lần gọi chủ động, không phải sản phẩm tự soạn sẵn 550 đề xuất khi mở |
| 5 hồ sơ WEB báo thành công giả | MCH-009 ORD-01866, MCH-013 ORD-01259, MCH-018 ORD-00085, MCH-024 ORD-00050, MCH-025 ORD-01838 | 1.688.000 đ ở trạng thái thiếu, nguyên nhân được engine gắn verified. Tất cả ra `no_action` |
| 4 hồ sơ nghi thu phí quá mức | MCH-028 ORD-00223, MCH-033 ORD-01267, MCH-038 ORD-02156, MCH-039 ORD-01475 | 85.128 đ cần xác minh, `suspected`. Tổng cùng 5 ca trên là 1.773.128 đ rủi ro mở, không phải tiền mất hay có thể đòi ngay |
| 8 nhóm lỗi gắn sai đơn | MCH-007, 015, 025, 029, 031, 037, 038, 040 | Nhóm lỗi sổ cũng nhận `no_action`. Không cộng vào số tiền cần thu |
| Tỷ lệ đúng hạn ở 99 cặp merchant × kênh bán | 99/99 báo 100% trên mẫu đủ điều kiện, tổng 1.726/1.726. Trong 40 cặp thuộc 30 merchant vẫn có 50 đơn chậm, 29.400.557 đ | Chỉ tính phần thiếu có chứng cứ đang mở thuộc COD_NOT_REMITTED và SETTLEMENT_LATE, 25 đơn mỗi nhóm. Phép đo hiện tại có chú thích xét các đơn đã nhận đủ. 100% không diễn tả được rủi ro chưa nhận |
| Đối tượng so VPBank khác nhóm trọng tâm | POS của MCH-010, 016, 018, 023, 024, 031, 040 | 7/99 khi AI tắt và chưa đặt mục tiêu riêng. Trọng tâm là tiền mặt. Đối chiếu thuộc phương thức khác. Cần ghi rõ phạm vi ngay cả khi dịch vụ có ích cho phần khác của kênh |

### Tái lập phép đo độc lập

Từ thư mục dự án có gói BTC và bộ tình huống mở rộng, chạy khối PowerShell dưới đây. Chỉ sử dụng kho trạng thái trong bộ nhớ. Dùng hàm nội bộ theo phiên bản hiện tại nên khi cấu trúc source thay đổi cần kiểm lại đường dẫn. Để xác định hồ sơ có thể cần điều tra, so sánh trạng thái và số tiền, không khẳng định người bị quy trách nhiệm chỉ từ kết quả này.

```powershell
@'
import os
os.environ['FINORA_AI_MODE'] = 'off'
from scripts.merchant_scenarios.evaluate import CUT, Counter, run_pipeline, case_refs, propose, sync_cases, InMemoryZoneStore
from backend.api.pipeline import DEFAULT_DATASET
from backend.prevention.api import recommend
from backend.financial_intelligence.owner_metrics import channel_summary
from backend.presentation.owner_position import _open_impacts
from collections import defaultdict
r = run_pipeline(DEFAULT_DATASET, CUT)
assert not r.failures
actions, timing, late, gaps, other = Counter(), {}, defaultdict(dict), [], []
for e in r.results:
    s, rel, mid = InMemoryZoneStore(), e.release, e.merchant_id
    sync_cases(s,rel)
    amounts = {o.order_id:o.open_exposure_vnd for o in rel.orders}
    for f in case_refs(rel):
        p = propose(s,e.context,rel,f.case_key,None,CUT,dataset=DEFAULT_DATASET)
        actions[p.action_code] += 1
        if p.action_code=='no_action' and f.primary_code!='IN_TRANSIT':
            gaps.append((mid,f.case_key,f.primary_code,f.cause_status,f.money_state,amounts.get(f.case_key),p.recheck_on,p.responsible_party))
    for row in channel_summary(rel)['channels']:
        timing[mid,row['channel']] = (row['on_time_count'],row['on_time_samples'])
    for order,finding,obligation,kind,v in _open_impacts(rel,[]):
        if finding.code in {'COD_NOT_REMITTED','SETTLEMENT_LATE'} and kind=='short':
            late[mid,order.channel_code][order.order_id] = (finding.code,v)
    for row in recommend(s,e.context,rel,None,dataset=DEFAULT_DATASET):
        alt,focus = row['vpbank_alternative'],row['focus_segment']
        if alt and any(alt[k]!=focus[k] for k in ('method','partner')):
            other.append((mid,row['channel'],focus['method'],alt['method'],alt['partner'],alt['product']))
print(len(r.results), sum(len(e.release.orders) for e in r.results),sum(actions.values()),actions)
print(len(gaps),sum(x[5] for x in gaps if x[4]=='short'))
print(len(timing),sum(a==b and b>0 for a,b in timing.values()),sum(b for a,b in timing.values()))
print(len(late),len(set(m for m,c in late)),sum(map(len,late.values())),sum(v for d in late.values() for k,v in d.values()))
print(len(other))
print(*sorted(gaps), sep='\n')
print(*sorted(other), sep='\n')
print(timing['MCH-018','WEB'],late['MCH-018','WEB'])
from scripts.merchant_scenarios.evaluate import evaluate
print(Counter(row['status'] for row in evaluate()))
'@ | python -B -
```

### Ba phép thử tương tác trên DB tạm

1. Mở ORD-00085 ở MCH-018 với vai kế toán. Ở bản mới, trước khi lập đề xuất trạng thái là `open`. Gọi `POST /api/merchants/MCH-018/cases/ORD-00085/propose` với `{}`, đọc lại hồ sơ rồi mở UI. [Ảnh kết quả](screens/case85.png) có chữ “Hồ sơ đã kết thúc” dù còn thiếu 263.000 đ. Tổng đang thiếu ở chủ vẫn 1.853.890 đ.
2. Kế toán ký bước 1 bản đề xuất ORD-00373, kèm ghi chú thử REF-A89. Hộp duyệt chủ trả tên, mã người ký và thời điểm, không có REF-A89. Chủ bác kèm yêu cầu kiểm REF-B04. Đọc lại workspace xác nhận đủ hai ghi chú. [Màn kế toán](screens/rejected.png) khi mở Cách xử lý không có REF-B04, còn 1/2 lượt duyệt. Đây là thử dữ liệu tổng hợp, không hoàn hay gửi ra ngoài.
3. Chọn MCH-011 → Theo dõi & kết ca → Kết ca → Cần theo dõi. So [7 ngày theo ngày bán](screens/handover-7d.png) với [từ 01/09](screens/handover-all.png). Đổi về 7 ngày và chọn ngày ghi Có cho kết quả 0 đơn. Giữ các chức năng lịch và hàng đợi khác khi sửa mục bàn giao.

## 3. Kiểm kê 11 đầu ra

| # | Hiện vật trong checkout | Góp ý nếu nộp bản làm việc hiện tại |
|---|---|---|
| 1 | [PPTX 10 trang](../../submission/finora-project-overview.pptx) | Trang 8–9 có chi phí, lợi ích, ROI ba kịch bản, trang 10 có thử 12 SME trong 8 tuần. Cập nhật ảnh ở 3 và 7 theo UI đã chốt. Mỗi trang hiện là một ảnh, cần sửa từ nguồn rồi xuất lại |
| 2 | [BRD DOCX](../../submission/finora-brd.docx) | Có BR, các UC trọng tâm, tham số, nguồn và giả định. Đồng bộ phần sửa với Markdown, nêu rõ phần kết quả AI lịch sử |
| 3 | [As-Is](../../submission/diagrams/business-flow-as-is.svg) và [To-Be](../../submission/diagrams/business-flow-to-be.svg) | Bổ sung nhánh chủ bác, người cũ nghỉ và chưa xác minh được sau khi nhận phản hồi |
| 4 | [UC và tiêu chí trong BRD](../../brd/brd.md) | Giữ UC-C chờ, bổ sung kiểm tra điều kiện không đóng và không hoàn lần hai |
| 5 | [Bộ UI](../../submission/ui/README.md) | Đối chiếu bản xuất với hai vai hiện tại. Ghi ngày và trạng thái minh họa cho ảnh cũ |
| 6 | [Điều tra](../../submission/diagrams/sequence-investigation.svg), [xử lý](../../submission/diagrams/sequence-recovery.svg), [chủ](../../submission/diagrams/sequence-owner.svg) | Cho thấy sự kiện đến muộn buộc tính lại trước khi ký |
| 7 | [Đặc tả API](../../submission/api-spec.md) | Đầu tài liệu ghi 42 mẫu, thân có 44 tiêu đề route, registry demo trả 46. Thiếu GET K/note, POST K/revise. [OpenAPI tham khảo](../../architecture/case-workspace.openapi.yaml) đã mô tả hai route. Bổ sung closed, journey, orders, form và approvers_required vào đúng đối tượng |
| 8 | [Prompt Engineering](../../submission/prompt-engineering.md) | Đang mô tả C05/C07 v3, thực tế [C05 v5](../../../src/backend/recovery/agent.py#L87), [C07 v6](../../../src/backend/prevention/api.py#L103), thêm [owner_advice v2](../../../src/backend/prevention/advice.py#L165) và [note v1](../../../src/backend/presentation/note.py#L37). C03 v3 giữ nguyên. Ghi model thực dùng khi đo, che khóa và địa chỉ riêng |
| 9 | [Source](../../../src/) | Chưa có bằng chứng hash nộp đại diện toàn bộ thay đổi cục bộ. Tạo bản đóng gói có đủ nguồn, prompt, tài nguyên, test và đường dẫn dữ liệu hợp lệ. Kiểm trên checkout mới |
| 10 | [README](../../../README.md) | Bốn ca, hai merchant, các biên và lệnh chạy khá tốt. Kiểm đường dẫn tới datasets và scripts còn chưa được theo dõi. Thêm bảng đối chiếu mode AI, nguồn và cảnh quay |
| 11 | [Video](../../submission/video/finora-demo.mp4) và [kịch bản](../../submission/video/script.md) | Đo 7.680 khung ở 30 fps, 04:16. Video ghi `5be31de`, HEAD `58c132b` đã đổi hai file trong src trước cả phần làm dở. Quay trên bản chốt sau duyệt UI và công bố đúng mã bản chạy dùng cho video |

Đối chiếu [§6.2](../../competition/H4B%20S1_Round%202_Topic%202_Case.pdf) bằng một ảnh có tỷ lệ khớp, khoản khấu trừ, phí, tốc độ, số chưa xử lý, tiền còn mở, tuổi nợ và ghi Có ngoài bán hàng. [Engine đã có nhiều chỉ tiêu](../../../src/backend/financial_intelligence/analytics.py#L186). Ở các màn đã kiểm, thông tin phân tán giữa tổng quan, chi tiết, theo dõi, phòng ngừa và cải tiến. Giám khảo cần thấy mẫu số và phạm vi ngay ở số được dùng ra quyết định.

## 4. Cách kiểm tra lại độ nhạy

Dùng giá trị đã lưu tại [Scenarios, Cash flows và Sensitivity](../../submission/financial-model.xlsx). Không thay file gốc. Hệ số hiện giá của số merchant hoạt động qua ba năm là 600/1,12 + 1.500/1,12² + 2.400/1,12³ ≈ 3.439,78. Gọi hệ số này là H, NPV cơ sở N = 260.276.459 đ.

- Trả phí 80% thay cho 85% cho N − H × 0,05 × 140.000 × 12 ≈ −28.664.867 đ.
- Bỏ lợi ích CASA cho N − H × 315.000 ≈ −823.253.515 đ.
- Phần chi phí tăng thêm vừa đủ hết NPV là N / (12 × H) ≈ 6.306 đ mỗi merchant hoạt động mỗi tháng.
- Một shop trả đủ phí tốn 1.680.000 đ/năm. Giữ lợi ích ngoài giờ 504.000 + 53.260 đ/năm, giờ hữu ích 100.000 đ, 48 tuần, cần (1.680.000 − 557.260) × 60 / (100.000 × 48) ≈ 14,03 phút/tuần. Nếu chỉ tính giá trị thời gian thì cần 21 phút/tuần. Con số bình quân 1.428.000 đ trong BRD đã nhân tỷ lệ 85%, không dùng làm hóa đơn của một khách trả đủ phí.
