# P3b → P2: HTTP cho màn chủ doanh nghiệp

Đây là **hợp đồng đề xuất**, không phải danh sách route đã triển khai. JSON examples đầy đủ tại cuối tài liệu. Không gửi bản ghi người mua thô, prompt hoặc số tài khoản. Các tên/chi tiết bằng chứng do C13 che ở server. Client không suy đoán ngưỡng, số tiền, trạng thái hoặc eligibility.

## Giao thức chung
- Same-origin JSON, header `X-Finora-Principal` (identity demo §6, không phải cơ chế xác thực production). Chỉ account có scope owner được dùng workspace; C11 xác minh trên từng merchant, không tin role/actor trong body. Không có header → principal demo mặc định theo cấu hình backend.
- Mọi `_vnd` = VND nguyên; null = thiếu quan sát, khác số 0. Ngày ISO YYYY-MM-DD, timestamp ISO 8601 có offset. 100 bps = 1%. ISO weeks, múi giờ kinh doanh Việt Nam. C13 trả copy tiếng Việt.
- Tất cả: 400 `{"error":"invalid_request"}` (period/enum/body không hợp lệ); 403 `{"error":"forbidden"}` (sai role hoặc scope, signer trùng); 404 `{"error":"resource_not_found"}` (hồ sơ không tồn tại); 503 `{"error":"unavailable"}`. **Chỉ** route-level 404 `{"error":"not found"}` / `endpoint_not_implemented` được preview bằng fixture có nhãn. Mọi POST dùng 409 `{"error":"stale_version"}` khi active version, trạng thái hoặc tính hợp lệ thay đổi; refresh và yêu cầu người dùng quyết định lại. GET không CAS. Không retry lệnh tự động.

