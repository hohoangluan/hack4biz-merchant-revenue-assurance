# Đặt Finora ở đâu, tốn bao nhiêu, phương án nào tốt nhất?

Tính ngày 22/12/2026 từ [mô hình tài chính](../submission/financial-model.xlsx). Thử **18 cách triển khai** và **864 kế hoạch**, mỗi kế hoạch qua 9 tình huống thị trường, tổng cộng 7.776 lượt tính. AWS chỉ được so sánh, chưa dựng.

**Kết luận**

1. **Tốt nhất: đặt trên nền tảng sẵn có của VPBank.** CapEx 744 triệu đồng, OpEx ba năm 2.585 triệu, NPV cơ sở +189,5 triệu, ROI 17,1%, hoàn vốn 29,6 tháng.
2. **Dự phòng: cloud trong nước, cấu hình gọn, dùng chung tường lửa và nhật ký của ngân hàng.** NPV cơ sở +95,2 triệu, ROI 13,6%.
3. **Mốc quyết định: tiền hạ tầng phải dưới khoảng 12,6 triệu đồng mỗi tháng.** Vượt mốc này, NPV cơ sở âm. AWS, Azure, Oracle và tự mua máy đều chưa đạt ở kế hoạch hiện tại.
4. **Cách tăng cả lợi nhuận lẫn khách dùng: miễn phí AI cho cửa hàng nhận tiền về VPBank.** Có lợi nếu tỷ lệ chuyển dòng tiền tăng từ 35% lên trên 44%, hoặc 41% khi chỉ gọi AI cho hồ sơ khó. [Kế hoạch tăng trưởng](growth-plans.md) ghép thêm đòn bẩy đối tác: ROI cơ sở 39,1%.

> Kịch bản thấp lỗ ở **mọi** phương án. Chọn cloud không cứu được nhu cầu yếu. Vì vậy chỉ xin 180 triệu đồng để thử trước.

## Có được đặt trên AWS không?

**Luật không cấm, nhưng điều kiện nặng.** Với dữ liệu khách hàng, ngân hàng phải làm đủ các việc dưới đây trước khi dùng cloud, và cloud nước ngoài có thêm nghĩa vụ.

