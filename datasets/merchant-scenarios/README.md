# Finora · Tình huống đối soát mở rộng

**Kết quả sau khi sửa.** [Bản kiểm thử với AI và Gemini Decision 2](../../docs/reviews/finora-2026-12-17/product-upgrades.md) đạt 52/52 đáp án cố định. Bản `results.csv` ban đầu và các bảng dưới đây ghi lại những lỗi đã dùng để thiết kế bản sửa. Dùng `python -B -m scripts.merchant_scenarios.verify_ai --live` để kiểm tra lại mà vẫn giữ nguyên tệp gốc.

**52 tình huống, 56 đơn, 4 cửa hàng mô phỏng.** Bộ này kiểm tra những quyết định có thể khiến kế toán hoàn nhầm, đòi tiền hai lần, bỏ sót tiền đã thu hoặc quy sai chênh lệch cho một đơn. Mốc chốt là 23:59:59 ngày 02/12/2026, giờ Việt Nam. Số tiền trong CSV là VND nguyên.

Mở [results.csv](results.csv) và lọc `REVIEW` hoặc `GAP`. Mỗi dòng có tình huống, mã đơn, mã lô, kỳ vọng, kết quả quan sát, đề xuất và số liệu từ chứng từ. Để xem trực tiếp tiền đến từ đâu, mở [chi tiết quyết toán](package/data/settlement_lines.csv), [lô](package/data/settlements.csv) và [sao kê](package/data/bank_statement.csv). Nối trong cùng cửa hàng bằng `settlement_id`, sau đó bằng `bank_reference` với `end_to_end_id`.

## Năm ca nên xem trước

| Ca | Chứng từ và cách tính độc lập | Finora khi kiểm tra ngày 14/12/2026 |
|---|---|---|
| P01 · ORD-80001 | Hai giao dịch QR khác mã, 240.000 + 360.000 = 600.000 đ, vừa đủ giá đơn. | Ghi nhận đủ tiền về, đồng thời đề xuất hoàn nhầm 360.000 đ. |
| R02 · ORD-80008 | Khách bị thu thừa 931.000 đ. Đã hoàn 300.000 đ cho đúng lần thu, còn 631.000 đ. | Vẫn đề xuất 931.000 đ. R03 đã hoàn đủ nhưng cũng gặp lỗi này. |
| R08 · ORD-80014 | Đơn hủy đã thu 923.000 đ, hoàn 300.000 đ. Vẫn còn nghĩa vụ 623.000 đ với khách. | Không còn đề xuất hoàn. |
| B06 · STL-80025 | Hai đơn 420.000 và 180.000 đ. Lô 600.000 đ chỉ nhận 573.000 đ. Cần xác minh 27.000 đ ở cấp lô. | Hai đơn đều khớp theo chi tiết. Thiếu kết quả chỉ rõ phần lệch ở cấp lô. |
| C03 và C04 · ORD-80034 và ORD-80035 | Cả hai ticket đều đã đóng. C03 nhận 501.200 đ ngày 05/11, C04 vẫn chưa nhận 511.050 đ. | Phân biệt đúng khoản về sau với khoản còn mở. Chưa có bằng chứng hành động nào làm tiền về. |

Ưu tiên sửa bước tính tiền còn phải hoàn trước khi tạo đề xuất. Tiếp đến là kiểm tra tổng chi tiết, tiêu đề lô và tổng sao kê có dấu. B10 có hai chênh lệch triệt tiêu nhau nên chỉ so tổng cuối sẽ bỏ sót. Với M03, C02 đã yêu cầu xác minh phần dư nhưng số còn thiếu vẫn bằng 0 thay vì 50.000 đ.

## Độ phủ đo trên chứng từ

[coverage.csv](coverage.csv) đếm riêng gói BTC và phần thêm. Có **16 điều kiện trước đây bằng 0** trong các chỉ tiêu đã đo. Các điều kiện có thể cùng xuất hiện trên một đơn. Ví dụ một đơn vừa hủy vừa có hai lần hoàn. Bộ này gồm 28 ca thử thách, 16 ca đối chứng hoặc kiểm tra biên, 5 ca lịch sử và 3 ca cơ sở. Một số ca cố ý lặp lại hành vi đã có để phát hiện lỗi sau khi sửa.

