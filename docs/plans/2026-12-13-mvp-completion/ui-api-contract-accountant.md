# P3a → P2 · Hợp đồng không gian kế toán

`M=/api/merchants/{mid}`, `C=M/cases/{case_key}`, `P=M/proposals/{proposal_id}`. Encode từng segment. GET không body, POST JSON. Mọi request gửi `X-Finora-Principal` (ACC-LEHA, ACC-MAI, ACC-KHOA); server kiểm role/scope và gắn actor, không tin client. Đây là đặc tả tích hợp, không phải tuyên bố mọi route đã triển khai.

| Method + path | Query / JSON body | Response / nguồn |
|---|---|---|
| GET /api/principals | không | principals: account_id/name/role từ governance.identity, danh tính demo cho phép chọn |
| GET M/workspace | không; lọc/tìm trên snapshot | merchant_id/as_of/release_id từ C02; queue từ resolution.queue, alerts từ knowledge |
| GET C/workspace | không | snapshot 6 bước cùng release, mapping dưới |
| POST C/investigation/run | `{}`; tùy chọn `?mode=fallback` | report từ investigation.run_investigation |
| POST C/disposition | `{"disposition":"confirmed","corrected_code":null,"note":"Đã rà chứng từ","save_as_knowledge":true}` | disposition của người dùng + cause_status không đổi. corrected cần mã; rejected không đổi kết luận engine |
| GET M/knowledge | tùy chọn `?status=&tier=` | items từ knowledge; không lọc trả toàn bộ |
| POST M/knowledge/{item_id}/confirm | `{"version":1}` | item sau xác nhận |
| POST M/knowledge/{item_id}/reject | `{"version":1,"reason":"Chưa đủ chứng từ"}` | item bị bác |
| POST M/knowledge/notes | `{"statement":"Kiểm tra theo vận đơn.","subject":{"channel":"COD"},"source_refs":[]}` | item do người xác nhận, không phải bằng chứng tiền về |
| POST M/alerts/{alert_id}/escalate | `{}` | alert có escalated_to_owner_by, báo nội bộ |
| POST C/propose | `{}` | proposal từ recovery + resolution, gắn version và yêu cầu duyệt; wait/no_action theo lifecycle |
| POST P/approve | `{"version":1,"note":"Đã kiểm tra"}` | approval từ governance/approval, resolution ghi lifecycle |
| POST P/reject | `{"version":1,"note":"Bổ sung bảng kê"}` | approval decision reject |
| POST C/handoff | `{}` | handoff từ resolution; kiểm active binding và đủ lượt duyệt; chỉ mô phỏng |
| POST C/progress | `{"status":"partner_acknowledged","note":"Đã tiếp nhận"}` | progress từ resolution.report_progress; chỉ kế toán sau bàn giao; không ghi tiền về |

## Trường và bất biến

- `case` và mỗi dòng `queue`: case_key/merchant_id/release_id/primary_code/money_state/amount_at_stake_vnd/customer_money/involves_books/cause_status/first_divergence_step từ contracts.case_refs; deadline/status từ resolution; title/summary/partner từ presentation + finding. Thứ tự queue do backend quyết định: tiền khách → hạn → rủi ro → tiền. Null là chưa biết, không phải 0. Tiền nguyên VND, ngày ISO YYYY-MM-DD, timestamp ISO có múi giờ.
- `trace` từ contracts.case_trace; expected/actual/deduction_vnd có thể null. `evidence` là dictionary theo ref với label/detail từ snapshot đã che PII của case, không truy cập raw record. Chỉ số liệu C02, không lấy tiền từ văn bản AI. Bước lệch đầu chỉ là vị trí.
- `report` là InvestigationReport: explanation theo vai trò, source ai/fallback, claims có ref/stance/field/relation/value; missing_data có what/holder. human_disposition từ investigation.human, độc lập với engine. `knowledge`/`items` là KnowledgeItem: tier = loại, evidence_basis = cơ sở, status = vòng đời, version chống ghi đè. `similar_cases` là SimilarCase, không chứng minh nguyên nhân. `alerts` là PatternAlert kèm title/summary do presentation viết.
- `proposal` là ResolutionProposal: valid_actions, lựa chọn action_code, rationale, checklist, draft_package, recoverable_vnd/amount_basis (không phải tiền đã về), approval_requirement do governance tính. `approvals` chỉ cho version active. `status,handoff,progress,outcome` từ resolution; outcome chiếu amount_vnd,attribution,evidence_refs,simulated. Phân biệt self_arrived / after_intervention / attributed_recovery. Chưa có kết quả trả null; list rỗng trả []. CaseOutcomeRecorded kích hoạt cập nhật tri thức, không đánh dấu resolved qua progress.
- Giữ tương thích GET /api/account, M/view, M/orders?q=&state=&page=&size=. Order row thêm contractual_net_vnd và expected_payout_date nullable từ C02; không dùng payable thay net.

