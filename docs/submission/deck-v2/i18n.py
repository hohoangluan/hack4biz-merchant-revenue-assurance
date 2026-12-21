"""Vietnamese strings for deck.src.html and the transform that builds the vi / bi sources.

Entry: (english, vietnamese, mode)
  mode b = bilingual shows the Vietnamese as a small block line under the English (default)
  mode i = bilingual shows it inline, small, after the English
  mode v = Vietnamese deck only (numbers, units); bilingual keeps the English
  mode k = keep the English in both (names)
Plain entries match a whole text node. RAW entries match an exact HTML substring.
"""
import re

# ---- whole text nodes -------------------------------------------------------------------
NODES = [
 # cover
 ('Payments matched', 'Thanh toán đã khớp', 'b'),
 ('Evidence linked', 'Đã gắn chứng từ', 'b'),
 ('Owner approves', 'Chủ doanh nghiệp duyệt', 'b'),
 ('AI-powered · human-approved', 'AI đề xuất · con người phê duyệt', 'b'),
 ('Team Mây Trắng Qua Đồi', 'Đội Mây Trắng Qua Đồi', 'v'),
 ('Project Overview · 20 Dec 2026', 'Tổng quan dự án · 20/12/2026', 'b'),
 ('VPBank Hack4Biz S1 · Topic 2', 'VPBank Hack4Biz S1 · Chủ đề 2', 'v'),
 # nav
 ('Context', 'Bối cảnh', 'i'), ('Product', 'Sản phẩm', 'i'), ('Value', 'Giá trị', 'i'),
 # 1 merchant
 ('Illustrative profile', 'Hồ sơ minh họa', 'i'),
 ('Fashion retailer in Ho Chi Minh City', 'Cửa hàng thời trang tại TP. Hồ Chí Minh', 'b'),
 ('Sells on four channels', 'Bán trên bốn kênh', 'i'),
 ('Store', 'Cửa hàng', 'i'),
 ('One accountant', 'Một kế toán', 'i'), ('reconciles payments', 'đối soát các khoản thanh toán', 'b'),
 ('The owner', 'Chủ doanh nghiệp', 'i'), ('approves changes to the books', 'duyệt thay đổi trên sổ sách', 'b'),
 ('Daily', 'Hằng ngày', 'i'), ('Check incoming payments', 'Kiểm tra tiền về', 'b'),
 ('Weekly', 'Hằng tuần', 'i'), ('Match payouts to orders', 'Khớp tiền sàn chi trả với đơn hàng', 'b'),
 ('Monthly', 'Hằng tháng', 'i'), ('Reconcile bank statements and books', 'Đối soát sao kê ngân hàng và sổ sách', 'b'),
 ('Case assumption', 'Giả định của đề bài', 'i'),
 ('h', 'giờ', 'v'),
 ('of reconciliation work every week', 'công việc đối soát mỗi tuần', 'b'),
 ('Illustrative profile. Hack4Biz Topic 2, Appendices B–C. Six hours per week is a modeling assumption.',
  'Hồ sơ minh họa. Hack4Biz Chủ đề 2, Phụ lục B–C. Sáu giờ mỗi tuần là giả định mô hình hóa.', 'b'),
 # 2 problem
 ('Prepaid', 'Trả trước', 'i'), ('Collect on delivery', 'Thu hộ (COD)', 'i'),
 ('Order', 'Đơn hàng', 'b'), ('Different IDs', 'Lệch mã đơn', 'b'),
 ('Payment', 'Thanh toán', 'b'), ('Duplicate charge', 'Trừ tiền trùng', 'b'),
 ('Delivery / COD', 'Giao hàng / COD', 'b'), ('Late remittance', 'Nộp tiền chậm', 'b'),
 ('Settlement', 'Quyết toán', 'b'), ('Unexpected fee', 'Phí bất ngờ', 'b'),
 ('Bank', 'Ngân hàng', 'b'), ('Bundled payout', 'Gộp nhiều đơn', 'b'),
 ('Books', 'Sổ sách', 'b'), ('Missing entry', 'Thiếu ghi sổ', 'b'),
 ('How much is due, and when?', 'Phải thu bao nhiêu, khi nào?', 'b'),
 ('Whose money is at risk?', 'Tiền của ai đang rủi ro?', 'b'),
 ('Who should act?', 'Ai cần hành động?', 'b'),
 ('What proves resolution?', 'Bằng chứng nào cho thấy đã xử lý xong?', 'b'),
 ('Hoàng Thị Kim Ưng et al., 2026, Table 2. Purposive sample of 80 SMEs surveyed in 2024. Hack4Biz Topic 2, Appendix C.',
  'Hoàng Thị Kim Ưng và cộng sự, 2026, Bảng 2. Mẫu có chủ đích gồm 80 SME khảo sát năm 2024. Hack4Biz Chủ đề 2, Phụ lục C.', 'b'),
 # 3 competitive
 ('Accountant’s task', 'Công việc của kế toán', 'b'),
 ('Check marketplace payouts', 'Kiểm tra tiền sàn chi trả', 'b'),
 ('Reconcile COD', 'Đối soát COD', 'b'),
 ('Match bank and books', 'Khớp ngân hàng với sổ sách', 'b'),
 ('Determine amount and due date', 'Xác định số tiền và hạn thanh toán', 'b'),
 ('Assign, approve and track cases', 'Giao việc, phê duyệt, theo dõi hồ sơ', 'b'),
 ('Returns', 'Hàng trả', 'b'), ('Multiple platforms', 'Nhiều sàn', 'b'),
 ('Per order', 'Theo từng đơn', 'b'), ('Manual updates¹', 'Cập nhật thủ công¹', 'b'),
 ('Net after fees', 'Số ròng sau phí', 'b'), ('Contract + calendar', 'Hợp đồng + lịch', 'b'),
 ('Named approvers', 'Người duyệt có tên', 'b'),
 ('Documented', 'Có tài liệu', 'i'),
 ('Unverified in reviewed sources', 'Chưa xác minh trong nguồn đã xem', 'i'),
 ('¹ Selected delivery flows', '¹ Một số luồng giao hàng', 'i'),
 ('The last two rows are what Finora must prove with its interface and workflow.',
  'Hai dòng cuối là điều Finora phải chứng minh bằng giao diện và quy trình.', 'b'),
 ('Vendor documentation reviewed 20 Dec 2026. Scope varies by product. Finora column describes the MVP. Source links are listed in Finora_Project_Overview_v2.md.',
  'Tài liệu nhà cung cấp xem ngày 20/12/2026. Phạm vi khác nhau theo sản phẩm. Cột Finora mô tả MVP. Liên kết nguồn nằm trong Finora_Project_Overview_v2.md.', 'b'),
 # 4 introducing
 ('Accountant Workspace', 'Không gian kế toán', 'i'),
 ('AI or rule-based fallback is labelled on every case', 'Mỗi hồ sơ ghi rõ kết quả do AI hay do quy tắc dự phòng', 'b'),
 ('Analyze', 'Phân tích', 'i'), ('Fees, payout speed and unresolved amounts by channel', 'Phí, tốc độ tiền về và số tiền chưa xử lý theo kênh', 'b'),
 ('Forecast', 'Dự báo', 'i'), ('Contractual net amount and payout date', 'Số tiền ròng theo hợp đồng và ngày nhận tiền', 'b'),
 ('Evaluate', 'Đánh giá', 'i'), ('Differences, likely causes and conflicting records', 'Chênh lệch, nguyên nhân có thể và dữ liệu mâu thuẫn', 'b'),
 ('Recommend', 'Đề xuất', 'i'), ('Next action, owner, evidence and channel options', 'Hành động tiếp theo, người phụ trách, chứng từ và lựa chọn kênh', 'b'),
 ('Owner Dashboard', 'Màn chủ doanh nghiệp', 'i'),
 ('Results by channel, so owners decide which process to change', 'Kết quả theo kênh, để chủ doanh nghiệp quyết định đổi quy trình nào', 'b'),
 ('Hack4Biz Topic 2, §6.2. Finora BRD, UC-D and UC-F. Finora demo, simulated merchant records.',
  'Hack4Biz Chủ đề 2, §6.2. BRD Finora, UC-D và UC-F. Bản demo Finora, dữ liệu doanh nghiệp mô phỏng.', 'b'),
 # 5 workflow
 ('Reconcile', 'Đối soát', 'i'), ('Investigate', 'Điều tra', 'i'), ('Decide', 'Quyết định', 'i'), ('Follow up', 'Theo dõi', 'i'),
 ('Accountant', 'Kế toán', 'b'), ('Second approver', 'Người duyệt thứ hai', 'b'), ('Counterparty', 'Đối tác', 'b'),
 ('Import records', 'Nhập dữ liệu', 'b'), ('Verify evidence', 'Xác minh chứng từ', 'b'),
 ('Sign or return', 'Ký hoặc trả lại', 'b'), ('Confirm outcome', 'Xác nhận kết quả', 'b'),
 ('Calculate', 'Tính toán', 'b'), ('Flag conflicts', 'Gắn cờ mâu thuẫn', 'b'),
 ('Draft action', 'Soạn phương án', 'b'), ('Recheck', 'Kiểm tra lại', 'b'),
 ('Approve or reject', 'Duyệt hoặc từ chối', 'b'),
 ('Supply records', 'Cung cấp dữ liệu', 'b'), ('seller sends the file out', 'người bán gửi file ra ngoài', 'b'),
 ('Confirm resolution', 'Xác nhận đã xử lý', 'b'),
 ('In transit? Wait and recheck.', 'Đang chuyển? Chờ và kiểm tra lại.', 'b'),
 ('Customer funds take priority.', 'Ưu tiên tiền của khách hàng.', 'b'),
 ('Missing evidence or returned file?', 'Thiếu chứng từ hoặc file bị trả lại?', 'b'),
 ('Back to verify evidence', 'Quay lại bước xác minh chứng từ', 'b'),
 ('One named approver for every action', 'Mỗi hành động có một người duyệt có tên', 'b'),
 ('Second approver above VND 1M or any change to the books', 'Cần người duyệt thứ hai khi trên 1 triệu VND hoặc khi sửa sổ sách', 'b'),
 ('Hack4Biz Topic 2, §6.4. Finora BRD, UC-B, UC-C and UC-E. External responses are simulated in the MVP.',
  'Hack4Biz Chủ đề 2, §6.4. BRD Finora, UC-B, UC-C và UC-E. Phản hồi bên ngoài được mô phỏng trong MVP.', 'b'),
 # 6 architecture
 ('Experience', 'Trải nghiệm', 'i'), ('Accountant and owner', 'Kế toán và chủ doanh nghiệp', 'b'),
 ('Data', 'Dữ liệu', 'i'),
 ('Sources', 'Nguồn', 'i'), ('orders, contracts, payments, bank, books', 'đơn hàng, hợp đồng, thanh toán, ngân hàng, sổ sách', 'b'),
 ('Integration', 'Tích hợp', 'b'), ('Shared state', 'Trạng thái chung', 'b'),
 ('+ counterparties, VPBank API', '+ đối tác, API VPBank', 'b'),
 ('Understand', 'Hiểu vấn đề', 'i'), ('Resolve', 'Xử lý', 'i'), ('Prevent &amp; Improve', 'Phòng ngừa &amp; cải tiến', 'i'),
 ('Financial Engine', 'Engine tài chính', 'b'), ('Investigation Agent', 'Agent điều tra', 'b'),
 ('Human Verification', 'Con người xác minh', 'b'),
 ('Recovery Agent', 'Agent thu hồi', 'b'), ('Resolution Lifecycle', 'Vòng đời xử lý hồ sơ', 'b'),
 ('Prevention Agent', 'Agent phòng ngừa', 'b'),
 ('Learns from closed cases to prevent the next one', 'Học từ hồ sơ đã đóng để ngăn lỗi lặp lại', 'b'),
 ('cases and approvals', 'hồ sơ và phê duyệt', 'i'),
 ('records', 'dữ liệu', 'b'), ('findings', 'phát hiện', 'b'), ('outcomes', 'kết quả', 'b'), ('policy', 'chính sách', 'i'),
 ('Knowledge', 'Tri thức', 'b'), ('Policy Agent', 'Agent chính sách', 'b'), ('Business Memory', 'Bộ nhớ doanh nghiệp', 'b'),
 ('Context for the agents, not evidence', 'Ngữ cảnh cho agent, không phải bằng chứng', 'b'),
 ('Trust &amp; Control', 'Tin cậy &amp; kiểm soát', 'b'),
 ('Orchestrator', 'Điều phối', 'b'), ('Permissions', 'Phân quyền', 'b'), ('Verification', 'Xác minh', 'b'), ('Audit', 'Kiểm toán', 'b'),
 ('Every proposal is verified, approved by a named person and logged', 'Mọi đề xuất đều được xác minh, người có tên phê duyệt và ghi nhật ký', 'b'),
 ('Earlier configuration', 'Cấu hình trước đó', 'i'),
 ('Synthetic test of 12 unsafe statements', 'Thử nghiệm tổng hợp với 12 câu không an toàn', 'b'),
 ('caught by rules', 'bị quy tắc chặn', 'b'), ('more flagged by AI', 'được AI gắn cờ thêm', 'b'),
 ('Finora AI evaluation, 19 Dec 2026, G07 and 12 injected statements. Earlier configuration. Finora implementation map. Dashed outline: external party or proposed integration.',
  'Đánh giá AI của Finora, 19/12/2026, G07 và 12 câu chèn thử. Cấu hình trước đó. Bản đồ triển khai Finora. Viền nét đứt: bên ngoài hoặc tích hợp đề xuất.', 'b'),
 # 7 value merchants
 ('Today', 'Hiện nay', 'i'), ('With Finora', 'Với Finora', 'i'),
 ('Search across files', 'Tìm qua nhiều file', 'b'), ('Review linked records', 'Xem dữ liệu đã liên kết', 'b'),
 ('Follow up manually', 'Theo dõi thủ công', 'b'), ('Track deadlines and owners', 'Theo dõi hạn và người phụ trách', 'b'),
 ('Rely on staff memory', 'Dựa vào trí nhớ nhân viên', 'b'), ('Reuse verified case notes', 'Dùng lại ghi chú hồ sơ đã xác minh', 'b'),
 ('Base assumptions per active merchant per year', 'Giả định cơ sở cho mỗi doanh nghiệp hoạt động mỗi năm', 'b'),
 ('M', ' tr', 'v'),
 ('total economic value', 'tổng giá trị kinh tế', 'b'),
 ('Reused time (28.8 h × VND 100,000)', 'Thời gian được tái sử dụng (28,8 giờ × 100.000 VND)', 'b'),
 ('2.88M', '2,88 tr', 'v'),
 ('Additional recoveries', 'Khoản thu hồi thêm', 'b'), ('0.504M', '0,504 tr', 'v'),
 ('Earlier cash received', 'Tiền về sớm hơn', 'b'), ('0.053M', '0,053 tr', 'v'),
 ('freed per year', 'giải phóng mỗi năm', 'b'),
 ('504K', '504.000', 'v'),
 ('VND additional recoveries', 'VND thu hồi thêm', 'b'),
 ('Finora BRD, §§17–18 and UC-F. Base-case estimates, pending pilot validation. Time value is not a payroll saving.',
  'BRD Finora, §§17–18 và UC-F. Ước tính kịch bản cơ sở, chờ xác nhận qua thí điểm. Giá trị thời gian không phải khoản tiết kiệm lương.', 'b'),
 # 8 vpbank
 ('Proposed NEOBiz service', 'Dịch vụ NEOBiz đề xuất', 'i'), ('Free to merchants', 'Miễn phí cho doanh nghiệp', 'b'),
 ('Connect sales records', 'Kết nối dữ liệu bán hàng', 'b'),
 ('Orders from sales software, marketplaces and carriers', 'Đơn hàng từ phần mềm bán hàng, sàn và đơn vị vận chuyển', 'b'),
 ('Match incoming payments', 'Khớp tiền về', 'b'),
 ('Raise the share of settlement paid into VPBank', 'Tăng tỷ lệ tiền quyết toán về VPBank', 'b'),
 ('Measure balances retained at VPBank', 'Đo số dư giữ lại tại VPBank', 'b'),
 ('Incremental daily balance versus similar merchants', 'Số dư bình quân ngày tăng thêm so với doanh nghiệp tương đồng', 'b'),
 ('Annual benefit per active merchant', 'Lợi ích hằng năm mỗi doanh nghiệp hoạt động', 'i'),
 ('Base assumption', 'Giả định cơ sở', 'i'),
 ('CASA contribution', 'Đóng góp CASA', 'i'), ('VND 315,000', '315.000 VND', 'v'),
 ('Payment margin', 'Biên lợi nhuận thanh toán', 'i'), ('VND 86,400', '86.400 VND', 'v'),
 ('Support savings', 'Tiết kiệm chi phí hỗ trợ', 'i'), ('VND 36,000', '36.000 VND', 'v'),
 ('Total benefit', 'Tổng lợi ích', 'i'), ('VND 437,400', '437.400 VND', 'v'),
 ('Variable cost', 'Chi phí biến đổi', 'i'), ('− VND 300,000', '− 300.000 VND', 'v'),
 ('Contribution before fixed costs', 'Đóng góp trước chi phí cố định', 'i'), ('VND 137,400', '137.400 VND', 'v'),
 ('Retention and credit excluded from the forecast', 'Giữ chân khách và tín dụng không tính vào dự báo', 'b'),
 ('Proposed integration, not an endorsement', 'Tích hợp đề xuất, không phải sự xác nhận', 'b'),
 ('Proposed integration. Finora BRD, §§17–18. VPBank NEOBiz and Open API, public product information.',
  'Tích hợp đề xuất. BRD Finora, §§17–18. NEOBiz và Open API của VPBank, thông tin sản phẩm công khai.', 'b'),
 # 9 business case
 ('3 years, VND billion unless noted', '3 năm, tỷ VND nếu không ghi khác', 'i'),
 ('Low', 'Thấp', 'b'), ('Base', 'Cơ sở', 'b'), ('High', 'Cao', 'b'),
 ('Eligible SMEs', 'SME đủ điều kiện', 'i'),
 ('900', '900', 'k'), ('3,000', '3.000', 'v'), ('6,500', '6.500', 'v'),
 ('2.70', '2,70', 'v'), ('3.83', '3,83', 'v'), ('4.77', '4,77', 'v'), ('6.35', '6,35', 'v'),
 ('Merchant benefits', 'Lợi ích cho doanh nghiệp', 'i'),
 ('2.00', '2,00', 'v'), ('15.47', '15,47', 'v'), ('65.02', '65,02', 'v'),
 ('VPBank benefits', 'Lợi ích cho VPBank', 'i'),
 ('0.14', '0,14', 'v'), ('1.97', '1,97', 'v'), ('11.61', '11,61', 'v'),
 ('−97.9%', '−97,9%', 'v'), ('−73.7%', '−73,7%', 'v'), ('+28.3%', '+28,3%', 'v'),
 ('VPBank NPV at 12%', 'NPV của VPBank ở mức 12%', 'i'),
 ('−5.64', '−5,64', 'v'), ('−4.97', '−4,97', 'v'), ('+1.20', '+1,20', 'v'),
 ('Break-even under high-case assumptions', 'Hòa vốn theo giả định kịch bản cao', 'b'),
 ('eligible SMEs needed for a positive NPV', 'SME đủ điều kiện cần có để NPV dương', 'b'),
 ('At base-case unit benefits the threshold is 34,519, so the two figures rest on different assumptions.',
  'Với lợi ích đơn vị ở kịch bản cơ sở, ngưỡng là 34.519, nên hai con số dựa trên giả định khác nhau.', 'b'),
 ('No service fee in any scenario', 'Không thu phí dịch vụ ở mọi kịch bản', 'b'),
 ('12 SMEs · 8 weeks', '12 SME · 8 tuần', 'b'),
 ('Proposed pilot before any scale-up', 'Thí điểm đề xuất trước khi mở rộng', 'b'),
 ('Time saved', 'Thời gian tiết kiệm', 'i'), ('Accuracy', 'Độ chính xác', 'i'), ('Safety', 'An toàn', 'i'),
 ('Incremental balances', 'Số dư tăng thêm', 'i'),
 ('Hack4Biz Topic 2, §8.2 and Appendix B. Finora BRD, §§17–18. Three-year projections, 20% / 50% / 80% adoption, 12% discount rate. ROI is undiscounted.',
  'Hack4Biz Chủ đề 2, §8.2 và Phụ lục B. BRD Finora, §§17–18. Dự phóng ba năm, mức áp dụng 20% / 50% / 80%, chiết khấu 12%. ROI chưa chiết khấu.', 'b'),
]