| Nhóm | Mục đích | Đạt | Cần xem lại | Thiếu kết quả cấp lô |
|---|---|---:|---:|---:|
| P01–P06 | Trả nhiều phần, nhiều phương thức, thông báo lặp, thu vượt | 2 | 4 | 0 |
| R01–R12 | Thu trùng, hủy đơn, hoàn nhiều đợt, chờ, thất bại, bù trừ hết | 2 | 10 | 0 |
| B01–B11 | Báo có thiếu hoặc dư, chia đợt, đảo giao dịch, khoản chung kỳ | 2 | 3 | 6 |
| C01–C10 | Thu hộ, hạn trả, ticket, lịch sử và phí kỳ | 9 | 0 | 1 |
| F01–F07 | Đổi biểu phí, phí kép, quỹ thừa, sai số kiểm kê, hai đơn đồng hạng | 5 | 2 | 0 |
| M01–M04 | Phạt, hoa hồng, phí và trợ giá sàn | 3 | 1 | 0 |
| A01–A02 | Một và hai người duyệt ở biên 1.000.000 đ | 2 | 0 | 0 |
| **Tổng** | | **25** | **20** | **7** |

Đây là các phép thử có chủ đích trên C02, đề xuất C05, yêu cầu duyệt và lịch sử C14, với AI tắt. Không suy ra độ chính xác toàn hệ thống, tần suất ngoài đời hoặc hiệu quả thu hồi. C14 được kiểm tra trên lịch sử 31/10 đối chiếu ngày 02/12. Chỉ dùng lịch sử trong phạm vi cửa hàng để gợi ý chứng từ và bước kiểm tra. Ticket đóng hay một khoản tiền về muộn đều chưa chứng minh hiệu quả can thiệp.

- **PASS** khi đúng tiêu chí riêng trong [expected.csv](expected.csv). Ví dụ F03 đo hai nghĩa vụ ở C02. Đề xuất đầu tiên của C05 có thể chỉ xử lý một khoản.
- **REVIEW** khi đầu ra khác kỳ vọng, kể cả trường hợp số tiền đúng nhưng giải thích sai như B08. Cần kiểm tra nghiệp vụ và giả định trước khi sửa.
- **GAP** khi chưa có phát hiện thể hiện các chênh lệch ở cấp lô. Với B05, Finora đã gắn cờ ghép mơ hồ nhưng vẫn đề xuất truy cả 780.000 đ thay vì xác minh 30.000 đ. Phép trừ do bộ đánh giá tự tính được ghi riêng trong `observed`.

## Quy ước đọc đáp án

[Chỉ mục](index.csv) ánh xạ ca sang đơn và lô. [Đáp án](expected.csv) được viết độc lập với mã Finora. [Kết quả](results.csv) ghép hai tệp này với đầu ra của hệ thống. Cả ba nằm ngoài [gói đầu vào](package/data/_manifest.json). Các ID cách nhau bằng `|`. Mỗi bộ ba trong `evidence_lines_header_bank` lần lượt là tổng chi tiết, tiêu đề lô và tiền ròng trên sao kê.

| `check` | `expected_vnd` | `secondary_vnd` nếu có |
|---|---|---|
| receipt, late_receipt | Tiền ròng đã nhận | |
| refund, pending | Nghĩa vụ với khách còn lại sau hoàn thành công | Với pending, giá trị được phép đề xuất hoàn thêm bằng 0 |
| netted, balanced | Chênh lệch còn lại | |
| batch | Tiêu đề trừ tiền ròng sao kê | Tổng chi tiết trừ tiêu đề |
| reversal, claim_payout, claim_cod, open_history, wait | Tiền cần kiểm tra, truy hoặc chờ theo tiêu chí | |
| period | Chi phí chung kỳ | Tổng tiền của các đơn trước chi phí chung |
| fee | Tiền hợp đồng sau phí | Phí xử lý |
| shipping_fee, penalty_fee | Thiếu tiền giao hàng hoặc khoản phạt cần xác minh | Phí bị thu vượt |
| drawer, drawer_tie | Quỹ dự kiến trừ thực đếm. Âm là dư | |
| commission | Hoa hồng cần ghi sổ | Khoản phạt cần xác minh |
| subsidy | Trợ giá chưa thấy trong quyết toán | |
| one_approver, two_approvers | Số tiền xét duyệt | |

Không cộng các cột này để báo cáo thất thoát. Một số tiền là quyền lợi của khách, một số là tiền chờ về, khoản cần ghi sổ hoặc số tiền cần xác minh.

## Chạy lại từ thư mục gốc

Gói nhỏ đã có sẵn. Python 3.11 trở lên chạy được bộ đánh giá độc lập với ba máy chủ, dùng bộ nhớ tạm và tắt mô hình.

```powershell
python -B -m scripts.merchant_scenarios.evaluate
python -B -m pytest -q tests/backend/evaluation/test_merchant_scenarios.py
```

Để tạo lại dữ liệu và bản ghép, cần gói BTC đã giải nén theo [README dự án](../../README.md). Lệnh sau kiểm tra số dòng và MD5 của 18 CSV nguồn. Bỏ `--combined` nếu chỉ cần tạo lại gói nhỏ.

