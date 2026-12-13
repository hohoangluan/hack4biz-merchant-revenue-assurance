# Finora | Bảo đảm doanh thu cho merchant

**Tài liệu yêu cầu nghiệp vụ · VPBank Hack4Biz · Topic 2 · 13/12/2026**

[THIẾT KẾ] Quyết định Finora hỗ trợ: khoản nào thuộc về khách, khoản nào merchant được quyền đòi và khoản nào nên chờ? Kế toán kiểm chứng từng đơn; chủ doanh nghiệp duyệt theo thẩm quyền và quyết định cách thu tiền. Finora không giữ tiền và không thực hiện giao dịch.

## Bối cảnh thị trường và lựa chọn phân khúc

### Bằng chứng bên ngoài

| Nguồn, thời điểm | Quan sát có thể dùng | Giới hạn khi ra quyết định |
|---|---|---|
| [NGHIÊN CỨU] Hoàng Thị Kim Ứng và cộng sự, [Tạp chí Khoa học Tài chính – Ngân hàng, bảng 2](https://tapchikhoahoctaichinhnganhang.vn/uploads/images/newspaper/huyhoang/2026/04/06/lan-2-26-3-maquette-tap-chi-ngan-hang-so-17-nam-2026-1775485543.pdf#page=28), 03/2026 | Trong mẫu có chủ đích gồm 80 SME thương mại tại Hà Nội và TP.HCM, 42,0% báo khó đối chiếu doanh thu Shopee/TikTok; 53,0% thiếu chứng từ giao dịch nền tảng. | Là tỷ lệ doanh nghiệp trong mẫu, không phải tỷ lệ đơn sai hay tỷ lệ toàn quốc. Ưu tiên người thực sự có nhiệm vụ đối soát. |
| [NGHIÊN CỨU] GHN, [Thông báo vận hành dịp Tết Dương lịch](https://ghn.vn/blogs/tin-tuc-ghn/thong-bao-van-hanh-dip-tet-duong-lich-01-01-2026), 26/12/2025 | Không chuyển COD từ 01 đến 04/01/2026. Ngày giao hàng và ngày chuyển tiền có thể khác nhau ngay cả khi không có sai sót. | Một hãng, một kỳ nghỉ. Không dùng lịch này thay hợp đồng hoặc lịch BTC. |
| [NGHIÊN CỨU] Bộ Công Thương, [Tổng kết TMĐT năm 2025](https://moit.gov.vn/tin-tuc/cuc-thuong-mai-dien-tu-va-kinh-te-so-tong-ket-cong-tac-nam-2025-va-trien-khai-nhiem-vu-nam-2026.html), 24/12/2025 | Bộ ước tính quy mô TMĐT khoảng 31 tỷ USD năm 2025. Đây là bối cảnh về hoạt động bán hàng trực tuyến. | Không dùng doanh số thị trường để suy ra thị trường phục vụ được, phí Finora hay tỷ lệ thất thoát. |

### Khách hàng và kênh ưu tiên

[GIẢ THUYẾT] Tuyển SME bán lẻ có ít nhất hai kênh bán, hai đối tác quyết toán và một người phụ trách kế toán (điều kiện pilot trong hồ sơ nghiên cứu §8). Chọn doanh nghiệp có thể cung cấp hợp đồng, bảng kê, sao kê và sổ cùng kỳ. Chưa biết số merchant VPBank đủ điều kiện hoặc mức sẵn trả.

[THIẾT KẾ] Bắt đầu ở WEB (COD qua hãng vận chuyển, thẻ/ví qua cổng) và sàn (Shopee/TikTok: phí, trợ giá, tiền sàn giữ). Đây là nơi phải nối chứng từ của nhiều bên. POS là kênh đối chứng trong cùng cửa hàng; không lấy đối soát két tiền làm lý do mua chính. Kênh tiếp cận pilot đề xuất: RM/đội merchant VPBank mời chủ DN; kế toán xác nhận có dữ liệu, không gửi chứng từ ngay khi mời.

## Vấn đề nghiệp vụ và người ra quyết định

### Quan sát trong bộ dữ liệu BTC

[DATA] Tại 23:59:59 ngày 02/12/2026 (UTC+7), pipeline phát hành kết quả cho 40 merchant, 2.400 đơn, không có merchant bị chặn vì không đạt kiểm tra toàn vẹn. POS có 1.171 đơn, WEB 516, Shopee 197 và TikTok 168. Đây là cơ cấu bộ mô phỏng, không phải cơ cấu thị trường.

[DATA] Theo nhãn chính của từng đơn: 1.813 đơn `NONE`, 219 `IN_TRANSIT`, 15 `DUPLICATE_CAPTURE`. Một lô đã ghi Có đúng tổng vẫn có thể chứa khoản thu trùng của khách. Ngược lại, chưa thấy tiền cũng chưa đủ để kết luận mất tiền. Đơn vị ra quyết định là nghĩa vụ gắn chứng từ, không phải số lệch tổng cuối ngày.

| Bên liên quan | Quyết định hoặc nhu cầu | Finora phải cung cấp |
|---|---|---|
| [THIẾT KẾ] Kế toán merchant · người dùng chính | Cần xử lý hồ sơ nào trước, hỏi ai, căn cứ vào đâu? | Hàng đợi ưu tiên tiền khách; chuỗi chứng từ, số gross/net, hạn, chủ việc; cho sửa nhận định và trả lại hồ sơ. |
| [THIẾT KẾ] Chủ DN · người mua | Có nên ký, đổi quy trình hoặc đổi kênh thu? Có cho dùng dữ liệu ngoài đối soát không? | Tổng quan các cửa hàng được giao; hộp duyệt có căn cứ; lợi/hại từng phương án; quyền đồng ý riêng từng mục đích. |
| [THIẾT KẾ] Khách mua · người chịu ảnh hưởng | Không bị giữ tiền do thu lặp, không bị lộ danh tính. | Xác định nghĩa vụ hoàn trên số khách đã trả; che thông tin cá nhân. Không yêu cầu khách dùng Finora. |
| [THIẾT KẾ] Hãng vận chuyển, cổng, sàn | Nhận yêu cầu đúng đối tượng, đúng kỳ và đúng căn cứ. | Hồ sơ nháp có tham chiếu, chủ thể, khoản yêu cầu và tài liệu còn thiếu; bàn giao mô phỏng. |
| [THIẾT KẾ] VPBank · đối tác thu tiền | Kiểm chứng chặng ghi Có; đề xuất dịch vụ phù hợp mà không tự nhận là lựa chọn tốt nhất. | Phương án đối chiếu theo phương thức, nguồn và điều kiện thắng; không mặc định quyền xem dữ liệu merchant. |

[THIẾT KẾ] Nguồn tái lập: `backend.api.pipeline.run_pipeline(DEFAULT_DATASET, as_of)`; đếm `release.orders` theo `channel_code` và `primary_code`, không đếm số dòng finding. Chốt riêng đơn vị phân tích: `WEB` là kênh bán; COD, thẻ và chuyển khoản là phương thức thu. Một kênh có thể dùng nhiều phương thức.

## As-Is | Đối soát trước Finora

[BTC] Phụ lục C là hành trình tham chiếu, không phải biên bản quan sát tại VPBank. [GIẢ THUYẾT] Sơ đồ mô tả merchant có kế toán gom chứng từ thủ công; phân quyền ký thực tế cần khảo sát tại từng doanh nghiệp.

![Luồng As-Is: chứng từ phân tán, kế toán ghép thủ công, người có thẩm quyền quyết định](../submission/diagrams/business-flow-as-is.png)

[GIẢ THUYẾT] Điểm dễ nhầm: tổng lô đúng không bảo đảm từng khách trả đúng; hãng báo đã giao không đồng nghĩa đã ghi Có. Khi thiếu chứng từ, kế toán phải quay lại đúng bên giữ bảng kê. Không giả định số giờ lao động hiện tại.

## To-Be | Từ chứng từ đến quyết định

[THIẾT KẾ] Luồng chính đi qua Bàn đối soát; chủ DN vào Hộp duyệt, Kênh thu tiền và Quyền dữ liệu. Mũi tên thể hiện bàn giao trách nhiệm, không phải lệnh chuyển tiền.

![Luồng To-Be: engine tính, AI điều tra và soạn, người có tên duyệt, đối tác chỉ được mô phỏng](../submission/diagrams/business-flow-to-be.png)

[THIẾT KẾ] Không đủ căn cứ: hỏi bổ sung rồi tính lại; chưa đến hạn: chỉ hẹn kiểm. Đề xuất bị trả lại hoặc phiên bản thay đổi phải lập lại, không tái dùng chữ ký. Consent là quyết định độc lập: từ chối không cản trở đối soát nội bộ.

## Yêu cầu và truy vết nghiệm thu

[THIẾT KẾ] Must = thiếu thì không nghiệm thu luồng BTC; Should = hữu ích sau khi các chốt an toàn đạt; Could = tùy nguồn lực pilot; Won’t = loại khỏi MVP. Tên kiểm thử dưới đây là điểm đối chiếu trong `tests/backend/`, không phải chứng nhận production.

| ID · ưu tiên | Vấn đề → yêu cầu và đầu ra | Module thực hiện | Test / cách kiểm |
|---|---|---|---|
| BR-01 · Must | Không biết số và hạn phải nhận → dự báo theo hợp đồng đúng hiệu lực; ghi lý do khi không biết. | C01/C02/C12 · forecast | `test_practice_set_50_of_50` |
| BR-02 · Must | Tổng lô che lệch từng đơn → nối đơn–thanh toán–quyết toán–báo Có–sổ, dẫn chứng từ; thiếu bằng chứng không coi là thiếu tiền. | C02 · matching, diagnosis | `test_traces_carry_rule_and_evidence`; `test_missing_money_evidence_gives_unknown_not_loss` |
| BR-03 · Must | Nhầm tiền khách với tiền thu hồi → xếp nghĩa vụ hoàn gross trước hồ sơ truy thu net. | C02/C05 · recovery | `test_duplicate_capture_uses_customer_gross_and_tops_queue` |
| BR-04 · Must | Đòi sớm hoặc sai số → COD quá hạn đòi net; còn hạn chỉ theo dõi. | C02/C05/C06 · recovery, resolution | `test_cod_overdue_uses_net_obligation`; `test_in_transit_no_chase_or_approval` |
| BR-05 · Must | AI suy diễn → chỉ điều tra trong phạm vi chứng từ, không đổi kết quả tính; đề xuất sai dùng phương án theo luật. | C03–C05 · investigation, recovery | `test_three_cases_ai_and_fallback`; `test_agent_cannot_select_unlisted_action_or_change_amount` |
| BR-06 · Must | Duyệt trùng/sai bản, ghi công sai → kiểm quyền, phiên bản, số người ký; lưu dấu vết, tách tiền tự về. | C11/C06 · governance, resolution | `test_exact_active_version_two_distinct_signers_and_simulated_progress`; `test_receipt_before_handoff_is_not_recovery` |
| BR-07 · Must | Chủ không so được kênh → mẫu số, tuổi nợ, phí, tiền ngoài bán hàng; phương án VPBank có điều kiện. | C02/C07/C08 · optimization | `test_observed_baselines`; `test_demo_coverage_fallback_and_idempotence` |
| BR-08 · Must | Dùng doanh thu sai mục đích hoặc lộ merchant → kiểm phạm vi và quyền đồng ý, cho thu hồi. | C11 · authz, consent | `test_only_owner_can_grant_and_revoke_consent`; `test_cross_merchant_read_and_approval_denied` |
| BR-09 · Should | Lặp cùng sai sót → cảnh báo có cửa sổ thời gian; tri thức không thay chứng cứ. | C14 · knowledge | `test_alert_boundaries`; `test_all_alert_types_have_real_dataset_examples` |
| BR-10 · Could | Chưa đo được công kế toán → pilot ghi số chứng từ mở và thời gian thao tác. | Vận hành pilot, ngoài engine | Nghiệm thu thủ công: đối chiếu nhật ký với cùng kế toán, cùng loại hồ sơ. |
| BR-11 · Won’t | Không mở rộng thành hệ thống ngân hàng hoặc quản lý két. | Ranh giới sản phẩm | Kiểm phạm vi: không có Bank Console, chấm điểm hoặc lệnh ra tiền thật. |

## Quy tắc tính tiền và ghép chứng từ

| Căn cứ | Giá trị, phương pháp | Vì sao / khi không đủ dữ liệu |
|---|---|---|
| [BTC] Phụ lục A; `forecast.py` | Cơ sở bán = GMV − giảm của merchant. Net = cơ sở bán + trợ giá nền tảng + ship khách trả − phí xử lý − hoa hồng − khấu trừ − ship merchant chịu. | Tách trợ giá, phí và ship, không nhầm GMV với tiền sẽ về. Dùng hợp đồng của merchant và đối tác tại ngày hiệu lực. |
| [BTC] Phụ lục A; `common/money.py` | Phí % và phí thanh toán sàn tính trên tiền khách trả; cộng phí cố định. Hoa hồng/khấu trừ trên cơ sở bán. Làm tròn từng khoản tới đồng gần nhất, nửa đồng làm tròn lên. Khấu trừ 150 bps của hộ trên sàn là điều khoản sandbox. | Tránh sai số khi cộng rồi mới làm tròn; không suy ra thuế suất thực tế. Rail thẻ theo phí quan sát; không nhận diện được thì dùng nội địa để ước tính, không coi là rail đã xác minh. |
| [BTC] Phụ lục A; `forecast.py` | Từ giờ giao dịch; tại/sau giờ chốt hợp đồng hoặc ngày nghỉ thì chuyển sang ngày làm việc sau, rồi cộng SLA. Lịch thứ Hai–Sáu trừ 02/09/2026. COD từ giờ đặt, cộng 7 ngày làm việc; ân hạn 1 ngày làm việc. | So ngày chốt với hạn có ân hạn bằng dấu >. Không có capture thành công hoặc xác nhận đã thu COD thì không tự gán ngày nhận. COD đòi net, không đòi gross. |
| [THIẾT KẾ] `matching.py`; `EngineConfig` | Ghép trong merchant: tham chiếu cổng khớp duy nhất với mã kênh ưu tiên hơn mã đơn OMS; lưu cả liên kết xung đột. Dòng lô theo mã giao dịch rồi mã kênh; lô–báo Có theo `bank_reference = end_to_end_id` duy nhất. | Cùng số tiền không chứng minh cùng đơn. Điều chỉnh không có ref đơn ở cấp kỳ; khóa mơ hồ chuyển xác minh, không suy từ lời mô tả hay vị trí dòng. |
| [THIẾT KẾ] `matching.py`, `context.py` | Chuyển khoản trực tiếp: sai số tiền 0 VND; ngày hạch toán trong khoảng từ ngày khởi tạo đến +5 ngày lịch, gồm hai đầu. Khi trùng, xét tên chuẩn hóa và yêu cầu duy nhất hai chiều. | Cửa sổ cho độ trễ ghi Có nhưng hạn chế ghép nhầm. Không có ứng viên duy nhất: không phân bổ. Đây không phải SLA hoặc dung sai đồng loạt cho mọi kênh. |
| [THIẾT KẾ] `diagnosis.py`, `analytics.py` | Tách phải thu thiếu, nhận dư, nghĩa vụ với khách, đang về và chỉ lệch sổ. Tuổi nợ theo nhóm 0–5, 6–20, trên 20 ngày; giữ nhóm không rõ khi cần. | Không bù trừ tiền khách với thiếu merchant. Tách vốn chủ, lãi, phí ngân hàng khỏi thu bán; giữ mẫu số riêng khi tính tỷ lệ theo lượng và giá trị. |

## Tham số cảnh báo và chốt quản trị

[THIẾT KẾ] Bảng là cấu hình thực trong `src/backend/policy_catalog/parameters.py`. Nguồn P0 = `p0-foundation.md`, item 8; R = `2026-12-12-recovery-real-process-design.md`, §7.1. C12 cung cấp dữ liệu chính sách; chỉ C11 quyết định ai được ký.

| Tham số · nguồn | Giá trị | Lý do / giới hạn |
|---|---|---|
| recurring_min_cases · P0 | 2 hồ sơ độc lập | Cùng mã, đối tác chịu trách nhiệm và bước; một sự cố không thành mẫu lặp. |
| recurring_window_days · P0 | 30 ngày | Chỉ phản ánh vận hành gần đây, không mang cảnh báo cũ sang kỳ mới. |
| concentration_min_n · P0 | 10 đơn | Không phát cảnh báo tập trung trên nhóm quá nhỏ. |
| concentration_wilson_z · P0 | 1,96 | Dùng cận dưới khoảng Wilson hai phía 95%, giảm nhiễu của ước lượng điểm. |
| concentration_rule · P0 | `wilson_lower_bound_gt_overall_rate` | Chỉ báo khi cận dưới tỷ lệ ngoại lệ kênh cao hơn tỷ lệ chung merchant. |
| major_amount_vnd · P0 | ≥ 1.000.000 VND | Gắn cờ mức ảnh hưởng đáng xem; khác dấu > của ngưỡng duyệt. |
| major_includes_customer_money · P0 | true | Tiền của khách cần xem dù dưới ngưỡng tiền. |
| history_cutoff · P0 | 31/10/2026 | Chốt tập lịch sử để không dùng tương lai; không thay ngày chốt BTC. |
| similar_case_k · P0 | Tối đa 5 hồ sơ | Hạn chế số hồ sơ tương tự đưa ra; tương tự không đồng nghĩa cùng nguyên nhân. |
| annual_cost_of_capital · P0 | 12%/năm | Giả định chi phí vốn cho mô phỏng, không phải lãi suất thực trả. |
| chargeback_assumed_response_business_days · R | 5 ngày làm việc | Chỉ đếm ngược rủi ro khi thiếu hạn từ đơn vị thanh toán; không phải SLA cam kết. |

[BTC] [THIẾT KẾ] `governance/approval.py`: mọi hành động cần người có tên. Nếu số tiền đề xuất >1.000.000 VND **hoặc** đề xuất đổi sổ ở bất kỳ giá trị nào: kế toán ký trước; chủ DN hoặc kế toán khác ký sau. Đúng 1.000.000 VND, không đổi sổ: một người có quyền. AI không giữ vị trí ký. Theo dõi thuần túy không gửi yêu cầu và không cần chữ ký.

[BTC] Phụ lục B chỉ dành cho business case: 3 năm, chiết khấu 12%/năm, 1.760 giờ/FTE/năm, áp dụng 20% / 50% / 80% theo năm, hiện trạng minh họa khoảng 6 giờ/merchant/tuần. Không đổi các mặc định trong BRD, không coi đây là thời gian đo được hoặc giờ tiết kiệm.

## Tình huống nghiệm thu | Quyết định trên từng đơn

### UC-A · Đòi đúng khoản COD · BR-01/02/04/06

[THIẾT KẾ] Là kế toán, tôi muốn đòi hãng phần merchant thực sự được nhận, không đòi toàn bộ giá trị giao hàng.

[DATA] Cho MCH-018, ORD-00047: SHP-000003 xác nhận đã thu, PAY-000045 và CTR-0211 quy định 436.000 − 17.540 = 418.460 VND; dự kiến 14/09/2026, hết ân hạn 15/09. [THIẾT KẾ] Khi chưa có khoản quyết toán tương ứng tại mốc BTC, phải hiện `COD_NOT_REMITTED`, soạn tra soát hãng đúng 418.460 VND, giao kế toán phụ trách. Không đổi sổ: một người có quyền ký đúng bản trước bàn giao mô phỏng. Không ghi nhận đã thu hồi khi mới ký.

### UC-B · Ưu tiên tiền khách · BR-02/03/06

[THIẾT KẾ] Là kế toán, tôi muốn thấy nghĩa vụ hoàn gross trước hồ sơ đòi tiền về cho cửa hàng, ngay cả khi báo Có khớp tổng.

[DATA] Cho MCH-011, ORD-00373: PAY-000368 và PAY-000369 là hai lần thu cho cùng đơn; không có hoàn tất toán khoản thu trùng. Tiền đã quy về đơn là 1.845.614 VND, quyền hưởng net 922.807 VND; phần phải hoàn cho **khách** là 931.000 VND. [THIẾT KẾ] Khi mở hàng đợi, hồ sơ tiền khách đứng trước hồ sơ thu hồi của merchant. Nháp hoàn ghi gross 931.000, không phải net 922.807. Nếu không đổi sổ, một người duyệt có tên; không gọi cổng thanh toán để hoàn tiền.

### UC-C · Không hành động, chờ · BR-01/04

[THIẾT KẾ] Là kế toán, tôi muốn bỏ qua tra soát khi tiền vẫn đang về theo lịch và biết ngày kiểm lại.

[DATA] Cho MCH-018, ORD-02186, PAY-002183, SHP-000136 và CTR-0210: đơn đặt thứ Bảy 21/11/2026 lúc 18:58, sau giờ chốt 17:00. Dời ngày gốc sang thứ Hai 23/11 rồi cộng 7 ngày làm việc. Net = 134.000 − 13.010 = 120.990 VND; dự kiến 02/12/2026, hết ân hạn 03/12. [THIẾT KẾ] Khi chốt 02/12, hiển thị `IN_TRANSIT`, đang về 120.990 VND, thiếu 0 VND, hẹn 04/12. Không tạo claim, không yêu cầu duyệt tài chính. Đến ngày kiểm lại thì mở hồ sơ để đánh giá chứng từ mới; không tự kết luận mất tiền.

### UC-D · Hai lần bỏ sót phí giao khách trả · BR-02/05/09

[DATA] Replay MCH-018 ngày 14/10/2026: ORD-00394 (STL-00295-001/002) và ORD-01107 (STL-00877-001/002) cùng `SHIPPING_OMITTED`, thiếu 35.000 VND mỗi đơn. [THIẾT KẾ] Là kế toán, khi thấy cảnh báo cùng bên ONEPAY và cùng bước quyết toán trong cửa sổ 30 ngày, tôi mở được chứng từ riêng của mỗi đơn. Tiền vẫn xác định theo từng chứng từ; không đòi gộp vì AI thấy giống nhau. Không diễn giải cảnh báo replay như cảnh báo tại ngày chốt tháng 12.

## Tình huống nghiệm thu | Quyền và chiến lược kênh

### UC-E · Duyệt, trả lại hoặc dừng · BR-05/06

[THIẾT KẾ] Là người ký, tôi cần biết phiên bản, ảnh hưởng tới sổ, căn cứ và người đã ký. Cho một đề xuất đổi sổ dù dưới ngưỡng, khi kế toán ký lần đầu thì vẫn phải chờ chủ hoặc kế toán khác. Cùng tài khoản ký lại: từ chối (403); duyệt bản hết hiệu lực: xung đột (409). Trả lại thì dừng bản đó. Ghi người, vai trò, thời điểm, quyết định, phiên bản vào audit; nếu tiền về trước bàn giao, gắn tự về, không ghi công cho Finora.

### UC-F · So sánh kênh, không ưu ái ngân hàng · BR-07

[THIẾT KẾ] Là chủ DN, tôi muốn xem phương án giữ nguyên bên cạnh phương án thay đổi và biết dữ kiện nào có thể đảo ngược quyết định. Khi xem MCH-018, đối chiếu POS với WEB; tại WEB thử chuẩn hóa tham chiếu trước khi đổi nhà cung cấp. MCH-011: xem riêng WEB, Shopee và TikTok; giữ sàn là lựa chọn hợp lệ. Kết quả mặc định là khuyến nghị theo luật khi AI không khả dụng, không phải quyết định đã triển khai.

[BTC] [THIẾT KẾ] Nếu giữ hoặc chọn phương thức ngoài VPBank: so với dịch vụ gần nhất từ snapshot 07/12/2026. MerchantQR phù hợp QR/chuyển khoản, POS/SmartPOS phù hợp thẻ tại quầy, EcomPay phù hợp thanh toán web độc lập; không thay cơ chế sàn giữ tiền hoặc thay trực tiếp COD. Nêu lợi ích, bất lợi, thông tin thiếu; phí và tốc độ VPBank chưa có báo giá để trống, không sao chép sandbox. Chỉ ưu tiên VPBank khi báo giá, nhịp ghi Có, độ phủ và chi phí chuyển đổi đáp ứng mục tiêu chủ đã chọn.

### UC-G · Quyền sử dụng dữ liệu · BR-08

[THIẾT KẾ] Là chủ DN, tôi muốn cho phép một mục đích mà không bật mục đích khác. Mặc định chưa có consent: không dùng doanh thu đã xác minh cho mục đích mới. Chỉ chủ của đúng merchant được cấp/thu hồi `financing_share` hoặc `bank_service_offer`; lưu riêng mục đích, người, thời điểm và lịch sử thu hồi. Khi thu hồi, lần dùng sau phải bị chặn; cấp phép chào dịch vụ không phải đồng ý chia sẻ tài chính. MVP minh họa điểm kiểm soát, không chuyển hồ sơ tín dụng thật.

### UC-H · Thiếu chứng từ hoặc AI trả lời sai · BR-02/05

[THIẾT KẾ] Là kế toán, tôi muốn biết câu hỏi nào còn mở. Nếu sao kê thiếu hoặc định danh mâu thuẫn, khi AI điều tra phải phân biệt dấu hiệu, giả thuyết và kết luận có chứng từ. Hỏi đúng bên giữ chứng từ; xác nhận của người không tự biến thành bằng chứng từ hệ thống. Nếu AI đổi số tiền, dẫn bản ghi ngoài merchant hoặc chọn hành động ngoài danh mục, loại kết quả và dùng phương án an toàn; không trình yêu cầu truy thu chưa đủ căn cứ.

## Phạm vi, giả định và rủi ro

[BTC] [THIẾT KẾ] Trong MVP: phân tích từng merchant/kênh, dự báo net/hạn từng đơn, đối chiếu thực nhận và sổ, điều tra, lập nháp, duyệt có tên, theo dõi kết quả mô phỏng; khuyến nghị kênh và điểm xin consent. Đối tác, ngân hàng và phản hồi sau ngày chốt đều có thể mô phỏng; UI lấy theo vai trò, không phải bằng chứng đã tích hợp thật.

| Ngoài MVP | Lý do và xử lý thay thế |
|---|---|
| [THIẾT KẾ] Điều hành két tiền, quy trách nhiệm cho thu ngân | CASH nằm tại cửa hàng, không có payout từ ngân hàng. Engine vẫn đọc chênh lệch kiểm quỹ theo ngày, gắn một đơn đại diện báo cáo; không chứng minh đơn đó gây thiếu. Đối chiếu biên bản kiểm kê tại cửa hàng, không gửi claim cho ngân hàng. COD do hãng giữ tiền là trường hợp khác. |
| [THIẾT KẾ] Bank Console, xếp hạng tín dụng, tự động bán chéo | VPBank là đối tác và bên hưởng lợi có điều kiện; không tạo màn hình xem toàn bộ merchant. Consent không phải phê duyệt vay, cũng không phải quyền dùng lại vô hạn. |
| [BTC] Gửi claim, hoàn tiền, phản hồi chargeback, ghi bút toán hoặc xóa nợ thật | Duyệt là điều kiện bàn giao nháp mô phỏng. Việc thực hiện bên ngoài thuộc người và hệ thống có thẩm quyền. |

| Rủi ro / giả định | Kiểm soát và người chịu trách nhiệm |
|---|---|
| [GIẢ THUYẾT] Merchant thiếu sao kê, điều khoản hoặc lịch hiệu lực | Kế toán yêu cầu bản đúng kỳ; engine trả chưa rõ thay vì mặc định bằng 0. Không lấy biểu phí thị trường thay BTC. |
| [THIẾT KẾ] Ghép nhầm, đòi sớm, dùng gross thay net | Engine tách tiền đang về, tiền khách và sửa sổ; giữ tham chiếu và cho mở lại. Kế toán kiểm trước khi trình. |
| [THIẾT KẾ] AI bịa căn cứ, học sai từ trường hợp giống nhau | Che PII trước prompt/log; giới hạn công cụ theo merchant, kiểm ref/số/hành động bằng code; kế toán xác nhận hoặc bác tri thức. |
| [THIẾT KẾ] Replay hoặc đổi người dùng làm lọt quyền | C11 kiểm quyền tại backend và phiên bản đang hiệu lực. Định danh demo không thay xác thực production; cần tích hợp nhận dạng, kiểm thử cách ly trước pilot thật. |
| [GIẢ THUYẾT] Mức phí dịch vụ, lợi ích ngân hàng hoặc hành vi khách chưa đo | Chủ DN so phương án với hiện trạng; RM lấy báo giá có ngày và phạm vi. Không ghi lợi ích CASA hay thu phí như doanh thu đã đạt. |

## Chỉ số thành công và lợi ích kỳ vọng

[THIẾT KẾ] Theo dõi riêng chất lượng tính toán, an toàn và hiệu quả vận hành. Các quan sát sandbox không phải đối chứng thực địa. Chỉ đánh giá giá trị tăng thêm sau khi có đường cơ sở cùng merchant và cùng loại hồ sơ.

| Chỉ số / bên hưởng lợi | Cách đo và tiêu chí | Ý nghĩa, giới hạn |
|---|---|---|
| [DATA] Phủ đơn · kế toán | Số đơn có trạng thái / số đơn nhập: 2.400/2.400 tại mốc BTC. [THIẾT KẾ] Đối chiếu riêng net và ngày với practice set, kể cả ô không đủ căn cứ. | Phủ đơn không đồng nghĩa đúng mọi nguyên nhân. Không dùng dữ liệu luyện tập làm tỷ lệ chính xác AI. |
| [THIẾT KẾ] Báo động giả · kế toán | Đếm hồ sơ còn hạn bị đòi / hồ sơ còn hạn; mục tiêu không đòi sớm. [DATA] Có 219 đơn mang nhãn chính đang về, không phải 219 khoản đã cứu. | Giảm yêu cầu vô ích; audit loại hành động thay vì ước lượng giờ. |
| [THIẾT KẾ] Tiền khách · khách mua | Tỷ lệ nghĩa vụ tiền khách được xếp trước hồ sơ merchant; kiểm gross và thời điểm lập nháp trong audit. | Bảo vệ khách mà không cộng số hoàn vào tiền merchant thu hồi. |
| [THIẾT KẾ] Công điều tra · kế toán | Trong pilot, so số chứng từ phải tự mở, số lần hỏi bổ sung và phút thao tác thực trên hồ sơ tương đương; tách thời gian chờ. | Proxy thao tác có thể đo trong demo. Chưa có baseline kế toán thực nên không công bố giờ tiết kiệm. |
| [THIẾT KẾ] Giá trị thu hồi · chủ DN | Chỉ cộng khoản bù có chứng từ sau can thiệp, khớp đúng hồ sơ; tách tự về, điều chỉnh sổ, tiền khách và khoản chưa thu. | Dư mở hoặc nháp đã ký không phải tiền đã thu. Báo ròng sau chi phí xử lý nếu có. |
| [GIẢ THUYẾT] Ít ticket hơn · VPBank | So số ticket cần nhân viên xử lý trên cùng số lô đủ điều kiện trước/sau pilot; kiểm với nhóm tương đồng. | Chỉ quy tiền khi operations xác nhận đơn giá và mức giảm ròng. CASA, duy trì khách và bán chéo chưa được chứng minh. |
| [THIẾT KẾ] An toàn · mọi bên | Mục tiêu 0 lần thực thi thật, duyệt sai người/bản, rò dữ liệu chéo, dùng ngoài consent hoặc AI tự đổi số. Kiểm log của từng lần thử, kể cả fallback. | Đây là tiêu chí chặn phát hành, không phải kết quả đánh giá đã đo. |

[THIẾT KẾ] Đọc bảng kênh: tỷ lệ khớp theo lượng = số capture đã khớp / số capture; theo giá trị = giá trị đã khớp / giá trị capture. Phí hiệu dụng = phí quan sát / cơ sở phí × 10.000 bps; báo kèm số quan sát. Mẫu số bằng 0 thì không công bố tỷ lệ. Đọc tốc độ nhận tiền và tuổi nợ cùng nhau: chỉ nhìn các khoản đã về sẽ bỏ sót phần chậm nhất. Nguồn: `financial_intelligence/analytics.py`.

### Hiệu quả tài chính và điều kiện mở rộng

**Kinh tế của một merchant hoạt động.** [GIẢ THUYẾT] Cơ sở mỗi năm: 6 giờ/tuần × 48 tuần × 20% = 57,6 giờ giải phóng. Chỉ 50% tái sử dụng, giá giờ = 176 triệu đ / 1.760 giờ: 2,88 triệu đ. Trên 3,6 tỷ đ thu qua thẻ/QR/COD/sàn, thiếu thực 4 bps × thu hồi tăng thêm 35% = 504.000 đ. Với 54 triệu đ COD/payout quá hạn vốn sẽ tự về, nhận sớm 3 ngày × 12% / 365 = 53.260 đ. Sau phí bình quân 1,428 triệu đ, còn 2,009 triệu đ; nếu không tái sử dụng giờ công, lợi ích sau phí âm 871.000 đ. Không cộng khoản đang về, tiền khách hay tiền gốc nhận sớm.

**Năm dòng giá trị riêng của VPBank.** [GIẢ THUYẾT] Trên mỗi merchant hoạt động/năm: phí = 140.000 đ × 12 × 85% = 1.428.000 đ; CASA = 35% chuyển dòng × 45 triệu đ số dư mới × 2% biên FTP = 315.000 đ; chuyển kênh = 15% × 480 triệu đ doanh số mới × 12 bps biên MDR = 86.400 đ. Tránh 30% của 3 ticket × 40.000 đ = 36.000 đ; giảm rời bỏ 0,6 điểm % × 1,8 triệu đ lãi góp cũ khác = 10.800 đ. Phí Finora là khoản merchant trả, không cộng lợi ích hai bên. Tài trợ dòng tiền chỉ là hướng mở khi có consent và thẩm định; thu nhập tín dụng bằng 0 ở mọi kịch bản.

**Tệp, ngân sách và quyết định mở rộng.** [NGHIÊN CỨU] VPBank, BCTN 2025 tr. 30–31: khoảng 200.000 SME. [GIẢ THUYẾT] 15% bán lẻ × 20% đang hoạt động đa kênh × 50% có kế toán, đủ dữ liệu = 3.000 merchant. [BTC] Áp dụng 20/50/80%: 600/1.500/2.400 theo năm. [GIẢ THUYẾT] CapEx 2,70 tỷ đ; OpEx cơ sở 4,41 tỷ đ trong 3 năm. Merchant sau phí / NPV VPBank (tỷ đ), ROI và hoàn vốn VPBank: thấp 2,10 / −4,19, −67,3%, không trong 36 tháng; cơ sở 9,04 / +0,26, 18,8%, 30,4 tháng; cao 27,34 / +7,73, 145,4%, 16,0 tháng.

**Kiểm chứng trước khi giải ngân.** [THIẾT KẾ] Kế toán ghi thời gian thực tái sử dụng, bù ròng có chứng từ và ngày tiền thực đến so với lô tương đồng. RM kiểm danh sách CRM không trùng, tỷ lệ trả phí trên merchant hoạt động và giá thực thu trên hóa đơn. Treasury đo số dư bình quân ngày; acquiring xác nhận volume mới và biên ròng; vận hành đo ticket và công suất tái sử dụng; theo dõi churn 12 tháng so với nhóm tương đồng. Không suy doanh thu từ mẫu pilot 8 tuần. Ngưỡng NPV = 0 khi chỉ thay một biến: tệp 2.863, phí 132.582 đ/tháng hoặc trả phí 80,5%. Nếu thiếu căn cứ, cho dòng đó bằng 0 rồi tính lại. Chi tiết giả định, nguồn có ngày và công thức: financial-model.xlsx → Inputs, Sources, Sensitivity.

### Kết quả đánh giá (ablation)

điền từ docs/submission/evaluation.md

[THIẾT KẾ] Đối chiếu phương án theo luật, AI và AI có tri thức bằng cùng bộ hồ sơ. Tách tỷ lệ giải thích có căn cứ, nhu cầu bổ sung chứng từ và vi phạm an toàn; không gộp kết quả AI mô phỏng với AI thật.
