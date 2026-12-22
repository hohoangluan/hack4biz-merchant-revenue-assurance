# Mọi hồ sơ đều có hành động, người phụ trách và mức duyệt

**Kết luận.** 2.400 đơn của Ban tổ chức sinh 550 hồ sơ. Cả 550 hồ sơ có một hành động theo quy tắc, một nhóm phụ trách và số chữ ký cần có. 219 hồ sơ là tiền còn trong hạn, chỉ hẹn kiểm lại. 331 hồ sơ còn lại cần tra soát, hoàn khách, sửa sổ hoặc xin chứng từ.

## Từ đơn đến khuyến nghị

| Bước | Kết quả |
|---|---:|
| Đơn có số tiền và ngày dự kiến nhận | 2.318/2.400 |
| Đơn chưa dự báo được, có ghi lý do | 82/2.400 |
| Đơn có kết luận về tiền, sổ và mã nguyên nhân | 2.400/2.400 |
| Hồ sơ có hành động, nhóm phụ trách và mức duyệt | 550/550 |
| Cửa hàng có khuyến nghị cho mọi kênh, kèm câu trả lời về VPBank | 40/40 |
| Kênh bán được xét | 99 |

## Theo hành động

| Hành động theo quy tắc | Hồ sơ | Số tiền đề nghị, đồng | 0 chữ ký | 1 chữ ký | 2 chữ ký |
|---|---:|---:|---:|---:|---:|
| Tra soát đối tác | 50 | 29.400.557 | 0 | 41 | 9 |
| Nhắc khách trả nốt | 18 | 1.894.000 | 0 | 18 | 0 |
| Hoàn tiền khách | 30 | 17.890.000 | 0 | 0 | 30 |
| Sửa sổ | 128 | 38.745.642 | 0 | 0 | 128 |
| Xin chứng từ, 0 đồng | 105 | 0 | 0 | 105 | 0 |
| Hẹn kiểm lại | 219 | 0 | 219 | 0 | 0 |

Số tiền sửa sổ là giá trị bút toán cần sửa, không phải tiền thu hồi. Hồ sơ xin chứng từ mang giá trị 0 đồng vì chưa đủ căn cứ để đòi hay trả. Khi nạp chứng từ mới, quy tắc tính lại hành động.

## Theo nguyên nhân

| Mã chính | Hồ sơ | Hành động |
|---|---:|---|
| `IN_TRANSIT` | 219 | Hẹn kiểm lại 219 |
| `COD_NOT_REMITTED` | 25 | Tra soát đối tác 25 |
| `SETTLEMENT_LATE` | 25 | Tra soát đối tác 25 |
| `FEE_NOT_ACCRUED` | 24 | Sửa sổ 24 |
| `COMMISSION_NOT_ACCRUED` | 20 | Sửa sổ 20 |
| `TRANSFER_UNMATCHED` | 20 | Sửa sổ 20 |
| `PARTIAL_PAYMENT` | 18 | Nhắc khách trả nốt 18 |
| `REFUND_NOT_SYNCED` | 18 | Sửa sổ 18 |
| `CANCEL_NOT_REFUNDED` | 15 | Hoàn tiền khách 15 |
| `CASH_DRAWER_SHORT` | 15 | Xin chứng từ, 0 đồng 15 |
| `CHARGEBACK` | 15 | Xin chứng từ, 0 đồng 15 |
| `DUPLICATE_CAPTURE` | 15 | Hoàn tiền khách 15 |
| `FALSE_PAYMENT_SUCCESS` | 15 | Xin chứng từ, 0 đồng 15 |
| `FEE_OVERCHARGE` | 15 | Xin chứng từ, 0 đồng 15 |
| `PAYOUT_NETTING` | 15 | Xin chứng từ, 0 đồng 15 |
| `PLATFORM_SUBSIDY_MISSING` | 15 | Sửa sổ 15 |
| `PROVIDER_HOLD` | 15 | Xin chứng từ, 0 đồng 15 |
| `SHIPPING_OMITTED` | 15 | Xin chứng từ, 0 đồng 15 |
| `STALE_FEE_SCHEDULE` | 13 | Sửa sổ 13 |
| `WITHHOLDING_NOT_ACCRUED` | 10 | Sửa sổ 10 |
| `ORDER_MAPPING_ERROR` | 8 | Sửa sổ 8 |

## Phạm vi của phép kiểm

- Bảng cho biết hành động do **quy tắc** chọn tại mốc chốt 02/12/2026. Đây cũng là phương án dùng khi AI lỗi.
- Bảng không chứng minh hai Agent AI đã chạy trên mọi hồ sơ. Kết quả với AI thật nằm ở [báo cáo đánh giá](../submission/evaluation.md).
- Số chữ ký tính theo từng hồ sơ. Khi các hồ sơ liên quan cộng lại vượt 1.000.000 đồng, hệ thống yêu cầu hai người (R08).
- Chữ ký chỉ có sau khi người có tên duyệt. Chưa hồ sơ nào trong bảng được coi là đã duyệt hoặc đã thu tiền.

Danh sách 550 hồ sơ: [case-coverage.csv](case-coverage.csv). Chạy lại: `python -B scripts/case_coverage.py --write`.
