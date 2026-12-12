# Backend — Order-to-Cash core

- `common/`: tiền VND, lịch ngày làm việc, canonical digest.
- `data_integration/`: intake, chuẩn hóa, coverage và snapshot theo merchant.
- `policy_catalog/`, `shared_state/`: policy và snapshot/evidence store thử nghiệm (C12/C09).
- `financial_intelligence/`: matching, forecast, diagnosis, verification và analytics.
- `cli.py`: chạy batch và xuất `summary.json` cùng `releases/<merchant>.json`.

Chạy từ repo root (Git Bash; PowerShell đặt `$env:PYTHONPATH = 'src'` trước):

```bash
PYTHONPATH=src python -B -m backend.cli run --data 'H4B S1_Round 2_Topic 2_dataset/ai-merchant-revenue-assurance' --out "$(mktemp -d)"
python -m pytest -q
node tests/frontend/run.mjs
```

Backend chỉ dùng stdlib; pytest là dependency kiểm thử. `-B` và `tests/backend/conftest.py` không cho Python ghi bytecode vào `src/` khi chạy CLI và test tương ứng.

Thiết kế: [C01 L3](../../docs/components/c01-data-integration/l3-design.md), [C02 L3](../../docs/components/c02-financial-intelligence/l3-core-design.md), [kế hoạch kiểm thử](../../docs/components/c02-financial-intelligence/validation-plan.md), [báo cáo kiểm chứng](../../docs/components/l3-architecture-validation-report.md).