## Lỗi chung (áp dụng từng endpoint)

400 `{"error":"invalid_input"}`; 403 `{"error":"forbidden"}` sai role/scope hoặc trùng người duyệt; 404 `{"error":"case not found"}` tài nguyên không tồn tại; 409 `{"error":"stale_version"}` version/release/transition cũ: đọc lại, không tự gửi lại; 503 `{"error":"unavailable"}`. Chỉ 404 chưa đăng ký route mới dùng fixture; không fallback khi 403/409, mất mạng hoặc 5xx. Demo không ghi dữ liệu thật.

Các mã tiến độ hợp lệ: `submitted`, `partner_acknowledged`, `partner_requested_evidence`, `partner_declined`, `partner_reported_paid`, `no_response`. Chỉ hồ sơ đã bàn giao mới ghi được. Nếu một POST chưa đăng ký trong khi đang xem dữ liệu thật, adapter dừng thao tác và yêu cầu tải lại trước khi dùng fixture. Không bao giờ phát lại lệnh đó trên fixture hoặc ghi hồ sơ mẫu vào API thật.

Trong mock, dữ liệu tiền và đơn đến từ snapshot `/view` và `/orders` đã xuất của bốn cửa hàng demo. Các tri thức, cảnh báo, báo cáo, ngưỡng và diễn biến duyệt là dữ liệu minh họa hợp đồng, không phải kết luận thực tế của P1. Không bổ sung người mua vào snapshot. Trong ví dụ Order Forecast, `ORD-02186` có `contractual_net_vnd: 120990`, `expected_payout_date: "2026-12-02"`; nếu backend cũ chưa chiếu trường thì hiển thị chưa có số/ngày, không điền 0 hay thay bằng giá đơn.

## Ví dụ JSON đầy đủ theo từng endpoint

Các response dưới đây được lấy trực tiếp từ adapter với `?mock=1`. ID của fixture là opaque; route thật có thể trả ID khác. Ba danh tính demo có phạm vi theo từng cửa hàng. Ví dụ các thao tác bác/duyệt dùng trạng thái độc lập để không bác phiên bản đã duyệt.

### GET /api/principals

Response 200:

```json
{
  "principals": [
    {
      "account_id": "ACC-LEHA",
      "name": "Lê Hà",
      "role": "owner",
      "roles": {
        "MCH-018": "owner",
        "MCH-011": "owner",
        "MCH-003": "manager",
        "MCH-005": "manager"
      }
    },
    {
      "account_id": "ACC-MAI",
      "name": "Nguyễn Thu Mai",
      "role": "accountant",
      "roles": {
        "MCH-018": "accountant",
        "MCH-011": "accountant",
        "MCH-003": "accountant",
        "MCH-005": "accountant"
      }
    },
    {
      "account_id": "ACC-KHOA",
      "name": "Phạm Minh Khoa",
      "role": "accountant",
      "roles": {
        "MCH-018": "accountant",
        "MCH-011": "accountant",
        "MCH-003": "accountant",
        "MCH-005": "accountant"
      }
    }
  ]
}
```

### GET /api/merchants/MCH-018/workspace

Response 200:

