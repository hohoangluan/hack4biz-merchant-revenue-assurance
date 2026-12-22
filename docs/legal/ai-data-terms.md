# Điều khoản xử lý dữ liệu bằng AI

> **Bản mẫu giả lập cho cuộc thi.** Chưa ai ký, chưa được luật sư rà soát. Finora chỉ chạy trên dữ liệu mô phỏng. Phải có bản ký thật trước khi nhận dữ liệu của doanh nghiệp thật.

Các bên giả định: **doanh nghiệp bán hàng** quyết định mục đích dùng dữ liệu (bên kiểm soát). **VPBank/Finora** xử lý theo hợp đồng (bên xử lý). **Nhà cung cấp mô hình AI** xử lý tiếp theo hợp đồng riêng.

## AI được đọc gì

Nguyên tắc: che thứ chỉ ra một con người, giữ lại mọi thứ giúp hiểu khoản tiền.

| AI đọc đầy đủ | Thay hoặc bỏ trước khi gửi |
|---|---|
| Nội dung chuyển khoản, ghi chú đơn, phiếu hỗ trợ | Tên người, thành "Người A", "Người B" trong từng hồ sơ |
| Số tiền, ngày giờ, mã đơn, trạng thái | Số điện thoại, email |
| Tên hàng, số lượng, tỉnh thành | Địa chỉ nhà |
| Tên công ty, quan hệ như vợ, con, trả hộ | Số tài khoản, số thẻ, số giấy tờ |

Cùng một người giữ cùng một nhãn trong hồ sơ, nên AI vẫn biết ai trả hộ ai. Nhãn đổi giữa các hồ sơ, nên không ghép được thành lịch sử của một người.

## Điều khoản và chốt kiểm soát

| # | Điều khoản mẫu | Chốt trong hệ thống | Tình trạng |
|---|---|---|---|
| 1 | Chỉ dùng dữ liệu để điều tra và soạn phương án cho hồ sơ đang mở. | Mỗi lượt gọi gắn với một hồ sơ của một cửa hàng. Đọc ngoài phạm vi bị từ chối. | Có trong mã |
| 2 | Chỉ gửi phần cần thiết, đã thay tên. | `agents/people.py` thay tên. `agents/pii.py` quét lại toàn bộ lời nhắc trước khi gửi. | Có trong mã. Bộ dò có thể sót tên lạ. |
| 3 | Bảng đối chiếu nhãn với tên không rời máy chủ. Chỉ kế toán của cửa hàng được xem. | Tên đọc từ chứng từ lúc mở màn hình. Không lưu cùng báo cáo, không xuất ra tệp. | Có trong mã |
| 4 | Bên AI không cố nhận dạng lại người trong dữ liệu. | Ràng buộc bằng hợp đồng. | Cần ký |
| 5 | Bên AI không dùng dữ liệu để huấn luyện, không chia cho bên khác. | Ràng buộc bằng hợp đồng và cấu hình tài khoản. | Cần ký |
| 6 | Bên AI xóa lời nhắc và câu trả lời ngay sau khi xử lý, hoặc trong thời hạn ghi ở phụ lục. | Ràng buộc bằng hợp đồng và biên bản xóa. | Cần ký |
| 7 | AI chỉ đề xuất. Người có quyền quyết định mọi khoản tiền. | Mã kiểm số tiền và chứng từ. Kế toán xác nhận, người có quyền ký. | Có trong mã |
| 8 | Chữ trong chứng từ không được ra lệnh cho AI. | Lời nhắc coi chữ là lời khai. Mã chặn đề xuất sai tổng hoặc không có trích dẫn. | Có trong mã |
| 9 | Bên kiểm soát được yêu cầu ngừng dùng AI bất cứ lúc nào. | `FINORA_AI_MODE=off`. Đối soát vẫn chạy bằng quy tắc. | Có trong mã. Mới tắt được cho cả hệ thống, chưa tắt riêng từng cửa hàng. |
| 10 | Khi lộ dữ liệu, bên xử lý báo ngay cho bên kiểm soát để kịp hạn 72 giờ báo cơ quan chuyên trách. | Cần người trực, đầu mối và quy trình diễn tập. | Chưa có |
| 11 | Danh sách bên xử lý phụ được công khai. Thêm bên mới phải báo trước. | Hiện gồm một cổng trung chuyển, một nhà cung cấp mô hình agent và Gemini cho bước kiểm tra. | Cần ký với từng bên |

## Ai phải đồng ý

