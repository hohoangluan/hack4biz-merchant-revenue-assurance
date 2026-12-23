# Làm sao để lời hơn, đông khách hơn và ROI cao nhất?

Tính ngày 22/12/2026. Sáu kế hoạch, mỗi kế hoạch chạy ba kịch bản và 5.000 tương lai ngẫu nhiên. Số gốc ở [growth-plans.json](growth-plans.json).

**Kết luận: đổi phí lấy dòng tiền.** Cho cửa hàng dùng AI miễn phí khi họ nhận tiền bán hàng về VPBank, mở kênh qua 100 đơn vị kế toán, và chỉ gọi AI khi quy tắc chưa đủ.

| Kịch bản cơ sở, ba năm | Kế hoạch trong BRD | Kế hoạch tăng trưởng | Thêm vay có đồng ý, giai đoạn sau |
|---|---:|---:|---:|
| **ROI** | 17,1% | **39,1%** | **49,5%** |
| **NPV** | +189,5 triệu | **+1.037 triệu** | **+1.407 triệu** |
| Hoàn vốn | 29,6 tháng | 24,0 tháng | 22,3 tháng |
| CapEx | 744 triệu | 789 triệu | 969 triệu |
| OpEx | 2.585 triệu | 3.556 triệu | 3.556 triệu |
| Cửa hàng hoạt động năm 3 | 4.400 | 6.400 | 6.400 |
| Cửa hàng dùng AI, bình quân tháng năm 3 | 264 | **3.091** | 3.091 |
| Cửa hàng nhận tiền về VPBank năm 3 | 1.540 | 2.880 | 2.880 |
| Khả năng có lãi trong 5.000 tương lai | 38% | 65% | 73% |

> Đây là kết quả của mô hình, không phải dự báo. Các đòn bẩy mới đều là **giả định của đội, chưa đo**. Số chính thức trong BRD vẫn là +189,5 triệu và ROI 17,1%.

## Vì sao đổi phí lấy dòng tiền?

Trong mô hình BRD, một cửa hàng mang lại cho VPBank 472.680 đồng mỗi năm:

| Nguồn | Đồng mỗi năm | Tỷ trọng |
|---|---:|---:|
| Biên vốn từ số dư tăng thêm khi nhận tiền về VPBank | 315.000 | 67% |
| Phí thanh toán | 86.400 | 18% |
| Phí thuê bao 99.000 đồng | 71.280 | 15% |

Phí thuê bao là phần nhỏ nhất, còn mô hình giả định số tháng trả phí chỉ bằng 6% số tháng hoạt động. Một cửa hàng chuyển dòng tiền đem lại 900.000 đồng biên vốn mỗi năm từ số dư. Nếu chỉ gọi AI khi quy tắc chưa đủ, chi phí AI cho cửa hàng đó khoảng 18.000 đồng mỗi năm: 10 hồ sơ mỗi tháng, bình quân 150 đồng một hồ sơ. BRD dự toán theo mức đầy đủ là 1.000 đồng một hồ sơ.

Thị trường cũng đang đi hướng này:

- [Techcombank](https://techcombank.com/thong-tin/thong-bao/tang-mien-phi-goi-giai-phap-phan-mem-ban-hang-danh-rieng-cho-ho-kinh-doanh) tặng gói phần mềm bán hàng MISA niêm yết 1 triệu đồng. Điều kiện: tiền từ phần mềm chỉ về tài khoản Techcombank. Trang ghi thời hạn 24/06 đến 31/12/2026, nhưng cũng có dòng "đã hết hạn".
- HDBank miễn phí 14 tháng ứng dụng quản lý bán hàng cho 35.000 hộ kinh doanh đăng ký đầu tiên, theo [Tuổi Trẻ, 04/06/2026](https://tuoitre.vn/ho-kinh-doanh-het-ghi-chep-thu-cong-chuyen-sang-quan-ly-dong-tien-tren-nen-tang-so-20260603224956376.htm).

Hai chương trình này dành cho hộ kinh doanh, không cùng tệp SME của Finora, và không công bố số khách chuyển tiền. Chúng cho thấy cách làm, không chứng minh con số 10 điểm.

## Từng đòn bẩy đóng góp bao nhiêu?

Cộng dồn từ trên xuống, kịch bản cơ sở.

| Bước | NPV, triệu | ROI | Cửa hàng dùng AI | Khả năng có lãi |
|---|---:|---:|---:|---:|
| Kế hoạch trong BRD | 189,5 | 17,1% | 264 | 38% |
| 1. Chỉ gọi AI khi quy tắc chưa đủ | 228,1 | 18,9% | 264 | 40% |
| 2. AI miễn phí khi nhận tiền về VPBank | 340,3 | 23,2% | 2.125 | 42% |
| 3. Từ 50 lên 75 đơn vị kế toán | 688,4 | 32,1% | 2.608 | 56% |
| 4. Lên 100 đơn vị kế toán | 1.036,5 | 39,1% | 3.091 | 65% |
| 5. Vay vốn lưu động có đồng ý riêng | 1.406,9 | 49,5% | 3.091 | 73% |

- **Bước 1** làm bước 2 rẻ đi. AI rẻ hơn thì tặng được cho nhiều người hơn. Cách làm ở [chọn mô hình theo độ khó](model-tiers.md).
- **Bước 2** mở AI cho nhiều cửa hàng nhất: theo mô hình, số cửa hàng được dùng AI tăng tám lần.
- **Bước 3 và 4** tăng lợi nhuận mạnh nhất, vì chi phí cố định chia cho nhiều cửa hàng hơn.
- **Bước 5** chỉ làm sau. BRD để cấp tín dụng ngoài MVP. Chủ cửa hàng phải đồng ý riêng, và VPBank thẩm định như mọi khoản vay.

Nếu làm bước 5 nhưng vẫn thu phí AI của mọi người, ROI là 45,0% và chỉ có 384 cửa hàng dùng AI. Ưu đãi miễn phí vừa lời hơn, vừa đông hơn.

## Khi nào kế hoạch này thua?

**Ưu đãi phải kéo thêm được cửa hàng mới chuyển tiền.** Với 100 đơn vị kế toán, ưu đãi phải kéo thêm 6,3 điểm phần trăm, từ 35% lên khoảng 41%, thì mới lợi hơn việc tiếp tục thu phí AI. Với 50 đơn vị, mức này là 6,7 điểm. Kéo được ít hơn thì NPV vẫn dương nhưng thua phương án thu phí.

| Tỷ lệ chuyển tăng thêm, 100 đơn vị kế toán | 0 điểm | 5 điểm | 10 điểm, giả định | 15 điểm |
|---|---:|---:|---:|---:|
| NPV, triệu | 536 | 786 | 1.037 | 1.287 |
| ROI | 24% | 32% | 39% | 47% |

**Phải ký được đủ đơn vị kế toán.** Đã chi cho 100 mà chỉ ký được 25 thì NPV âm 236 triệu đồng, dù ROI chưa chiết khấu vẫn là 1%.

| Số đơn vị ký được trên mục tiêu 100 | 0 | 25 | 50 | 75 | 100 |
|---|---:|---:|---:|---:|---:|
| NPV, triệu | −697 | −236 | 225 | 631 | 1.037 |
| ROI | −20% | 1% | 18% | 30% | 39% |

**Trong bốn chuyện xấu đã thử riêng từng việc, NPV vẫn dương.** Đây là NPV cơ sở của kế hoạch tăng trưởng:

| Chuyện xấu | NPV, triệu | ROI |
|---|---:|---:|
| Chỉ ký được 50 trên 100 đơn vị kế toán | 225 | 18,1% |
| Ưu đãi không kéo thêm được ai | 536 | 24,1% |
| Số dư tăng thêm thấp hơn một phần năm | 343 | 18,2% |
| Mọi chi phí cao hơn một phần năm | 320 | 15,9% |
| Cùng lúc: ký 75 đơn vị, ưu đãi hiệu quả một nửa, số dư thấp hơn một phần mười | 152 | 13,8% |

**Thị trường yếu thì dừng sớm, mất 180 triệu.** Kịch bản thấp chỉ giảm 10% công, dưới ngưỡng 20% của đợt thử ở BRD 11.7, nên theo luật của kế hoạch sẽ không đi tiếp. Nếu vẫn cố triển khai đủ ba năm thì lỗ 2,1 tỷ đồng. Đã thử bỏ hết người vận hành, máy chủ và phần hoàn thiện, chỉ giữ tiền thử: với giả định của kịch bản thấp, NPV vẫn âm khoảng 197 triệu. Đợt thử chỉ có 12 cửa hàng nên vẫn có thể cho qua nhầm. Trong 5.000 tương lai, một phần mười xấu nhất lỗ từ 603 triệu đồng trở lên. NPV ở mức giữa là +304 triệu và ROI 19%, thấp hơn kịch bản cơ sở. Vì vậy không giải ngân một lần.

## Chi theo từng cửa

| Cửa | Chi thêm | Điều phải thấy trước khi đi tiếp | Nếu không đạt |
|---|---:|---|---|
| 1. Thử 8 tuần, 12 SME | 180 triệu | Đạt ngưỡng ở BRD 11.7. Đơn vị kế toán đầu tiên đồng ý thử | Dừng, chỉ mất 180 triệu |
| 2. Ra mắt với 50 đơn vị kế toán | 654 triệu | Nhóm được tặng AI chuyển dòng tiền nhiều hơn nhóm đối chứng ít nhất 7 điểm | Bỏ ưu đãi, quay về thu phí 99.000 đồng |
| 3. Mở lên 100 đơn vị | Theo số ký được | Đã ký trên 50 đơn vị và mỗi đơn vị mang ít nhất 40 cửa hàng | Giữ quy mô 50 |
| 4. Vay vốn lưu động | 180 triệu | Có đồng ý riêng, bộ phận rủi ro duyệt, đủ sáu tháng dữ liệu | Không làm |

Mẫu 12 SME quá nhỏ để đo tỷ lệ chuyển. Con số 7 điểm chỉ đo được ở cửa 2, với nhóm đối chứng.

## Ba điều không đổi

1. **Khuyến nghị kênh vẫn trung lập.** Kênh khác rẻ hơn thì Finora vẫn nói kênh đó rẻ hơn. Ưu đãi hiện rõ là ưu đãi của VPBank.
2. **Bản Cơ bản vẫn miễn phí cho mọi người**, kể cả khi nhận tiền ở ngân hàng khác.
3. **Không lấy phần trăm trên tiền khách, tiền đang về hay tiền đòi lại.**

## Cách tính

Mô hình lấy nguyên các đầu vào của [mô hình tài chính](../submission/financial-model.xlsx) và kiểm khớp NPV đã công bố ở kịch bản cơ sở của phương án 50 đối tác, nếu lệch thì lệnh dừng. Kịch bản cao trong mô phỏng này giữ 50 đối tác và tăng chi phí theo quy mô, nên khác kịch bản cao trong mô hình tài chính.

| Giả định thêm | Thấp | Cơ sở | Cao |
|---|---:|---:|---:|
| Tỷ lệ đơn vị kế toán ký được so với mục tiêu | 20% | 100% | 100% |
| Tỷ lệ chuyển dòng tiền tăng thêm nhờ ưu đãi | 0 điểm | 10 điểm | 15 điểm |
| Cửa hàng vay thêm | 0% | 3% | 6% |
| Dư nợ bình quân mỗi khoản, triệu đồng | 50 | 100 | 150 |
| Biên lãi vay sau vốn, tổn thất, vận hành và vốn rủi ro | 0,5% | 2% | 3% |

- Cửa hàng chuyển tiền chỉ vì ưu đãi được tính 70% số dư bình thường.
- Chi phí AI 500 đồng mỗi hồ sơ. Quy tắc giải được 7 trên 10 hồ sơ, nên tính bình quân 150 đồng. Tỷ lệ 7 trên 10 là giả định. Trên dữ liệu của đề, quy tắc xác nhận được nguyên nhân của 546 trên 550 hồ sơ.
- Người vận hành và máy chủ tăng theo số cửa hàng khi vượt 4.400. Chi phí điều phối tăng theo số đơn vị kế toán.
- Thêm một tháng công cho ưu đãi, bốn tháng công cho phần vay.
- 5.000 tương lai rút ngẫu nhiên từng đầu vào giữa mức thấp và cao, đỉnh ở mức cơ sở, các đầu vào độc lập với nhau. Mọi kế hoạch dùng cùng bộ tương lai.

```bash
python -B scripts/growth_plans.py --write
```