```json
{
  "merchant_id": "MCH-018",
  "release_id": "REL-89e2fac6d4855bf97da49f10",
  "as_of": "2026-12-02",
  "queue": [
    {
      "case_key": "ORD-00047",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "COD_NOT_REMITTED",
      "money_state": "short",
      "amount_at_stake_vnd": 418460,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "carrier_remittance",
      "deadline": "2026-09-15",
      "status": "proposed",
      "title": "J&T chưa nộp tiền thu hộ",
      "summary": "J&T đã thu 436.000 ₫. Sau phí, cửa hàng còn phải nhận 418.460 ₫. Hạn nộp hết 15/09, đến 02/12 chưa có báo có.",
      "partner": "J&T"
    },
    {
      "case_key": "ORD-00394",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "SHIPPING_OMITTED",
      "money_state": "short",
      "amount_at_stake_vnd": 35000,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "payment",
      "deadline": "2026-09-18",
      "status": "proposed",
      "title": "OnePay trả thiếu tiền ship",
      "summary": "Dòng bán chỉ có tiền hàng, thiếu phí ship khách đã trả. Cửa hàng nhận thiếu 35.000 ₫.",
      "partner": "OnePay"
    },
    {
      "case_key": "ORD-00710",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "COD_NOT_REMITTED",
      "money_state": "short",
      "amount_at_stake_vnd": 743510,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "carrier_remittance",
      "deadline": "2026-10-08",
      "status": "proposed",
      "title": "GHN chưa nộp tiền thu hộ",
      "summary": "GHN đã thu 766.000 ₫. Sau phí, cửa hàng còn phải nhận 743.510 ₫. Hạn nộp hết 08/10, đến 02/12 chưa có báo có.",
      "partner": "GHN"
    },
    {
      "case_key": "ORD-01107",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "SHIPPING_OMITTED",
      "money_state": "short",
      "amount_at_stake_vnd": 35000,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "payment",
      "deadline": "2026-10-15",
      "status": "proposed",
      "title": "OnePay trả thiếu tiền ship",
      "summary": "Dòng bán chỉ có tiền hàng, thiếu phí ship khách đã trả. Cửa hàng nhận thiếu 35.000 ₫.",
      "partner": "OnePay"
    },
    {
      "case_key": "ORD-01213",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "SETTLEMENT_LATE",
      "money_state": "short",
      "amount_at_stake_vnd": 335920,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "payment",
      "deadline": "2026-10-19",
      "status": "proposed",
      "title": "ZaloPay chưa trả tiền đơn",
      "summary": "Giao dịch thành công nhưng chưa có dòng quyết toán. Hết hạn kể cả ân hạn ngày 19/10.",
      "partner": "ZaloPay"
    },
    {
      "case_key": "ORD-02290",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "IN_TRANSIT",
      "money_state": "in_transit",
      "amount_at_stake_vnd": 379225,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "unknown",
      "first_divergence_step": null,
      "deadline": "2026-12-02",
      "status": "watching",
      "title": "Tiền MoMo còn trong hạn",
      "summary": "Dự kiến về 01/12. Còn trong hạn đến 02/12. Finora kiểm lại ngày 03/12.",
      "partner": "MoMo"
    },
    {
      "case_key": "ORD-02259",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "IN_TRANSIT",
      "money_state": "in_transit",
      "amount_at_stake_vnd": 221000,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "unknown",
      "first_divergence_step": null,
      "deadline": "2026-12-02",
      "status": "watching",
      "title": "Tiền VietQR còn trong hạn",
      "summary": "Dự kiến về 01/12. Còn trong hạn đến 02/12. Finora kiểm lại ngày 03/12.",
      "partner": "VietQR"
    },
    {
      "case_key": "ORD-02323",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "IN_TRANSIT",
      "money_state": "in_transit",
      "amount_at_stake_vnd": 387559,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "unknown",
      "first_divergence_step": null,
      "deadline": "2026-12-03",
      "status": "watching",
      "title": "Tiền VNPAY còn trong hạn",
      "summary": "Dự kiến về 02/12. Còn trong hạn đến 03/12. Finora kiểm lại ngày 04/12.",
      "partner": "VNPAY"
    },
    {
      "case_key": "ORD-02286",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "IN_TRANSIT",
      "money_state": "in_transit",
      "amount_at_stake_vnd": 212005,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "unknown",
      "first_divergence_step": null,
      "deadline": "2026-12-03",
      "status": "watching",
      "title": "Tiền OnePay còn trong hạn",
      "summary": "Dự kiến về 02/12. Còn trong hạn đến 03/12. Finora kiểm lại ngày 04/12.",
      "partner": "OnePay"
    },
    {
      "case_key": "ORD-02186",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "IN_TRANSIT",
      "money_state": "in_transit",
      "amount_at_stake_vnd": 120990,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "unknown",
      "first_divergence_step": null,
      "deadline": "2026-12-03",
      "status": "watching",
      "title": "Tiền GHTK còn trong hạn",
      "summary": "Dự kiến về 02/12. Còn trong hạn đến 03/12. Finora kiểm lại ngày 04/12.",
      "partner": "GHTK"
    },
    {
      "case_key": "ORD-02343",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "IN_TRANSIT",
      "money_state": "in_transit",
      "amount_at_stake_vnd": 191090,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "unknown",
      "first_divergence_step": null,
      "deadline": "2026-12-04",
      "status": "watching",
      "title": "Tiền MoMo còn trong hạn",
      "summary": "Dự kiến về 03/12. Còn trong hạn đến 04/12. Finora kiểm lại ngày 07/12.",
      "partner": "MoMo"
    },
    {
      "case_key": "ORD-00085",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "FALSE_PAYMENT_SUCCESS",
      "money_state": "short",
      "amount_at_stake_vnd": 263000,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "payment",
      "deadline": null,
      "status": "proposed",
      "title": "Máy báo đã thu nhưng không có tiền",
      "summary": "OMS và sổ ghi đã thu 263.000 ₫, nhưng cổng không có giao dịch thành công và sao kê không có báo có.",
      "partner": "VNPAY"
    },
    {
      "case_key": "ORD-01676",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "PARTIAL_PAYMENT",
      "money_state": "short",
      "amount_at_stake_vnd": 23000,
      "customer_money": false,
      "involves_books": false,
      "cause_status": "verified",
      "first_divergence_step": "payment",
      "deadline": null,
      "status": "proposed",
      "title": "Khách thanh toán thiếu",
      "summary": "Đã giao hàng, khách mới trả 71.000 ₫. Còn thiếu 23.000 ₫.",
      "partner": "Khách hàng"
    },
    {
      "case_key": "BOOKS-FEE_NOT_ACCRUED",
      "merchant_id": "MCH-018",
      "release_id": "REL-89e2fac6d4855bf97da49f10",
      "primary_code": "FEE_NOT_ACCRUED",
      "money_state": "books_only",
      "amount_at_stake_vnd": null,
      "customer_money": false,
      "involves_books": true,
      "cause_status": "verified",
      "first_divergence_step": "books",
      "deadline": null,
      "status": "proposed",
      "title": "Phí cổng chưa ghi vào sổ",
      "summary": "Phí trên bảng kê đúng hợp đồng, tiền đã về, nhưng sổ chưa ghi chi phí. Có 1 đơn cần rà soát, tách biệt với trạng thái thu tiền.",
      "partner": "Sổ kế toán"
    }
  ],
  "alerts": [
    {
      "alert_id": "ALT-MCH-018-cod",
      "merchant_id": "MCH-018",
      "type": "recurring",
      "subject": {
        "code": "COD_NOT_REMITTED"
      },
      "case_keys": [
        "ORD-00047",
        "ORD-00710"
      ],
      "metric": {
        "count": 2
      },
      "threshold": {
        "count": 2
      },
      "created_at": "2026-12-02T10:00:00+07:00",
      "escalated_to_owner_by": null,
      "title": "Chậm nộp tiền thu hộ lặp lại",
      "summary": "2 hồ sơ COD cần đối chiếu với hãng vận chuyển."
    },
    {
      "alert_id": "ALT-MCH-018-channel",
      "merchant_id": "MCH-018",
      "type": "channel_concentration",
      "subject": {
        "channel": "COD"
      },
      "case_keys": [
        "ORD-00047",
        "ORD-00710"
      ],
      "metric": {
        "count": 2,
        "total": 7
      },
      "threshold": {
        "count": 2
      },
      "created_at": "2026-12-02T10:00:00+07:00",
      "escalated_to_owner_by": null,
      "title": "Khoản thiếu tập trung ở kênh COD",
      "summary": "2 trên 7 hồ sơ thiếu tiền thuộc kênh này."
    }
  ]
}
```