## Endpoint và nguồn trường (§5)
1. `GET /api/owner/dashboard?period=28d[&merchant_id=MCH-018]`. `28d|7d` tính lùi từ cutoff, mặc định 28d. C11/account cấp `directory` (luôn trọn danh mục được phép); mọi phần khác đã lọc theo kỳ/shop, không lộ từng đơn. C02 release → `as_of`, `start`, `end`, `period`, `totals`, `stores`, `channels`, `weekly`. `sales_vnd` = doanh thu bán hàng không gồm `non_sales_vnd` (credit không phải bán), `due_vnd` = contractual net, `received_vnd` = tiền bán hàng đã nhận, `within_vnd` = chưa đến hạn, `overdue_vnd` = quá hạn cần kiểm tra, `refund_vnd` = phải hoàn khách, không cộng vào thiếu. `fee_bps` tính trên tổng tử/mẫu cùng basis, không bình quân tỷ lệ. `weekly_sales_vnd` cùng thứ tự với `weekly`; bucket theo ngày bán/ngày nhận, cắt theo kỳ. `issues` = cảnh báo C14 kế toán đã báo chủ + người phụ trách C06. `approvals_count` từ inbox C11/C06. `recovered` từ C06 outcomes có bằng chứng C02: tự về / về sau xử lý (không tự quy công cho Finora) / mô phỏng riêng, không cộng mô phỏng vào tiền thật.
2. `GET /api/owner/approvals[?merchant_id=MCH-018]`. C06 active lifecycle + C05 ResolutionProposal + C11 approval bước 1. `items` chỉ gồm proposal đang chờ bước 2 hợp quyền. `amount_vnd` = recoverable_vnd, `amount_basis`, `rationale`, `next_action`, `source` (ai/fallback) từ C05. `reason` do C11 quyết định; `first` từ ApprovalRecord; `evidence` là ref/label/detail đã che, từ checklist và case trace C02/C05.
3. `POST /api/merchants/{mid}/cases/{case_key}/approvals/step-2`. Body `{"proposal_id":"PROP-41","proposal_version":2,"decision":"approve","note":""}`; reject cần note. C10 → C11 kiểm active version và signer độc lập; ghi Z9 + C06 lifecycle. Chỉ duyệt, không gửi, không hạch toán. Trả status và ApprovalRecord.
4. `GET /api/merchants/{mid}/channels`. C13 chiếu C02 `analytics.channel_baseline` thành nhóm theo **kênh bán**. `fee_vnd`, `fee_base_vnd`, `fee_samples` = tử, mẫu và cỡ mẫu cho `fee_bps`. Không phải báo giá nhà cung cấp.
5. `GET /api/merchants/{mid}/recommendations`. Projection của ChannelRecommendation C07 Z7a, C08 Z7b, C12 snapshot, lựa chọn Z7c và context Z8. `version` bảo vệ toàn bộ tập đề xuất/context; `source` áp dụng cho diễn giải. `benefit/drawback/condition` là giả định, `vpbank=null` khi không áp dụng, `sources` là tên nguồn (không phải link tùy ý). Không lấy phí sandbox làm giá VPBank. `questions` = unknowns cấu trúc; `field` thuộc allowlist C07, `answer=null` khác false; `options` chỉ gồm decision hợp lệ; `selected` chỉ xuất hiện như một lựa chọn đã ghi nhận, không phải triển khai.
6. `POST /api/merchants/{mid}/context`. Body `{"expected_version":3,"answers":{"store":{"allow_process_changes":false}}}`. C11 kiểm, C10 commit Z8/GoalsOrConstraintsChanged → C07 apply_owner_context + recompute. Chỉ trả thành công sau khi active bản mới. Client đọc lại đề xuất.
7. `POST /api/merchants/{mid}/strategy/select`. Body `{"expected_version":4,"channel":"store","decision":"keep"}`. C10 kiểm option active và commit StrategySelected Z7c. Không đổi phương thức thu thật/đăng ký VPBank.
8. `GET /api/merchants/{mid}/consent`. C11 Z9 + audit. Version từng purpose (0 = chưa cấp), `record` là ConsentRecord hoặc null; active khi record có granted_at và revoked_at=null. `history` mới nhất trước. `financing_share` và `bank_service_offer` độc lập, không chọn sẵn.
9. `POST /api/merchants/{mid}/consent`. Grant `{"purpose":"financing_share","action":"grant","expected_version":0}`; revoke `{"purpose":"financing_share","action":"revoke","expected_version":1}`. C11 kiểm scope, version, trạng thái; ghi audit. S04 yêu cầu grant active đúng merchant + purpose trước khi dùng doanh thu đã xác minh cho dịch vụ; revoke chặn sử dụng tiếp, không xóa lịch sử.

## Tích hợp với routes hiện có

`GET /api/account` hiện có cung cấp danh mục cửa hàng/role cho màn chi tiết. `?view=owner` trên `/channels` và `/recommendations` yêu cầu projection tiếng Việt của P2, giữ nguyên default payload P1d. Khi P1d chưa hiểu query, adapter đọc `segments`/`recommendations` ở chế độ chỉ đọc (không suy ra version lệnh từ artifact hoặc tự dịch lời AI). Tên đường dẫn trong bảng là sau proxy. 404 route tương đương `route_not_found`, `endpoint_not_found` cũng được nhận biết; không fallback khi 403, 409, mất mạng hay tài nguyên bị xóa. Một endpoint ghi chưa tích hợp không tự chạy lại lệnh trên fixture. Màn chuyển sang bản minh họa chỉ sau khi người dùng tải lại.

## Ví dụ trao đổi đầy đủ

Các bước sau liên tiếp trên cùng một fixture.

### GET /api/owner/dashboard?period=7d&merchant_id=MCH-018

Response 200:

```json
{
  "period": "7d",
  "as_of": "2026-12-02",
  "start": "2026-11-26",
  "end": "2026-12-02",
  "directory": [
    {
      "id": "MCH-018",
      "name": "Organic Góc Bếp"
    },
    {
      "id": "MCH-011",
      "name": "Denim Dust Studio"
    },
    {
      "id": "MCH-003",
      "name": "Cơm Tấm Sài Gòn Xưa"
    },
    {
      "id": "MCH-005",
      "name": "Bánh Mì 1986"
    }
  ],
  "totals": {
    "sales_vnd": 3942857,
    "due_vnd": 3834034,
    "received_vnd": 2891134,
    "within_vnd": 361200,
    "overdue_vnd": 581700,
    "refund_vnd": 0,
    "non_sales_vnd": 147000,
    "fee_bps": 136
  },
  "stores": [
    {
      "id": "MCH-018",
      "name": "Organic Góc Bếp",
      "sales_vnd": 3942857,
      "due_vnd": 3834034,
      "received_vnd": 2891134,
      "within_vnd": 361200,
      "overdue_vnd": 581700,
      "refund_vnd": 0,
      "non_sales_vnd": 147000,
      "fee_bps": 136,
      "weekly_sales_vnd": [
        2142857,
        1800000
      ]
    }
  ],
  "channels": [
    {
      "channel": "store",
      "label": "Tại quầy",
      "sales_vnd": 2050286
    },
    {
      "channel": "marketplace",
      "label": "Sàn thương mại",
      "sales_vnd": 1222286
    },
    {
      "channel": "social",
      "label": "Mạng xã hội",
      "sales_vnd": 670285
    }
  ],
  "weekly": [
    {
      "week": "2026-11-23",
      "sales_vnd": 2142857,
      "received_vnd": 1571268
    },
    {
      "week": "2026-11-30",
      "sales_vnd": 1800000,
      "received_vnd": 1319866
    }
  ],
  "issues": [
    {
      "merchant_id": "MCH-018",
      "title": "Khoản thanh toán đã quá hạn đối chiếu",
      "assignee": "Nguyễn Thu Mai",
      "amount_vnd": 581700
    }
  ],
  "approvals_count": 1,
  "recovered": {
    "self_arrived_vnd": 18000,
    "after_intervention_vnd": 30000,
    "simulated_vnd": 0
  }
}
```

### GET /api/owner/approvals?merchant_id=MCH-018

Response 200:

```json
{
  "items": [
    {
      "merchant_id": "MCH-018",
      "store_name": "Organic Góc Bếp",
      "case_key": "CASE-41",
      "proposal_id": "PROP-41",
      "proposal_version": 2,
      "title": "Tra soát tiền thu hộ COD",
      "amount_vnd": 1350000,
      "amount_basis": "net",
      "reason": "amount_above_threshold",
      "rationale": "Bảng kê đối tác ghi nhận đã thu hộ. Chưa tìm thấy khoản ghi có tương ứng sau hạn thanh toán.",
      "next_action": "Kế toán sẽ chuẩn bị yêu cầu tra soát với đơn vị vận chuyển.",
      "source": "ai",
      "first": {
        "actor": "ACC-MAI",
        "name": "Nguyễn Thu Mai",
        "at": "2026-12-02T02:10:00Z"
      },
      "evidence": [
        {
          "ref": "COD-041",
          "label": "Bảng kê thu hộ",
          "detail": "Đối tác xác nhận đã thu hộ; giá trị đối chiếu là số thuần sau phí."
        },
        {
          "ref": "BK-041",
          "label": "Sao kê tài khoản nhận tiền",
          "detail": "Đã kiểm tra kỳ sao kê đến ngày chốt; chưa có dòng ghi có khớp bảng kê."
        }
      ]
    }
  ]
}
```

### POST /api/merchants/MCH-018/cases/CASE-41/approvals/step-2

Body: `{"proposal_id":"PROP-41","proposal_version":2,"decision":"approve","note":""}`

Response 200:

```json
{
  "status": "approved",
  "approval": {
    "proposal_id": "PROP-41",
    "proposal_version": 2,
    "decision": "approve",
    "note": "",
    "actor": "ACC-LEHA",
    "role": "owner",
    "step": 2,
    "at": "2026-12-02T09:00:00Z"
  }
}
```

### GET /api/merchants/MCH-018/channels?view=owner

Response 200:

```json
{
  "merchant_id": "MCH-018",
  "start": "2026-11-05",
  "end": "2026-12-02",
  "channels": [
    {
      "channel": "store",
      "label": "Tại quầy",
      "sales_vnd": 6318000,
      "received_vnd": 4976223,
      "fee_bps": 136,
      "fee_vnd": 85925,
      "fee_base_vnd": 6318000,
      "fee_samples": 32
    },
    {
      "channel": "marketplace",
      "label": "Sàn thương mại",
      "sales_vnd": 3766500,
      "received_vnd": 2966595,
      "fee_bps": 136,
      "fee_vnd": 51224,
      "fee_base_vnd": 3766500,
      "fee_samples": 44
    },
    {
      "channel": "social",
      "label": "Mạng xã hội",
      "sales_vnd": 2065500,
      "received_vnd": 1626842,
      "fee_bps": 136,
      "fee_vnd": 28091,
      "fee_base_vnd": 2065500,
      "fee_samples": 56
    }
  ]
}
```

### GET /api/merchants/MCH-018/recommendations?view=owner

Response 200:

```json
{
  "version": 3,
  "items": [
    {
      "channel": "store",
      "decision": "process_change",
      "source": "fallback",
      "rationale": "Gắn mã tham chiếu riêng để dễ ghép tiền vào với từng lượt bán tại quầy.",
      "benefit": "Có thể giảm thời gian dò lại giao dịch.",
      "drawback": "Nhân viên cần làm quen với thao tác mới.",
      "condition": "Thử trên một nhóm giao dịch và đo lại tỷ lệ khớp.",
      "vpbank": {
        "product": "VPBank MerchantQR",
        "comparison": "So với cách thu hiện tại, cần đối chiếu khả năng trả mã giao dịch và xuất sao kê.",
        "when_better": "Khi báo giá cùng phạm vi, thời gian tiền về và dữ liệu đối soát phù hợp hơn.",
        "sources": [
          "VPBank Merchant Services Snapshot · Phụ lục C"
        ]
      },
      "questions": [
        {
          "field": "allow_process_changes",
          "label": "Cửa hàng có thể thay đổi quy trình đối soát của kênh này không?",
          "answer": null,
          "choices": [
            {
              "value": true,
              "label": "Có thể thử"
            },
            {
              "value": false,
              "label": "Chưa thể thay đổi"
            }
          ]
        },
        {
          "field": "goal",
          "label": "Ưu tiên của cửa hàng là gì?",
          "answer": null,
          "choices": [
            {
              "value": "continuity",
              "label": "Giữ ổn định cách khách trả tiền"
            },
            {
              "value": "reconciliation",
              "label": "Giảm thời gian đối soát"
            }
          ]
        }
      ],
      "options": [
        "process_change",
        "keep"
      ],
      "selected": null
    },
    {
      "channel": "marketplace",
      "decision": "process_change",
      "source": "fallback",
      "rationale": "Chuẩn hóa mã kỳ chi trả trước khi so sánh phí sàn.",
      "benefit": "Có thể giảm thời gian dò lại giao dịch.",
      "drawback": "Nhân viên cần làm quen với thao tác mới.",
      "condition": "Thử trên một nhóm giao dịch và đo lại tỷ lệ khớp.",
      "vpbank": {
        "product": "VPBank EcomPay",
        "comparison": "Không thay dịch vụ thu hộ của sàn. Chỉ so sánh cho đơn bán trực tiếp trên website.",
        "when_better": "Khi báo giá cùng phạm vi, thời gian tiền về và dữ liệu đối soát phù hợp hơn.",
        "sources": [
          "VPBank Merchant Services Snapshot · Phụ lục C"
        ]
      },
      "questions": [
        {
          "field": "allow_process_changes",
          "label": "Cửa hàng có thể thay đổi quy trình đối soát của kênh này không?",
          "answer": null,
          "choices": [
            {
              "value": true,
              "label": "Có thể thử"
            },
            {
              "value": false,
              "label": "Chưa thể thay đổi"
            }
          ]
        },
        {
          "field": "goal",
          "label": "Ưu tiên của cửa hàng là gì?",
          "answer": null,
          "choices": [
            {
              "value": "continuity",
              "label": "Giữ ổn định cách khách trả tiền"
            },
            {
              "value": "reconciliation",
              "label": "Giảm thời gian đối soát"
            }
          ]
        }
      ],
      "options": [
        "process_change",
        "keep"
      ],
      "selected": null
    },
    {
      "channel": "social",
      "decision": "process_change",
      "source": "fallback",
      "rationale": "Gắn nội dung chuyển khoản riêng cho từng đơn trực tuyến.",
      "benefit": "Có thể giảm thời gian dò lại giao dịch.",
      "drawback": "Nhân viên cần làm quen với thao tác mới.",
      "condition": "Thử trên một nhóm giao dịch và đo lại tỷ lệ khớp.",
      "vpbank": {
        "product": "VPBank MerchantQR",
        "comparison": "So với cách thu hiện tại, cần đối chiếu khả năng trả mã giao dịch và xuất sao kê.",
        "when_better": "Khi báo giá cùng phạm vi, thời gian tiền về và dữ liệu đối soát phù hợp hơn.",
        "sources": [
          "VPBank Merchant Services Snapshot · Phụ lục C"
        ]
      },
      "questions": [
        {
          "field": "allow_process_changes",
          "label": "Cửa hàng có thể thay đổi quy trình đối soát của kênh này không?",
          "answer": null,
          "choices": [
            {
              "value": true,
              "label": "Có thể thử"
            },
            {
              "value": false,
              "label": "Chưa thể thay đổi"
            }
          ]
        },
        {
          "field": "goal",
          "label": "Ưu tiên của cửa hàng là gì?",
          "answer": null,
          "choices": [
            {
              "value": "continuity",
              "label": "Giữ ổn định cách khách trả tiền"
            },
            {
              "value": "reconciliation",
              "label": "Giảm thời gian đối soát"
            }
          ]
        }
      ],
      "options": [
        "process_change",
        "keep"
      ],
      "selected": null
    }
  ]
}
```