# ---- raw html substrings (text mixed with tags) -------------------------------------------------
RAW = [
 ('AI-powered <mark>revenue assurance</mark> for multichannel merchants',
  'Trợ lý AI <mark>đối soát doanh thu</mark> cho doanh nghiệp bán hàng đa kênh', 'b'),
 ('<b>of surveyed SMEs</b> could not reconcile marketplace revenue',
  '<b>doanh nghiệp nhỏ và vừa được khảo sát</b> không thể đối soát doanh thu trên sàn', 'b'),
 ('<mark>reused</mark> and counted as value', '<mark>tái sử dụng</mark> và tính là giá trị', 'b'),
]

# ---- heads: (title html, subtitle) per slide id ---------------------------------------------------------
HEADS = {
 's1': ('Gặp gỡ <mark>doanh nghiệp</mark>', 'Một kế toán theo dõi các khoản phải thu trên nhiều kênh bán hàng'),
 's2': ('Vấn đề &amp; <mark>nhu cầu của doanh nghiệp</mark>', 'Một khoản tiền về có thể che khuất chênh lệch ở từng đơn'),
 's3': ('Phân tích <mark>cạnh tranh</mark>', 'Công cụ hiện có hỗ trợ kế toán đến đâu khi phát hiện và xử lý chênh lệch?'),
 's4': ('Giới thiệu <mark>Finora</mark>', 'Mỗi chênh lệch đi kèm chứng từ và đề xuất xử lý'),
 's5': ('<mark>Quy trình</mark> nghiệp vụ', 'Kế toán xác minh chứng từ trước khi trình duyệt phương án xử lý'),
 's6': ('<mark>Kiến trúc</mark> hệ thống', 'Engine tính tiền, AI kiểm tra chứng từ, con người phê duyệt'),
 's7': ('Giá trị cho <mark>doanh nghiệp</mark>', 'Kế toán tập trung vào ngoại lệ, chủ doanh nghiệp biết khoản nào còn rủi ro'),
 's8': ('Giá trị cho <mark>VPBank</mark>', 'Đối soát miễn phí có thể giúp VPBank trở thành tài khoản giao dịch chính'),
 's9': ('Bài toán <mark>kinh doanh</mark>', 'Chỉ kịch bản cao cho NPV ba năm dương đối với VPBank'),
}