### GET /api/merchants/MCH-018/cases/ORD-00047/workspace

Response 200:

```json
{
  "case": {
    "case_key": "ORD-00047",
    "merchant_id": "MCH-018",
    "release_id": "REL-89e2fac6d4855bf97da49f10",
    "primary_code": "COD_NOT_REMITTED",
    "money_state": "short",
    "amount_at_stake_vnd": 418460,
    "customer_money": false,
    "involves_books": false,
    "cause_status": "verified",
    "first_divergence_step": "carrier_remittance",
    "deadline": "2026-09-15",
    "status": "proposed",
    "title": "J&T chưa nộp tiền thu hộ",
    "summary": "J&T đã thu 436.000 ₫. Sau phí, cửa hàng còn phải nhận 418.460 ₫. Hạn nộp hết 15/09, đến 02/12 chưa có báo có.",
    "partner": "J&T"
  },
  "trace": [
    {
      "step": "order",
      "expected_vnd": 436000,
      "actual_vnd": 436000,
      "deduction_vnd": null,
      "status": "ok",
      "source_refs": [
        "sales_orders:ORD-00047"
      ]
    },
    {
      "step": "carrier_collection",
      "expected_vnd": 436000,
      "actual_vnd": 436000,
      "deduction_vnd": null,
      "status": "ok",
      "source_refs": []
    },
    {
      "step": "carrier_fee",
      "expected_vnd": 17540,
      "actual_vnd": null,
      "deduction_vnd": null,
      "status": "missing",
      "source_refs": []
    },
    {
      "step": "carrier_remittance",
      "expected_vnd": 418460,
      "actual_vnd": null,
      "deduction_vnd": null,
      "status": "diverged",
      "source_refs": []
    },
    {
      "step": "bank",
      "expected_vnd": 418460,
      "actual_vnd": null,
      "deduction_vnd": null,
      "status": "missing",
      "source_refs": []
    }
  ],
  "report": {
    "report_id": "INV-ORD-00047",
    "case_key": "ORD-00047",
    "merchant_id": "MCH-018",
    "release_id": "REL-89e2fac6d4855bf97da49f10",
    "cause_codes": [
      "COD_NOT_REMITTED"
    ],
    "cause_status": "verified",
    "ai_assessment": "insufficient",
    "explanation": {
      "accountant": "J&T đã thu 436.000 ₫. Sau phí, cửa hàng còn phải nhận 418.460 ₫. Hạn nộp hết 15/09, đến 02/12 chưa có báo có.",
      "owner": "J&T chưa nộp tiền thu hộ"
    },
    "claims": [],
    "rejected_claims": [],
    "missing_data": [
      {
        "what": "Bảng kê chuyển tiền theo mã vận đơn",
        "holder": "J&T"
      }
    ],
    "amount_at_stake_vnd": 418460,
    "responsible_party": "J&T",
    "knowledge_used": [],
    "similar_cases": [],
    "questions_for_accountant": [
      "Cửa hàng đã nhận được chứng từ bổ sung sau ngày chốt chưa?"
    ],
    "proposed_hypotheses": [],
    "source": "fallback",
    "model": null,
    "prompt_version": "investigation.v1",
    "cache_key": null,
    "trace": {}
  },
  "human_disposition": null,
  "knowledge": [
    {
      "item_id": "KNW-MCH-018-observed",
      "merchant_id": "MCH-018",
      "tier": "observed",
      "status": "active",
      "evidence_basis": "record_backed",
      "subject": {
        "code": "COD_NOT_REMITTED"
      },
      "statement": "Có 2 hồ sơ thu hộ chưa nộp trong bản chốt này.",
      "source_refs": [
        "sales_orders:ORD-00047",
        "sales_orders:ORD-00710"
      ],
      "created_by": "knowledge",
      "confirmed_by": null,
      "version": 1,
      "valid_from": "2026-09-01",
      "valid_to": null,
      "invalidated_by": null
    },
    {
      "item_id": "KNW-MCH-018-handover",
      "merchant_id": "MCH-018",
      "tier": "verified",
      "status": "active",
      "evidence_basis": "human_confirmed",
      "subject": {
        "channel": "COD"
      },
      "statement": "Đối chiếu mã đơn với bảng kê trước khi lập hồ sơ tra soát.",
      "source_refs": [],
      "created_by": "ACC-MAI",
      "confirmed_by": "ACC-MAI",
      "version": 1,
      "valid_from": "2026-09-01",
      "valid_to": null,
      "invalidated_by": null
    }
  ],
  "similar_cases": [
    {
      "case_key": "ORD-00710",
      "score": 0.8,
      "matched_features": [
        "primary_code"
      ],
      "outcome": {}
    }
  ],
  "proposal": {
    "proposal_id": "PR-ORD-00047",
    "case_key": "ORD-00047",
    "version": 1,
    "action_code": "claim_cod",
    "action_kind": "claim",
    "recheck_on": null,
    "rationale": "Tra soát với J&T",
    "knowledge_cited": [],
    "responsible_party": "J&T",
    "evidence_checklist": [
      "Mã đơn và vận đơn",
      "Bảng kê thu hộ",
      "Sao kê tài khoản nhận"
    ],
    "recoverable_vnd": 418460,
    "amount_basis": "net",
    "priority_rank": 1,
    "preconditions": [],
    "approval_requirement": {
      "approvers_required": 1,
      "reason": "named_approver_required"
    },
    "draft_package": {
      "subject": "J&T chưa nộp tiền thu hộ",
      "body": "Kính gửi J&T, vui lòng đối chiếu hồ sơ ORD-00047 và cung cấp chứng từ liên quan."
    },
    "source": "fallback",
    "valid_actions": [
      "claim_cod"
    ],
    "involves_books": false
  },
  "approvals": [],
  "status": "proposed",
  "handoff": null,
  "progress": [],
  "outcome": null,
  "evidence": {
    "sales_orders:ORD-00047": {
      "label": "Đơn bán hàng",
      "detail": "ORD-00047 · COD · J&T. Đã giao và thu tiền."
    }
  }
}
```