```powershell
python -B -m scripts.merchant_scenarios.build --combined
python -B -m scripts.merchant_scenarios.coverage
python -B -m scripts.merchant_scenarios.evaluate
$env:PYTHONPATH = "src"
python -B -m backend.cli run --data var/merchant-scenarios/combined --out var/merchant-scenarios/analysis
```

Bản ghép có 2.456 đơn và 44 cửa hàng trong `var/merchant-scenarios/combined`, thư mục tạm được Git bỏ qua. Đọc `analysis/summary.json` và `analysis/releases/MCH-901.json` trong cùng thư mục cha. Đã đối chiếu 40 cửa hàng gốc trước và sau ghép. Trạng thái đơn, phát hiện, nghĩa vụ, phân loại sao kê, phân bổ và tác vụ xác minh đều giữ nguyên. Chế độ demo và phân quyền cửa hàng hiện tại vẫn giữ cấu hình cũ. Dùng bản gốc khi báo cáo kết quả bắt buộc của BTC.

## Nguồn và giả định

Quy định ở [đề thi, mục 4–5](../../docs/competition/H4B%20S1_Round%202_Topic%202_Case.pdf) cho phép bổ sung kịch bản mô phỏng khi nêu nguồn và mục đích. Các cơ chế tham khảo bên dưới dùng để chọn ca, xem ngày 14/12/2026.

- [Square về thanh toán nhiều phần](https://developer.squareup.com/docs/commerce/scenarios/split-online-payment) gợi ý P01–P03. [Stripe về sự kiện lặp](https://docs.stripe.com/webhooks) gợi ý P05 và R07.
- [Stripe về vòng đời hoàn tiền](https://docs.stripe.com/refunds) gợi ý R02–R12. [Báo cáo đối soát lô của Stripe](https://docs.stripe.com/reports/payout-reconciliation) là cơ sở cho việc so chi tiết lô và khoản chuyển tiền. Các mức sai lệch, số lần chuyển và đảo tiền trong B01–B10 do nhóm giả lập.
- [GHN về đối soát COD](https://ghn.vn/blogs/thong-tin-giao-hang/doi-soat-van-chuyen-la-gi-giai-dap-thac-mac-ve-doi-soat-cod) gợi ý tách số thu hộ, khoản bị trừ và tiền về. Phí và ngày hẹn lấy theo hợp đồng sandbox.

Toàn bộ giao dịch thêm do [catalog.py](../../scripts/merchant_scenarios/catalog.py) mô phỏng. Tên nhà cung cấp chỉ là nhãn sandbox. Tệp tài khoản, mã số thuế và tên khách mới là giả. [Trình tạo](../../scripts/merchant_scenarios/build.py) dùng lược đồ và ba bảng tham chiếu chung của BTC, các dòng hợp đồng thích hợp của MCH-010 với mã hợp đồng và mã cửa hàng mới, cùng bản tóm tắt dịch vụ VPBank có sẵn. Gói mới chỉ có hộ kinh doanh. Phụ lục A và hợp đồng sandbox chi phối cách tính phí, ngày làm việc, trợ giá và ân hạn. Ca A01–A02 kiểm tra quy tắc duyệt nội bộ C11 của Finora.

Những giả định bổ sung sau đây thuộc riêng bộ thử.

- Giao dịch có cùng cửa hàng, nhà cung cấp và mã giao dịch là một lần thu. Tương tự cho mã hoàn. Các khoản hoàn gắn đúng lần thu cuối. Chỉ trạng thái `completed` làm giảm nghĩa vụ. Với `pending`, cần chờ hoặc xác minh trước khi tạo yêu cầu mới. Giữ nguyên phí thu ban đầu.
- R12 có lô đã quyết toán với tổng ròng 0, để trống tham chiếu và thời gian chuyển ngân hàng. Các khoản đảo dùng cùng tham chiếu với lần chuyển gốc và mã dòng ngân hàng riêng. Ca B03 và B10 cố tình đưa sai tổng vào tiêu đề. F05 cố tình sai cột chênh lệch quỹ.
- Sổ kế toán mô phỏng ghi theo chi tiết quyết toán. Khoản chênh cấp lô, chi phí chung và tiền thừa quỹ chờ xác minh riêng. Không tự gán cho khách. Tiền khách thừa chưa xử lý được theo dõi ở 3387. Đây là quy ước thử nghiệm của sandbox.
- Khi thêm ca, sửa [catalog.py](../../scripts/merchant_scenarios/catalog.py) và [expected.csv](expected.csv) độc lập, giữ ổn định thứ tự ca cũ, chạy lại các lệnh trên và cập nhật các kiểm thử số lượng. Không cho Agent đọc trước đáp án hoặc kết quả trong lúc đo.