STRIP = re.compile(r'<[^>]+>')
BI_CSS = ''  # set by build.py


def _bi(en, vi, mode):
    vi_plain = STRIP.sub('', vi)
    if mode == 'i':
        return f'<span class="bi i">{en}<span class="vin">{vi_plain}</span></span>'
    return f'<span class="bi">{en}<span class="vi">{vi_plain}</span></span>'


def transform(html, variant):
    """variant: 'vi' or 'bi'."""
    seen = set()

    # heads first
    def head(m):
        sid, en_t, en_s = m.group(1), m.group(2), m.group(3)
        vt, vs = HEADS[sid]
        seen.add(sid)
        if variant == 'vi':
            return f'{m.group(0)[:m.start(2) - m.start(0)]}{vt}</h2><p class="rv" style="--d:.1s">{vs}</p>'
        return (f'{m.group(0)[:m.start(2) - m.start(0)]}{en_t}<span class="vt">{STRIP.sub("", vt)}</span></h2>'
                f'<p class="rv" style="--d:.1s">{en_s}<span class="vi">{vs}</span></p>')
    html = re.sub(r'<section class="slide" id="(s[1-9])"(?:(?!</section>).)*?<h2 class="rv">(.*?)</h2><p class="rv" style="--d:\.1s">(.*?)</p>',
                  head, html, flags=re.S)
    assert len(seen) == len(HEADS), seen

    table = {}
    patterns = []
    for en, vi, mode in NODES:
        key = ('node', en)
        table[key] = (en, vi, mode)
        patterns.append((len(en), f'(?P<n{len(table)}>(?<=>)(?P<a{len(table)}>\\s*){re.escape(en)}(?P<b{len(table)}>\\s*)(?=<))', key))
    for en, vi, mode in RAW:
        key = ('raw', en)
        table[key] = (en, vi, mode)
        patterns.append((len(en) + 1000, f'(?P<n{len(table)}>{re.escape(en)})', key))
    patterns.sort(key=lambda t: -t[0])
    names = {}
    idx = {k: i + 1 for i, k in enumerate(table)}
    pats = []
    for _, p, key in patterns:
        pats.append(p)
        names[idx[key]] = key
    rx = re.compile('|'.join(pats), re.S)
    used = set()

    def rep(m):
        i = next(int(g[1:]) for g, v in m.groupdict().items() if g.startswith('n') and v is not None)
        key = names[i]
        en, vi, mode = table[key]
        used.add(key)
        a = b = ''
        if key[0] == 'node':
            a = m.group(f'a{i}'); b = m.group(f'b{i}')
        if mode == 'k':
            return m.group(0)
        if variant == 'vi':
            return a + vi + b
        if mode == 'v':
            return m.group(0)
        return a + _bi(en, vi, mode) + b
    html = rx.sub(rep, html)
    missing = [k[1] for k in table if k not in used]
    if missing:
        print('unused entries:', missing)

    # nav items in the bilingual deck are inline already; document chrome
    if variant == 'vi':
        html = html.replace("'en-US'", "'vi-VN'").replace('<html lang="en">', '<html lang="vi">')
        html = html.replace('Speaker notes · N to close', 'Lời thuyết trình · nhấn N để đóng')
        html = html.replace('No notes.', 'Chưa có lời thuyết trình.')
        html = html.replace('<title>Finora | Project Overview · VPBank Hack4Biz S1 Topic 2</title>',
                            '<title>Finora | Tổng quan dự án · VPBank Hack4Biz S1 Chủ đề 2</title>')
    else:
        html = html.replace('Speaker notes · N to close', 'Speaker notes · Lời thuyết trình · N')
        html = html.replace('<title>Finora | Project Overview · VPBank Hack4Biz S1 Topic 2</title>',
                            '<title>Finora | Project Overview · Tổng quan dự án · VPBank Hack4Biz S1 Topic 2</title>')
    return html


def leftover_english(html):
    """Text nodes that still look English, for a manual check."""
    body = html.split('<body>', 1)[1]
    body = re.sub(r'<script.*?</script>|<style.*?</style>', '', body, flags=re.S)
    out = []
    for t in re.findall(r'>([^<>]{3,})<', body):
        t = t.strip()
        if re.search(r'\b(the|and|of|for|to|with|per|by|in|is|are|from)\b', t) or re.fullmatch(r'[A-Z][a-z]+( [A-Za-z&;]+)*', t):
            out.append(t)
    return out