### POST /api/merchants/MCH-018/cases/ORD-00047/investigation/run

Body: `{}`

Response 200:

```json
{
  "report": {
    "report_id": "INV-ORD-00047",
    "case_key": "ORD-00047",
    "merchant_id": "MCH-018",
    "release_id": "REL-89e2fac6d4855bf97da49f10",
    "cause_codes": [
      "COD_NOT_REMITTED"
    ],
    "cause_status": "verified",
    "ai_assessment": "insufficient",
    "explanation": {
      "accountant": "J&T đã thu 436.000 ₫. Sau phí, cửa hàng còn phải nhận 418.460 ₫. Hạn nộp hết 15/09, đến 02/12 chưa có báo có.",
      "owner": "J&T chưa nộp tiền thu hộ"
    },
    "claims": [],
    "rejected_claims": [],
    "missing_data": [
      {
        "what": "Bảng kê chuyển tiền theo mã vận đơn",
        "holder": "J&T"
      }
    ],
    "amount_at_stake_vnd": 418460,
    "responsible_party": "J&T",
    "knowledge_used": [],
    "similar_cases": [],
    "questions_for_accountant": [
      "Cửa hàng đã nhận được chứng từ bổ sung sau ngày chốt chưa?"
    ],
    "proposed_hypotheses": [],
    "source": "fallback",
    "model": null,
    "prompt_version": "investigation.v1",
    "cache_key": null,
    "trace": {}
  }
}
```

