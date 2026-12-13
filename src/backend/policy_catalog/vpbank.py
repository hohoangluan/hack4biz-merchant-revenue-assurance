"""Parse the competition's dated snapshot without treating it as a market quote."""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path
from typing import TypedDict

VPBANK_SOURCE = 'docs/vpbank-merchant-services-snapshot.md'
_PRODUCTS = {'MerchantQR': 'MerchantQR', 'POS': 'POS/SmartPOS', 'SoftPOS': 'SoftPOS', 'EcomPay': 'EcomPay'}


class VPBankProfile(TypedDict):
    product: str
    name: str
    description: str
    methods: tuple[str, ...]
    channels: tuple[str, ...]
    fee: str
    settlement_sla: str
    eligibility: str
    reconciliation_export: str
    source: str
    as_of: str


def _codes(text: str, field: str) -> tuple[str, ...]:
    match = re.search(rf'`{field}`\s*=\s*([A-Z_]+(?:\s*,\s*[A-Z_]+)*)', text)
    return tuple(code.strip() for code in match[1].split(',')) if match else ()


def parse_vpbank_snapshot(markdown: str, *, source: str = VPBANK_SOURCE) -> dict[str, VPBankProfile]:
    intro = markdown.split('|', 1)[0]
    match = re.search(r'\b\d{2}/\d{2}/\d{4}\b', intro)
    if match is None:
        raise ValueError('VPBank snapshot has no source date')
    snapshot_date = datetime.strptime(match[0], '%d/%m/%Y').date().isoformat()
    profiles: dict[str, VPBankProfile] = {}
    for line in markdown.splitlines():
        line = line.strip()
        if not line.startswith('|') or not line.endswith('|'):
            continue
        cells = [cell.strip() for cell in line[1:-1].split('|')]
        if len(cells) != 3 or not cells[0]:
            continue
        name, description, analogous = cells
        product = _PRODUCTS.get(name.split()[0])
        if product is None:
            continue
        if product in profiles:
            raise ValueError(f'duplicate VPBank product: {product}')
        profiles[product] = VPBankProfile(
            product=product, name=name, description=description, methods=_codes(analogous, 'method_code'),
            channels=_codes(analogous, 'channel_code'), fee='unknown', settlement_sla='unknown', eligibility='unknown',
            reconciliation_export='unknown', source=source, as_of=snapshot_date)
    if not profiles:
        raise ValueError('VPBank snapshot has no recognized product rows')
    return profiles


def load_vpbank_profiles(dataset: str | Path | None = None) -> dict[str, VPBankProfile]:
    if dataset is None:
        from backend.api.pipeline import DEFAULT_DATASET

        dataset = os.environ.get('FINORA_DATASET') or DEFAULT_DATASET
    return parse_vpbank_snapshot((Path(dataset) / VPBANK_SOURCE).read_text(encoding='utf-8-sig'))