Tên và nội dung chuyển khoản là dữ liệu của người mua. Chủ cửa hàng đồng ý không thay được cho người mua.

| Căn cứ | Mở được gì |
|---|---|
| Chỉ có cửa hàng đồng ý | Dữ liệu của chính cửa hàng. Chưa đủ để gửi dữ liệu cá nhân của người mua cho AI. |
| Người mua đồng ý trong điều khoản đặt hàng, hoặc việc xử lý là cần thiết để thực hiện thỏa thuận với người mua | Căn cứ xử lý dữ liệu của người mua cho việc đối soát đơn. Luật sư xác nhận căn cứ nào áp dụng. |
| Thêm hợp đồng với bên AI và hồ sơ chuyển dữ liệu ra nước ngoài | Gửi nội dung chuyển khoản, ghi chú và phiếu hỗ trợ cho mô hình ở nước ngoài. |

Câu mẫu cho điều khoản đặt hàng: "Tôi đồng ý để cửa hàng và bên xử lý của cửa hàng dùng nội dung chuyển khoản, ghi chú đơn của tôi để đối soát thanh toán, có hỗ trợ của AI. Tên tôi được thay bằng nhãn trước khi gửi cho AI. Tôi có thể rút lại đồng ý này."

Đồng ý phải tự nguyện, riêng cho từng mục đích, lưu được và rút lại được. Im lặng không phải là đồng ý. Không gộp chung với đồng ý nhận quảng cáo hay xét vốn.

Khi đã đủ mọi căn cứ, Finora vẫn thay tên. Luật giới hạn xử lý trong phạm vi cần thiết, mà việc ghép tiền chỉ cần biết hai chứng từ có cùng một người hay không.

## Việc pháp lý trước khi dùng dữ liệu thật

| Yêu cầu | Vì sao áp dụng |
|---|---|
| Hợp đồng xử lý dữ liệu | Bên xử lý chỉ được nhận dữ liệu cá nhân sau khi có thỏa thuận hoặc hợp đồng. |
| Hồ sơ đánh giá tác động xử lý, gửi trong 60 ngày từ ngày đầu xử lý | Áp dụng cho bên kiểm soát. Hộ kinh doanh và doanh nghiệp siêu nhỏ được miễn trong một số trường hợp. Bên kinh doanh dịch vụ xử lý dữ liệu không thuộc diện miễn. |
| Hồ sơ đánh giá tác động chuyển ra nước ngoài, gửi trong 60 ngày từ ngày đầu chuyển | Dùng nền tảng ngoài Việt Nam để xử lý dữ liệu thu tại Việt Nam được tính là chuyển ra nước ngoài. |
| Phân quyền, xác thực, phân loại rủi ro hệ thống AI | Yêu cầu riêng cho xử lý bằng AI và điện toán đám mây. |
| Rà soát bí mật khách hàng của ngân hàng | Khi dùng báo Có do VPBank cấp trực tiếp. |

**Vì sao đã thay tên mà vẫn làm đủ các việc trên?** Luật chỉ coi dữ liệu là hết tính cá nhân khi không còn xác định được một người và không tái nhận dạng về sau. Kế toán vẫn cần tra "Người A là ai", nên Finora chọn cách hiểu thận trọng: dữ liệu gửi đi vẫn là dữ liệu cá nhân. Việc thay tên làm giảm thiệt hại nếu lộ, không thay cho hợp đồng.

**Phương án thay thế.** Đặt mô hình trong hạ tầng ở Việt Nam thì không phải chuyển ra nước ngoài. Cần đo lại chất lượng vì kết quả hiện có thuộc về mô hình đang dùng.

## Nguồn và giới hạn

- Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, hiệu lực 01/01/2026. Nhóm đọc qua [tài liệu quán triệt nội dung luật](https://www.tgu.edu.vn/upload/files/Tailieu-gioithieu-LuatBaovedulieucanhan.pdf), mục khử nhận dạng, chuyển dữ liệu xuyên biên giới, đánh giá tác động, thông báo vi phạm, AI và trách nhiệm các bên.
- [Bản tin pháp lý của EY, 07/2025](https://www.ey.com/content/dam/ey-unified-site/ey-com/vi-vn/technical/tax/documents/legal-alert-july-2025-personal-data-protection-law-vn.pdf).
- Chưa đọc được toàn văn Nghị định 356/2025/NĐ-CP về thành phần hồ sơ và Nghị định 117/2018/NĐ-CP về thông tin khách hàng của ngân hàng. Luật sư cần đối chiếu văn bản gốc.