### POST /api/merchants/MCH-018/cases/ORD-00047/disposition

Body: `{"disposition":"confirmed","corrected_code":null,"note":"Cần bảng kê kỳ sau.","save_as_knowledge":false}`

Response 200:

```json
{
  "disposition": {
    "disposition": "confirmed",
    "corrected_code": null,
    "note": "Cần bảng kê kỳ sau.",
    "save_as_knowledge": false,
    "case_key": "ORD-00047",
    "actor": "ACC-MAI",
    "at": "2026-12-13T03:44:08.871Z"
  },
  "cause_status": "verified"
}
```

### GET /api/merchants/MCH-018/knowledge

Response 200:

```json
{
  "items": [
    {
      "item_id": "KNW-MCH-018-observed",
      "merchant_id": "MCH-018",
      "tier": "observed",
      "status": "active",
      "evidence_basis": "record_backed",
      "subject": {
        "code": "COD_NOT_REMITTED"
      },
      "statement": "Có 2 hồ sơ thu hộ chưa nộp trong bản chốt này.",
      "source_refs": [
        "sales_orders:ORD-00047",
        "sales_orders:ORD-00710"
      ],
      "created_by": "knowledge",
      "confirmed_by": null,
      "version": 1,
      "valid_from": "2026-09-01",
      "valid_to": null,
      "invalidated_by": null
    },
    {
      "item_id": "KNW-MCH-018-handover",
      "merchant_id": "MCH-018",
      "tier": "verified",
      "status": "active",
      "evidence_basis": "human_confirmed",
      "subject": {
        "channel": "COD"
      },
      "statement": "Đối chiếu mã đơn với bảng kê trước khi lập hồ sơ tra soát.",
      "source_refs": [],
      "created_by": "ACC-MAI",
      "confirmed_by": "ACC-MAI",
      "version": 1,
      "valid_from": "2026-09-01",
      "valid_to": null,
      "invalidated_by": null
    },
    {
      "item_id": "KNW-MCH-018-review",
      "merchant_id": "MCH-018",
      "tier": "hypothesis",
      "status": "pending",
      "evidence_basis": "record_backed",
      "subject": {
        "channel": "COD"
      },
      "statement": "Kiểm tra khả năng đối tác gộp nhiều đơn vào một lần chuyển tiền.",
      "source_refs": [],
      "created_by": "knowledge",
      "confirmed_by": null,
      "version": 1,
      "valid_from": "2026-09-01",
      "valid_to": null,
      "invalidated_by": null
    },
    {
      "item_id": "KNW-MCH-018-old",
      "merchant_id": "MCH-018",
      "tier": "verified",
      "status": "expired",
      "evidence_basis": "human_confirmed",
      "subject": {
        "channel": "COD"
      },
      "statement": "Dùng lịch đối chiếu cũ cho kỳ tháng 9.",
      "source_refs": [],
      "created_by": "ACC-MAI",
      "confirmed_by": "ACC-MAI",
      "version": 1,
      "valid_from": "2026-09-01",
      "valid_to": "2026-11-01",
      "invalidated_by": "valid_to"
    }
  ]
}
```

