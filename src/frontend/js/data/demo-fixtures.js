(function (Finora) {
'use strict';

const stores = {
  'MCH-018': {
    name: 'Organic Góc Bếp', initials: 'GB', location: 'Tạp hóa · Đà Nẵng', received: 12756949, transit: 352990, short: 691460, refund: 0,
    receivedShare: '92,4%', provider: 'VPBank MerchantQR', expensive: 'COD',
    waits: [['ORD-02186', 'GHTK thu hộ', 120990, '03'], ['VD-03', 'VNPAY quyết toán', 232000, '03']],
    channels: [['Thu hộ COD', 2374000, 145610, 7], ['Thẻ', 2741000, 57242, 3], ['Ví điện tử', 2967000, 37752, 2], ['QR cổng', 1740000, 12997, 1], ['Chuyển khoản', 2768000, 0, null], ['Tiền mặt', 1442000, 0, null]],
  },
  'MCH-011': {
    name: 'Denim Dust Studio', initials: 'DD', location: 'Thời trang · TP.HCM', received: 47676550, transit: 3418200, short: 1163400, refund: 931000,
    receivedShare: '91,2%', provider: 'VPBank EcomPay', expensive: 'TikTok Shop',
    waits: [['VD-13', 'Quyết toán nhóm đơn sàn', 3418200, '09']],
    channels: [['TikTok Shop', 20726000, 2686120, 7], ['Shopee', 10353000, 1144000, 7], ['Chuyển khoản', 8163000, 0, null], ['Ví điện tử', 6394000, 93945, 2], ['Thu hộ COD', 5963000, 144445, 7], ['QR cổng', 2911000, 25617, 1], ['Thẻ', 2738000, 64723, 3]],
  },
};

const cases = {
  'ORD-00047': { shop: 'MCH-018', title: 'J&T chưa nộp tiền thu hộ', party: 'J&T', type: 'short', icon: 'truck', amount: 418460, stage: 'detected', approval: 1, evidence: 'record', description: 'J&T đã thu 436.000 ₫. Sau phí vận chuyển, cửa hàng còn phải nhận 418.460 ₫.', trail: [['03/09', 'Đã giao và thu tiền', 'SHP-000003 · 436.000 ₫'], ['15/09', 'Hết hạn nộp tiền', 'Điều khoản COD và thời gian ân hạn'], ['02/12', 'Chưa thấy báo có phù hợp', 'Ảnh chốt dữ liệu demo']], choices: ['Tra soát với J&T', 'Theo dõi thêm và đặt lịch nhắc'] },
  'VD-02': { shop: 'MCH-018', title: 'MoMo chưa trả tiền đơn ví', party: 'MoMo', type: 'short', icon: 'wallet', amount: 245000, stage: 'proposed', approval: 1, evidence: 'record', description: 'Khoản thanh toán ví đã đến hạn. Đề xuất gửi đối tác mã giao dịch để đối chiếu.', choices: ['Soạn hồ sơ tra soát MoMo', 'Đề nghị đối tác bổ sung bảng kê'] },
  'VD-01': { shop: 'MCH-018', title: 'OnePay trừ phí cao hơn hợp đồng', party: 'OnePay', type: 'short', icon: 'card', amount: 28000, stage: 'proposed', approval: 1, evidence: 'record', description: 'Phí thực tế cao hơn mức theo hợp đồng trong tình huống demo.', choices: ['Đề nghị OnePay kiểm tra chênh lệch phí', 'Bổ sung bảng kê phí chi tiết'] },
  'VD-04': { shop: 'MCH-018', title: 'Phí cổng chưa phản ánh trong sổ', party: 'Sổ kế toán', type: 'books', icon: 'book', amount: null, orders: [['ORD-00017', 'Dầu ăn 1 lít', 'Ví MoMo', 89000], ['ORD-00148', 'Mì gói thùng mini', 'Ví MoMo', 91000], ['ORD-00215', 'Snack hỗn hợp, Trứng gà ta hộp 10', 'Thẻ OnePay', 371000], ['ORD-00249', 'Cá phi lê đông lạnh', 'COD J&T', 74000], ['ORD-00276', 'Mì gói thùng mini', 'COD GHN', 67000], ['ORD-00307', 'Rau củ combo ngày, Snack hỗn hợp', 'Ví ZaloPay', 114000]], stage: 'awaiting', approval: 2, evidence: 'record', description: 'Có 6 đơn cần kiểm tra ghi nhận phí. Phương án liên quan đến sổ cần hai người duyệt độc lập.', choices: ['Lập hồ sơ để kế toán rà soát sổ'] },
  'DEMO-01': { shop: 'MCH-018', title: 'Khoản chuyển chưa gắn được với đơn', party: 'Sao kê ngân hàng', type: 'unknown', icon: 'search', amount: null, orders: [], stage: 'detected', approval: 1, evidence: 'none', description: 'Nội dung chuyển tiền trùng với nhiều đơn. Cần thêm chứng từ để xác định khoản chuyển.', gap: 'Nội dung chuyển tiền trùng với nhiều đơn nên chưa gắn được vào đơn nào.', need: 'bảng kê hoặc mã tham chiếu cho biết khoản chuyển thuộc đơn nào', choices: ['Chuẩn bị yêu cầu bổ sung chứng từ'] },
  'ORD-02186': { shop: 'MCH-018', title: 'Tiền GHTK còn trong hạn', party: 'GHTK', type: 'transit', icon: 'truck', amount: 120990, stage: 'watch', approval: 0, evidence: 'record', description: 'Tiền thu hộ vẫn trong hạn đến 03/12. Lịch theo dõi lại là 04/12.', trail: [['22/11', 'Đã giao và thu tiền', 'Số tiền thu hộ 134.000 ₫'], ['03/12', 'Hết hạn dự kiến', 'Khoản còn trong hạn tại mốc dữ liệu 02/12']] },
  'VD-03': { shop: 'MCH-018', title: 'VNPAY sắp quyết toán', party: 'VNPAY', type: 'transit', icon: 'card', amount: 232000, stage: 'watch', approval: 0, evidence: 'record', description: 'VNPAY dự kiến quyết toán vào ngày 03/12.' },
  'ORD-00373': { shop: 'MCH-011', title: 'Khách bị trừ tiền hai lần', party: 'VNPAY', type: 'refund', icon: 'refund', amount: 931000, stage: 'detected', approval: 2, evidence: 'record', description: 'Khách bị thu thêm 931.000 ₫. Cửa hàng giữ thực tế 922.807 ₫ sau phí. Hồ sơ hoàn tiền kèm rà soát sổ cần hai người duyệt.', trail: [['14/09', 'Lần thu thứ nhất', 'TXN-000362 · 931.000 ₫'], ['14/09', 'Lần thu thứ hai', 'TXN-000363 · 931.000 ₫'], ['15/09', 'Cả hai giao dịch đã về', 'STL-00203 · 1.845.614 ₫'], ['02/12', 'Chưa có chứng từ hoàn tiền', 'JNL-00373 · Đối chiếu sổ']], choices: ['Lập hồ sơ hoàn tiền và rà soát sổ'] },
  'VD-12': { shop: 'MCH-011', title: 'Shopee chưa trả tiền một đơn', party: 'Shopee', type: 'short', icon: 'wallet', amount: 753400, stage: 'proposed', approval: 1, evidence: 'record', description: 'Khoản tiền sàn đã quá hạn trong tình huống demo.', choices: ['Soạn hồ sơ tra soát Shopee', 'Yêu cầu bảng kê quyết toán'] },
  'VD-11': { shop: 'MCH-011', title: 'TikTok Shop phạt dù giao đúng hạn', party: 'TikTok Shop', type: 'short', icon: 'warning', amount: 410000, stage: 'monitoring', approval: 1, evidence: 'record', description: 'Hồ sơ đã bàn giao trong kịch bản demo. Theo dõi phản hồi và chứng từ kết quả.', choices: ['Tập hợp vận đơn và đề nghị rà soát khoản phạt'] },
  'VD-14': { shop: 'MCH-011', title: 'Hoa hồng sàn chưa ghi nhận trong sổ', party: 'Sổ kế toán', type: 'books', icon: 'book', amount: null, orders: [['ORD-00032', 'Áo khoác cardigan', 'TikTok Shop', 695000], ['ORD-00093', 'Áo linen tay ngắn, Áo khoác cardigan', 'TikTok Shop', 1217000], ['ORD-00325', 'Quần short kaki', 'TikTok Shop', 640000], ['ORD-00430', 'Áo linen tay ngắn, Quần short kaki', 'COD GHN', 1267000], ['ORD-00452', 'Túi vải canvas +2 món', 'COD GHN', 1662000], ['ORD-00480', 'Quần denim thẳng x2', 'Shopee', 1175000], ['ORD-00490', 'Túi vải canvas, Áo thun form rộng', 'Shopee', 874000], ['ORD-00493', 'Áo linen tay ngắn', 'Shopee', 751000], ['ORD-00650', 'Sơ mi oxford +2 món', 'TikTok Shop', 1817000]], stage: 'proposed', approval: 2, evidence: 'record', description: 'Có 9 đơn cần rà soát, tách biệt với trạng thái thu tiền.', choices: ['Soạn hồ sơ rà soát sổ'] },
  'VD-13': { shop: 'MCH-011', title: 'Các khoản quyết toán sàn còn trong hạn', party: 'Sàn thương mại điện tử', type: 'transit', icon: 'clock', amount: 3418200, stage: 'watch', approval: 0, evidence: 'record', description: 'Bốn đơn đang trong thời gian quyết toán của dữ liệu minh họa.' },
};

// Đường đi của đơn/khoản tiền cho bảng tóm tắt: [trạng thái đơn, [bước, tình trạng, ghi chú], chỗ kẹt]. Tình trạng: ok | bad | wait.
const flows = {
  'ORD-00047': ['Đã giao, J&T thu hộ 436.000 ₫', [['Giao hàng và thu tiền', 'ok', '03/09 · J&T thu 436.000 ₫'], ['J&T nộp lại tiền', 'bad', 'Hết hạn 15/09, chưa nộp'], ['Tiền về tài khoản', 'bad', 'Chưa thấy báo có đến 02/12']], 'Kẹt ở bước J&T nộp lại tiền thu hộ, đã quá hạn từ 15/09.'],
  'VD-02': ['Khách đã trả bằng ví MoMo', [['Khách thanh toán', 'ok', 'Đã ghi nhận trong đơn'], ['MoMo quyết toán', 'bad', 'Đã đến hạn, chưa trả'], ['Tiền về tài khoản', 'wait', 'Chờ MoMo quyết toán']], 'Kẹt ở bước MoMo quyết toán cho cửa hàng, đã đến hạn.'],
  'VD-01': ['Khách đã trả bằng thẻ, đã quyết toán', [['Khách thanh toán', 'ok', 'Đã ghi nhận trong đơn'], ['OnePay trừ phí', 'bad', 'Cao hơn mức trong hợp đồng'], ['Tiền về tài khoản', 'ok', 'Về thiếu đúng phần phí chênh']], 'Kẹt ở bước OnePay trừ phí: thu cao hơn hợp đồng 28.000 ₫.'],
  'VD-04': ['Đã thu tiền, chưa ghi đủ phí vào sổ', [['Thu tiền', 'ok', 'Đã về tài khoản'], ['Ghi phí cổng vào sổ', 'bad', '6 đơn chưa ghi nhận phí'], ['Kế toán đối chiếu sổ', 'wait', 'Cần 2 người duyệt']], 'Tiền không thiếu. Lệch nằm ở sổ: 6 đơn chưa ghi phí cổng.'],
  'DEMO-01': ['Tiền đã vào tài khoản, chưa gắn với đơn', [['Tiền vào tài khoản', 'ok', 'Có trên sao kê ngân hàng'], ['Gắn với đơn hàng', 'bad', 'Nội dung trùng nhiều đơn'], ['Ghi sổ', 'wait', 'Chờ xác định đơn']], 'Kẹt ở bước gắn khoản chuyển với đơn: nội dung chuyển trùng nhiều đơn.'],
  'ORD-02186': ['Đã giao, chờ GHTK nộp tiền thu hộ', [['Giao hàng và thu tiền', 'ok', '22/11 · GHTK thu 134.000 ₫'], ['GHTK nộp lại tiền', 'wait', 'Hạn dự kiến 03/12'], ['Tiền về tài khoản', 'wait', 'Chờ GHTK nộp']], 'Chưa có vấn đề. Còn trong hạn đến 03/12, Finora kiểm lại ngày 04/12.'],
  'VD-03': ['Khách đã trả, chờ VNPAY quyết toán', [['Khách thanh toán', 'ok', 'Đã ghi nhận trong đơn'], ['VNPAY quyết toán', 'wait', 'Dự kiến 03/12'], ['Tiền về tài khoản', 'wait', 'Chờ quyết toán']], 'Chưa có vấn đề. VNPAY dự kiến quyết toán ngày 03/12.'],
  'ORD-00373': ['Đã giao, khách bị thu hai lần', [['Khách trả lần 1', 'ok', '14/09 · TXN-000362 · 931.000 ₫'], ['Khách bị thu lần 2', 'bad', '14/09 · TXN-000363 · cùng số tiền'], ['Tiền về cửa hàng', 'ok', '15/09 · STL-00203 · 1.845.614 ₫'], ['Hoàn tiền cho khách', 'bad', 'Chưa có chứng từ hoàn']], 'Tiền của khách đang nằm ở cửa hàng, chưa có chứng từ hoàn lại 931.000 ₫.'],
  'VD-12': ['Sàn đã bán đơn, chưa trả tiền', [['Giao hàng', 'ok', 'Đơn đã hoàn tất'], ['Shopee quyết toán', 'bad', 'Quá hạn, chưa trả'], ['Tiền về tài khoản', 'wait', 'Chờ Shopee quyết toán']], 'Kẹt ở bước Shopee quyết toán cho cửa hàng, đã quá hạn.'],
  'VD-11': ['Đã giao đúng hạn, bị sàn phạt', [['Giao hàng đúng hạn', 'ok', 'Có vận đơn chứng minh'], ['TikTok Shop phạt', 'bad', 'Phạt dù giao đúng hạn'], ['Rà soát khoản phạt', 'wait', 'Đã bàn giao, chờ phản hồi']], 'Kẹt ở bước sàn tính phạt: giao đúng hạn nhưng vẫn bị phạt.'],
  'VD-14': ['Đã thu tiền, chưa ghi hoa hồng vào sổ', [['Thu tiền', 'ok', 'Đã về tài khoản'], ['Ghi hoa hồng sàn vào sổ', 'bad', '9 đơn chưa ghi nhận'], ['Kế toán đối chiếu sổ', 'wait', 'Cần 2 người duyệt']], 'Tiền không thiếu. Lệch nằm ở sổ: 9 đơn chưa ghi hoa hồng sàn.'],
  'VD-13': ['Đã giao, chờ sàn quyết toán', [['Giao hàng', 'ok', 'Đơn đã hoàn tất'], ['Sàn quyết toán', 'wait', 'Bốn đơn còn trong hạn'], ['Tiền về tài khoản', 'wait', 'Chờ quyết toán']], 'Chưa có vấn đề. Bốn đơn đang trong thời gian quyết toán.'],
};

const outcomeSamples = { 'MCH-018': { fees: 4100, days: 2 }, 'MCH-011': { fees: 40200, days: 2 } };

const channelColors = ['#E8531A', '#FF8A4C', '#FFB98A', '#3A2F29', '#7A6C62', '#B3A59A', '#DDD2C8'];

const cashNotes = {
  received: 'Đã vào tài khoản theo dữ liệu chốt',
  transit: 'Còn trong hạn, chưa cần làm gì',
  short: 'Quá hạn hoặc đã có bằng chứng nhận thiếu',
};
// Danh sách đơn nằm trong từng nhóm tiền (hiện khi rê chuột vào thẻ). Mỗi đơn: ngày giờ thanh toán, tóm tắt hóa đơn,
// phương thức, số tiền. Đang về / đang thiếu lấy từ dữ liệu đã có; "Đã nhận" chưa có danh sách đơn trong bản mẫu nên
// sinh cố định theo cửa hàng, tổng khớp đúng số đã nhận.
// bills: [ngày, giờ, tóm tắt hóa đơn, phương thức, ghi chú]
const bills = {
  'ORD-00047': ['03/09', '10:42', 'Gạo ST25 5kg, nước mắm, 3 món khác', 'COD · J&T'],
  'VD-02': ['27/11', '19:05', 'Combo hạt dinh dưỡng, mật ong rừng', 'Ví MoMo'],
  'VD-01': ['25/11', '14:20', 'Trà thảo mộc, bánh yến mạch', 'Thẻ · OnePay', 'Thiếu phần phí chênh'],
  'ORD-02186': ['22/11', '16:08', 'Rau củ hữu cơ, trứng gà ta', 'COD · GHTK'],
  'VD-03': ['30/11', '09:15', 'Bộ quà tặng organic', 'Thẻ · VNPAY'],
  'VD-12': ['18/11', '20:31', 'Áo khoác denim, quần jeans ống rộng', 'Shopee'],
  'VD-11': ['21/11', '11:47', 'Váy denim, thắt lưng da', 'TikTok Shop', 'Bị phạt dù giao đúng hạn'],
  'VD-13': ['28/11 – 01/12', '', '4 đơn sàn đang chờ quyết toán', 'Sàn thương mại điện tử'],
};
const productPools = {
  'MCH-018': ['Gạo ST25 5kg', 'Nước mắm cá cơm', 'Rau củ hữu cơ', 'Trứng gà ta', 'Mật ong rừng', 'Dầu ô liu', 'Hạt điều rang', 'Trà thảo mộc', 'Bánh yến mạch', 'Nấm rơm', 'Sữa hạt óc chó', 'Cà phê nguyên chất'],
  'MCH-011': ['Áo khoác denim', 'Quần jeans ống rộng', 'Váy denim', 'Áo sơ mi denim', 'Thắt lưng da', 'Túi tote canvas', 'Quần short jeans', 'Áo thun basic', 'Mũ bucket', 'Chân váy jeans'],
};

Finora.data.fixtures = { stores, cases, flows, outcomeSamples, channelColors, cashNotes, bills, productPools };
})(window.Finora);