| Việc | Cloud trong nước | Cloud nước ngoài | Căn cứ |
|---|---|---|---|
| Đánh giá rủi ro, phân loại hoạt động, phương án dự phòng | Có | Có | [Thông tư 09/2020](https://caselaw.vn/van-ban-phap-luat/thong-tu-09-2020-tt-nhnn-an-toan-he-thong-thong-tin-hoat-dong-ngan-hang-dwr85), Điều 33 |
| Nhà cung cấp là doanh nghiệp, có chứng nhận an toàn quốc tế, hạ tầng đáp ứng luật Việt Nam | Có | Có, khó chứng minh hơn | Điều 34 |
| Hợp đồng: trả và xóa dữ liệu, thời gian ngừng tối đa, kiểm toán độc lập hằng năm | Có | Có | Điều 35 |
| Công khai thành phố, quốc gia đặt trung tâm dữ liệu ngoài Việt Nam | Không áp dụng | Có | Điều 35 |
| Hồ sơ đánh giá tác động chuyển dữ liệu cá nhân ra nước ngoài | Không, nếu mô hình AI cũng ở trong nước | Có | Luật 91/2025, Nghị định 356/2025 |
| Lưu dữ liệu người dùng tại Việt Nam | Đạt | Cần thêm bản lưu trong nước hoặc ý kiến pháp lý | Luật An ninh mạng 116/2025 |

Bản thi gọi mô hình AI qua cổng ngoài Việt Nam, nên **chỉ chạy dữ liệu mô phỏng**. Đặt máy chủ trong nước chưa đủ: phần AI cũng cần hợp đồng hoặc mô hình trong nước. Đội chưa có ý kiến luật sư.

**VPBank đã dùng AWS.** Ngân hàng chuyển [28 ứng dụng lên AWS trong 11 tháng và đặt dự phòng thảm họa cho 78 hệ thống](https://aws.amazon.com/solutions/case-studies/vpbank-migration-case-study/). Bài viết không nêu vùng đặt máy và loại dữ liệu. Nghĩa là "nền tảng VPBank" trong bảng dưới có thể chính là AWS mà ngân hàng đã duyệt. Khi đó Finora dùng chung hợp đồng, tường lửa và giám sát có sẵn, thay vì tự thuê AWS riêng như các dòng "AWS" trong bảng.

## Mười tám cách triển khai

Mỗi cloud được tính với hai cỡ máy và hai cách dùng nền chung.

- **Gọn:** máy 2 CPU, 4 GB. **Lớn:** máy 4 CPU, 16 GB. Cả hai có hai máy ứng dụng, cơ sở dữ liệu có bản dự phòng, bản sao ở địa điểm thứ hai và khu kiểm thử. [Số đo năng lực](capacity.md) cho thấy cỡ gọn đủ sức tính cho kịch bản cơ sở.
- **Chung:** dùng tường lửa và hệ thống nhật ký ngân hàng đã có. **Riêng:** tự trả hai phần đó.

Đơn vị triệu đồng. CapEx và OpEx tính ba năm, OpEx gồm 45 triệu chi thử nghiệm.

| Phương án | Hạ tầng mỗi tháng | CapEx | OpEx | NPV cơ sở | ROI cơ sở | Hoàn vốn | Chi/thu năm 3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Nền tảng VPBank** | 6,0 | 744 | 2.585 | **+189,5** | 17,1% | 29,6 tháng | 49% |
| **GreenNode gọn, chung** | 7,4 | 799 | 2.634 | **+95,2** | 13,6% | 30,7 tháng | 49% |
| AWS Singapore gọn, chung | 12,4 | 909 | 2.815 | −159,5 | 4,7% | 33,9 tháng | 52% |
| Oracle gọn, chung | 12,5 | 909 | 2.818 | −162,1 | 4,6% | 33,9 tháng | 52% |
| GreenNode gọn, riêng | 15,1 | 854 | 2.911 | −181,5 | 3,6% | 34,3 tháng | 54% |
| GreenNode lớn, chung | 21,5 | 799 | 3.143 | −312,3 | −1,1% | Chưa | 57% |
| Azure Singapore gọn, chung | 19,8 | 909 | 3.082 | −373,5 | −2,3% | Chưa | 57% |
| Oracle gọn, riêng | 20,2 | 964 | 3.095 | −439,1 | −3,9% | Chưa | 57% |
| AWS gọn, riêng | 20,2 | 964 | 3.096 | −439,5 | −3,9% | Chưa | 57% |
| Oracle lớn, chung | 25,6 | 909 | 3.291 | −540,3 | −7,1% | Chưa | 60% |
| Azure gọn, riêng | 27,9 | 964 | 3.372 | −660,5 | −10,1% | Chưa | 61% |
| GreenNode lớn, riêng | 43,4 | 854 | 3.933 | −999,7 | −18,5% | Chưa | 70% |
| Oracle lớn, riêng | 45,8 | 964 | 4.017 | −1.177,3 | −21,7% | Chưa | 72% |
| AWS lớn, chung | 50,1 | 909 | 4.173 | −1.247,0 | −23,3% | Chưa | 74% |
| Azure lớn, chung | 52,6 | 909 | 4.263 | −1.318,7 | −24,6% | Chưa | 75% |
| Tự mua máy chủ | 34,5 | 1.700 | 3.611 | −1.588,1 | −26,6% | Chưa | 65% |
| AWS lớn, riêng | 78,1 | 964 | 5.181 | −2.108,5 | −36,5% | Chưa | 90% |
| Azure lớn, riêng | 81,4 | 964 | 5.300 | −2.204,3 | −37,7% | Chưa | 92% |

Kịch bản thấp và cao của ba phương án đáng xét:

| Phương án | NPV thấp | ROI thấp | NPV cao | ROI cao | Hoàn vốn ở kịch bản cao |
|---|---:|---:|---:|---:|---:|
| Nền tảng VPBank | −1.918,0 | −92,3% | 14.261,2 | 381,3% | 4,2 tháng |
| GreenNode gọn, chung | −2.012,4 | −92,6% | 14.166,8 | 371,5% | 4,6 tháng |
| AWS gọn, chung | −2.267,1 | −93,4% | 13.912,1 | 346,0% | 5,3 tháng |

**Đọc bảng này thế nào**

- Dùng chung nền của ngân hàng quan trọng hơn chọn hãng cloud. Riêng tường lửa và nhật ký làm GreenNode gọn chuyển từ có lãi sang lỗ.
- Chọn cỡ máy lớn từ đầu làm mất khoảng 400 triệu đến 1,5 tỷ đồng NPV trong khi chưa cần tới.
- Tự mua máy làm CapEx tăng hơn gấp đôi mà vẫn phải trả người vận hành.
- Mức 6 triệu đồng của nền tảng VPBank là **giả định**, chưa có xác nhận. Nếu VPBank phân bổ hơn 12,6 triệu mỗi tháng thì kết luận đổi.

## Ngân hàng xét CapEx và OpEx theo tiêu chí nào?

| Tiêu chí | Câu hỏi của ngân hàng | Nền tảng VPBank | Cloud trong nước, chung | AWS Singapore, chung | Tự mua máy |
|---|---|---|---|---|---|
| Pháp lý và dữ liệu | Có đủ hồ sơ, dữ liệu ở đâu? | Tốt | Tốt, cần hợp đồng Điều 35 | Cần thêm hồ sơ chuyển ra nước ngoài | Tốt |
| Chi phí ba năm | Tổng chi có tăng? | 3.329 triệu | 3.433 triệu | 3.724 triệu | 5.311 triệu |
| NPV, hoàn vốn | Có bù được chiết khấu 12%? | Có | Có | Chưa | Chưa |
| Vốn bỏ trước | Khóa bao nhiêu tiền trước khi biết kết quả? | 744 triệu | 799 triệu | 909 triệu | 1.700 triệu |
| Tỷ lệ chi/thu | Có làm xấu chỉ số chung? VPBank năm 2025 là [24,8%](https://www.kbsec.com.vn/pic/Service/KBSV_Baocaocapnhat_VPB_20260226.pdf) | 49% năm 3 | 49% | 52% | 65% |
| Co giãn | Dừng thử thì mất gì? | Ít | Ít, trả theo tháng | Ít | Mất tiền máy |
| Phụ thuộc một hãng | Rời đi được không? | Thấp | Thấp nếu dùng PostgreSQL chuẩn | Thấp nếu tránh dịch vụ riêng | Thấp |

Chi/thu 49% của Finora ở năm thứ ba vẫn cao hơn mức 24,8% của cả ngân hàng. Kịch bản cao là 14%. Nên trình dự án như khoản đầu tư giữ khách và tăng số dư, không như khoản giảm chi phí.

**Ghi sổ.** Tiền thuê cloud theo tháng là OpEx. Chi phí cấu hình và tùy chỉnh dịch vụ cloud thường cũng ghi vào chi phí, trừ khi tạo ra tài sản do ngân hàng kiểm soát ([quyết định của Ủy ban IFRS, 03/2021](https://www.ifrs.org/news-and-events/updates/ifric/2021/ifric-update-march-2021/)). Phần mềm Finora do ngân hàng sở hữu có thể vốn hóa. Kế toán VPBank quyết định cách ghi.

### Chi phí nằm ở đâu

| CapEx, 744 triệu đồng | | OpEx cố định, 38,5 triệu mỗi tháng | |
|---|---:|---|---:|
| Nguyên mẫu dùng lại | 135 | Nửa người vận hành | 22,5 |
| Hoàn thiện tính năng, NEOBiz, thu phí | 360 | Hạ tầng và dự phòng | 6,0 |
| An toàn và tuân thủ | 165 | Giám sát và tái kiểm | 6,0 |
| Nghiệm thu, khôi phục | 84 | Điều phối đối tác | 4,0 |

Ngoài ra có chi phí theo số khách: 5.000 đồng mỗi cửa hàng mỗi tháng, 10.000 đồng mỗi tháng trả phí cho AI, 60.000–180.000 đồng cho mỗi khách mới.

## Tìm kế hoạch tốt nhất

Bộ tìm kiếm ghép 18 cách triển khai × 4 mức giá × 4 quy mô đối tác × 3 mức chi phí AI. Mỗi kế hoạch chạy qua kịch bản thấp, cơ sở, cao và ba mức phản ứng của khách với giá. **87 trên 864 kế hoạch** có lãi ở kịch bản cơ sở với cả ba mức phản ứng.

### Giá: giữ 99.000 đồng, chưa giảm

NPV cơ sở trên nền tảng VPBank, triệu đồng. Trong ngoặc là trường hợp xấu nhất khi khách phản ứng với giá khác dự tính.

| Chi phí AI mỗi hồ sơ | 49.000 đ | 69.000 đ | 99.000 đ | 149.000 đ |
|---|---:|---:|---:|---:|
| 500 đ | 246,7 (95,6) | 231,9 (149,3) | 212,2 (**212,2**) | 187,5 (104,9) |
| 1.000 đ, đang dùng trong mô hình | 193,9 (61,0) | 196,9 (121,1) | 189,5 (**189,5**) | 173,6 (94,1) |
| 2.000 đ | 88,3 (−8,2) | 126,9 (64,8) | 144,1 (**144,1**) | 145,8 (72,3) |
| Số cửa hàng trả phí năm 3 | 614 | 407 | 264 | 162 |

Giá gần như không đổi được NPV: chênh nhau chưa tới 25 triệu đồng ở mức chi phí đang dùng. Giảm còn 69.000 đồng thêm được 143 khách trả phí với lợi nhuận tương đương, nên đáng thử nếu mục tiêu là số người dùng. Mức 99.000 đồng là giá mốc khảo sát, vì vậy cột này không đổi theo độ co giãn.

### Đối tác: đòn bẩy lớn nhất

| Số đối tác kế toán | 0 | 25 | 50 | 75 |
|---|---:|---:|---:|---:|
| Nền tảng VPBank | −643,7 | −227,1 | +189,5 | +606,2 |
| GreenNode gọn, chung | −738,0 | −321,4 | +95,2 | +511,8 |
| AWS gọn, chung | −992,8 | −576,1 | −159,5 | +257,1 |

NPV cơ sở, triệu đồng. Mỗi đối tác mang 50 doanh nghiệp đủ điều kiện. Chưa có đối tác nào ký. Có 75 đối tác thì AWS cũng có lãi, nhưng vẫn kém nền tảng VPBank khoảng 349 triệu.

### Miễn phí AI cho cửa hàng nhận tiền về VPBank

Lợi ích lớn nhất của ngân hàng là số dư tăng thêm, không phải phí 99.000 đồng. Vì vậy có thể đổi phí lấy dòng tiền: cửa hàng chọn VPBank làm nơi nhận tiền thì được dùng AI miễn phí.

| Tỷ lệ cửa hàng chuyển dòng tiền | 35%, hiện giả định | 40% | 45% | 50% |
|---|---:|---:|---:|---:|
| NPV, AI 1.000 đ mỗi hồ sơ | −208,9 | 18,0 | 244,8 | 471,7 |
| NPV, AI 500 đ mỗi hồ sơ | −61,7 | 182,9 | 427,6 | 672,2 |
| Cửa hàng được dùng AI năm 3 | 1.712 | 1.918 | 2.125 | 2.332 |

- Hòa với cách thu phí hiện tại khi tỷ lệ chuyển đạt **43,8%** (AI 1.000 đ) hoặc **40,6%** (AI 500 đ).
- Số cửa hàng dùng AI tăng từ 264 lên khoảng 2.000. Đây là đòn hút khách mạnh nhất trong các phương án đã thử.
- **Rủi ro:** ưu đãi có thể trả tiền cho người vốn đã định chuyển. Phải so với nhóm không được ưu đãi. Khuyến nghị kênh của Finora vẫn phải trung lập, và ưu đãi phải ghi rõ cho chủ cửa hàng biết.

## Đề xuất

| Giai đoạn | Đặt ở đâu | Chi | Điều kiện đi tiếp |
|---|---|---|---|
| Thử 8 tuần, 12 SME | Môi trường thử của VPBank, hoặc cloud trong nước cỡ gọn | 180 triệu đồng | Đạt ngưỡng thử ở BRD 11.7. Có báo giá hạ tầng thật |
| Ra mắt | Nền tảng VPBank | 609 triệu đồng | Hạ tầng dưới 12,6 triệu mỗi tháng. Có danh sách đối tác đã ký |
| Dự phòng | Cloud trong nước, gọn, chung nền | Thêm 55 triệu ban đầu | VPBank không cấp được nền tảng |
| Mở rộng | Tăng cỡ máy khi số đo yêu cầu | Theo tháng | Vượt 70% tải trong bốn tuần |

**Khi nào chọn AWS?** Khi VPBank cho dùng chung môi trường AWS đang có và phần chi tăng thêm dưới 12,6 triệu đồng mỗi tháng. Tự thuê AWS riêng thì cần từ khoảng 60 đối tác. Khi đó chuyển được vì Finora dùng thành phần chuẩn: Python, Node và cơ sở dữ liệu quan hệ.

## Nguồn giá và giả định

| Khoản | Giá | Nhãn |
|---|---|---|
| GreenNode, 30 ngày, chưa VAT | Máy 2×4: 567.600 đ. Máy 4×16: 1.905.600 đ. PostgreSQL 2×4: 1.096.000 đ. PostgreSQL 4×16: 3.464.000 đ | [Bảng giá](https://greennode.ai/pricing), đọc 22/12/2026 |
| Tường lửa thế hệ mới, tháng | 2 CPU: 5.640.000 đ. 4 CPU: 11.400.000 đ | [FPT Cloud](https://fptcloud.com/bang-gia/) |
| AWS Singapore, giờ | t4g.medium 0,0424 USD. m7g.xlarge 0,204 USD. PostgreSQL có dự phòng 0,203 và 0,937 USD | [EC2](https://aws.amazon.com/ec2/pricing/on-demand/), [RDS](https://aws.amazon.com/rds/postgresql/pricing/). Giá theo giờ, chưa có giảm giá cam kết |
| Azure Đông Nam Á, giờ | B2s 0,0528 USD. D4as v5 0,216 USD. PostgreSQL 0,122 USD mỗi vCore | [API giá công khai](https://prices.azure.com/api/retail/prices) |
| Oracle Cloud, giờ | E5 0,03 USD mỗi OCPU, 0,002 USD mỗi GB. PostgreSQL 0,098 USD mỗi OCPU | [Bảng giá](https://www.oracle.com/cloud/price-list/) |
| Máy chủ Dell R660xs | 107.700.000 đ mỗi máy | [Phong Vũ](https://phongvu.vn/c/may-chu-server-dell) |
| Tỷ giá | 26.250 đ một USD | [Vietcombank bán ra 12/12/2026](https://thoibaotaichinhvietnam.vn/ty-gia-usd-hom-nay-12-12-usd-trong-nuoc-giam-trai-chieu-the-gioi-nhieu-thanh-vien-fed-du-bao-tang-lai-suat-3-lan-208429.html) |

**Giả định của đội, cần thay bằng báo giá:** VAT 10% không được khấu trừ. Lưu trữ và băng thông thêm 10%. Việc pháp lý và an toàn thêm 1 đến 4 tháng công, đơn giá 55 triệu đồng: trong nước 1–2, nước ngoài 3–4. Tự mua máy gồm bốn máy, cộng 50% cho RAM, ổ cứng và bảo hành, 200 triệu tường lửa, 12 triệu chỗ đặt mỗi tháng và nửa người vận hành. Cloud nước ngoài dùng cùng giá tường lửa trong nước. Chưa so Google Cloud vì không đọc được trang giá, chưa so Viettel IDC và VNPT vì chưa có bảng giá đủ thành phần.

Mọi chỉ số kinh doanh khác lấy từ mô hình tài chính và phần lớn là giả thuyết của đội.

## Chạy lại

```bash
python -B scripts/deployment_scenarios.py --write
```

Lệnh chạy khoảng hai giây. Phương án đầu phải ra đúng NPV đã công bố trong BRD, nếu không lệnh sẽ dừng. Số gốc ở [deployment-scenarios.json](deployment-scenarios.json).