### POST /api/merchants/MCH-018/knowledge/KNW-MCH-018-review/confirm

Body: `{"version":1}`

Response 200:

```json
{
  "item": {
    "item_id": "KNW-MCH-018-review",
    "merchant_id": "MCH-018",
    "tier": "verified",
    "status": "active",
    "evidence_basis": "human_confirmed",
    "subject": {
      "channel": "COD"
    },
    "statement": "Kiểm tra khả năng đối tác gộp nhiều đơn vào một lần chuyển tiền.",
    "source_refs": [],
    "created_by": "knowledge",
    "confirmed_by": "ACC-MAI",
    "version": 2,
    "valid_from": "2026-09-01",
    "valid_to": null,
    "invalidated_by": null
  }
}
```

### POST /api/merchants/MCH-018/knowledge/KNW-MCH-018-review/reject

Body: `{"version":1,"reason":"Chưa đủ bằng chứng."}`

Response 200:

```json
{
  "item": {
    "item_id": "KNW-MCH-018-review",
    "merchant_id": "MCH-018",
    "tier": "hypothesis",
    "status": "rejected",
    "evidence_basis": "record_backed",
    "subject": {
      "channel": "COD"
    },
    "statement": "Kiểm tra khả năng đối tác gộp nhiều đơn vào một lần chuyển tiền.",
    "source_refs": [],
    "created_by": "knowledge",
    "confirmed_by": null,
    "version": 2,
    "valid_from": "2026-09-01",
    "valid_to": null,
    "invalidated_by": null
  }
}
```

### POST /api/merchants/MCH-018/knowledge/notes

Body: `{"statement":"Rà mã vận đơn trước khi liên hệ.","subject":{"channel":"COD"},"source_refs":[]}`

Response 200:

```json
{
  "item": {
    "item_id": "KNW-1ec62794-7c19-452e-a326-69b26a89f86f",
    "merchant_id": "MCH-018",
    "tier": "verified",
    "status": "active",
    "evidence_basis": "human_confirmed",
    "subject": {
      "channel": "COD"
    },
    "statement": "Rà mã vận đơn trước khi liên hệ.",
    "source_refs": [],
    "created_by": "ACC-MAI",
    "confirmed_by": "ACC-MAI",
    "version": 1,
    "valid_from": "2026-12-13T03:44:08.882Z",
    "valid_to": null,
    "invalidated_by": null
  }
}
```

### POST /api/merchants/MCH-018/alerts/ALT-MCH-018-cod/escalate

Body: `{}`

Response 200:

```json
{
  "alert": {
    "alert_id": "ALT-MCH-018-cod",
    "merchant_id": "MCH-018",
    "type": "recurring",
    "subject": {
      "code": "COD_NOT_REMITTED"
    },
    "case_keys": [
      "ORD-00047",
      "ORD-00710"
    ],
    "metric": {
      "count": 2
    },
    "threshold": {
      "count": 2
    },
    "created_at": "2026-12-02T10:00:00+07:00",
    "escalated_to_owner_by": "ACC-MAI",
    "title": "Chậm nộp tiền thu hộ lặp lại",
    "summary": "2 hồ sơ COD cần đối chiếu với hãng vận chuyển."
  }
}
```

### POST /api/merchants/MCH-018/cases/ORD-00047/propose

Body: `{}`

Response 200:

```json
{
  "proposal": {
    "proposal_id": "PR-ORD-00047",
    "case_key": "ORD-00047",
    "version": 1,
    "action_code": "claim_cod",
    "action_kind": "claim",
    "recheck_on": null,
    "rationale": "Tra soát với J&T",
    "knowledge_cited": [],
    "responsible_party": "J&T",
    "evidence_checklist": [
      "Mã đơn và vận đơn",
      "Bảng kê thu hộ",
      "Sao kê tài khoản nhận"
    ],
    "recoverable_vnd": 418460,
    "amount_basis": "net",
    "priority_rank": 1,
    "preconditions": [],
    "approval_requirement": {
      "approvers_required": 1,
      "reason": "named_approver_required"
    },
    "draft_package": {
      "subject": "J&T chưa nộp tiền thu hộ",
      "body": "Kính gửi J&T, vui lòng đối chiếu hồ sơ ORD-00047 và cung cấp chứng từ liên quan."
    },
    "source": "fallback",
    "valid_actions": [
      "claim_cod"
    ],
    "involves_books": false
  }
}
```

### POST /api/merchants/MCH-018/proposals/PR-ORD-00047/approve

Body: `{"version":1,"note":"Đã rà chứng từ."}`

Response 200:

```json
{
  "approval": {
    "proposal_id": "PR-ORD-00047",
    "proposal_version": 1,
    "actor": "ACC-MAI",
    "role": "accountant",
    "decision": "approve",
    "note": "Đã rà chứng từ.",
    "at": "2026-12-13T03:44:08.884Z",
    "step": 1
  }
}
```

### POST /api/merchants/MCH-018/proposals/PR-ORD-00047/reject

Body: `{"version":1,"note":"Cần bổ sung bảng kê."}`

Response 200:

```json
{
  "approval": {
    "proposal_id": "PR-ORD-00047",
    "proposal_version": 1,
    "actor": "ACC-MAI",
    "role": "accountant",
    "decision": "reject",
    "note": "Cần bổ sung bảng kê.",
    "at": "2026-12-13T03:44:08.895Z",
    "step": 1
  }
}
```

### POST /api/merchants/MCH-018/cases/ORD-00047/handoff

Body: `{}`

Response 200:

```json
{
  "handoff": {
    "handoff_id": "HOF-ORD-00047",
    "merchant_id": "MCH-018",
    "case_key": "ORD-00047",
    "proposal_id": "PR-ORD-00047",
    "proposal_version": 1,
    "scope_key": "ORD-00047",
    "actor": "ACC-MAI",
    "at": "2026-12-13T03:44:08.895Z",
    "mode": "simulated",
    "label": "MÔ PHỎNG — Finora không gửi thật",
    "simulated": true,
    "package": {
      "subject": "J&T chưa nộp tiền thu hộ",
      "body": "Kính gửi J&T, vui lòng đối chiếu hồ sơ ORD-00047 và cung cấp chứng từ liên quan."
    }
  }
}
```

### POST /api/merchants/MCH-018/cases/ORD-00047/progress

Body: `{"status":"partner_acknowledged","note":"Đã tiếp nhận."}`

Response 200:

```json
{
  "progress": {
    "status": "partner_acknowledged",
    "note": "Đã tiếp nhận.",
    "actor": "ACC-MAI",
    "at": "2026-12-13T03:44:08.895Z",
    "handoff_id": "HOF-ORD-00047",
    "label": "MÔ PHỎNG",
    "simulated": true
  }
}
```