### POST /api/merchants/MCH-018/context

Body: `{"expected_version":3,"answers":{"store":{"allow_process_changes":false}}}`

Response 200:

```json
{
  "status": "updated",
  "version": 4
}
```

### POST /api/merchants/MCH-018/strategy/select

Body: `{"expected_version":4,"channel":"store","decision":"keep"}`

Response 200:

```json
{
  "channel": "store",
  "selected": "keep",
  "version": 5
}
```

### GET /api/merchants/MCH-018/consent

Response 200:

```json
{
  "merchant_id": "MCH-018",
  "purposes": [
    {
      "purpose": "financing_share",
      "version": 0,
      "record": null
    },
    {
      "purpose": "bank_service_offer",
      "version": 2,
      "record": {
        "merchant_id": "MCH-018",
        "purpose": "bank_service_offer",
        "granted_by": "ACC-LEHA",
        "granted_at": "2026-11-18T08:10:00Z",
        "revoked_at": "2026-12-01T03:40:00Z"
      }
    }
  ],
  "history": [
    {
      "purpose": "bank_service_offer",
      "actor": "Lê Hà",
      "action": "revoke",
      "at": "2026-12-01T03:40:00Z"
    },
    {
      "purpose": "bank_service_offer",
      "actor": "Lê Hà",
      "action": "grant",
      "at": "2026-11-18T08:10:00Z"
    }
  ]
}
```

### POST /api/merchants/MCH-018/consent

Body: `{"purpose":"financing_share","action":"grant","expected_version":0}`

Response 200:

```json
{
  "version": 1,
  "record": {
    "merchant_id": "MCH-018",
    "purpose": "financing_share",
    "granted_by": "ACC-LEHA",
    "granted_at": "2026-12-02T09:00:00Z",
    "revoked_at": null
  }
}
```

### POST /api/merchants/MCH-018/consent

Body: `{"purpose":"financing_share","action":"revoke","expected_version":1}`

Response 200:

```json
{
  "version": 2,
  "record": {
    "merchant_id": "MCH-018",
    "purpose": "financing_share",
    "granted_by": "ACC-LEHA",
    "granted_at": "2026-12-02T09:00:00Z",
    "revoked_at": "2026-12-02T09:00:00Z"
  }
}
```
