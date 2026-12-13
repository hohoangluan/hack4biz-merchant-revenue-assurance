"""Redact sandbox PII and unstructured source text at the model boundary."""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from typing import Any

REDACTED = '[redacted]'
_PRIVATE = re.compile(r'(?:buyer|customer|payer|recipient|sender|consignee|shipping|billing)'
                      r'(?:full)?(?:name|phone|mobile|address|email).*', re.I)
_PERSON_FIELDS = {'buyer', 'customer', 'payer', 'recipient', 'sender', 'consignee'}
_FREE_TEXT = {'description', 'memo', 'note', 'notes', 'latestnote', 'bankdescription'}
_EMAIL = re.compile(r'[\w.%+\-]+@[\w.\-]+\.[A-Za-z]{2,}')
_PHONE = re.compile(r'(?<![\w-])(?:\+?84[ .()-]*|0)(?:[0-9*xX][ .()-]*){8,10}[0-9*xX](?!\w)')


def _private(key: object) -> bool:
    name = re.sub(r'[^a-z0-9]', '', str(key).casefold())
    return name in _PERSON_FIELDS or bool(_PRIVATE.fullmatch(name)) or name.startswith((
        'phone', 'mobile', 'email', 'address', 'contactemail', 'fullname', 'contactphone', 'contactaddress'))


def _strings(value: object) -> set[str]:
    if isinstance(value, str):
        return {value.strip()} if value.strip() else set()
    if isinstance(value, Mapping):
        return set().union(*(_strings(item) for item in value.values()))
    if isinstance(value, (list, tuple)):
        return set().union(*(_strings(item) for item in value))
    return set()


def pii_values(value: object) -> set[str]:
    """Collect sensitive values to redact repeated occurrences in other fields."""
    if isinstance(value, Mapping):
        found = set()
        for key, item in value.items():
            if _private(key):
                found.update(_strings(item))
            elif isinstance(item, (Mapping, list, tuple)):
                found.update(pii_values(item))
        return found
    if isinstance(value, (list, tuple)):
        return set().union(*(pii_values(item) for item in value))
    return set()


def mask_pii(value: Any, *, known_values: Iterable[str] = ()) -> Any:
    """Return a redacted JSON-shaped copy without changing the input."""
    sensitive = sorted(pii_values(value) | {item for item in known_values if item}, key=lambda item: (-len(item), item))
    repeats = re.compile('|'.join(re.escape(item) for item in sensitive), re.I) if sensitive else None

    def mask(item: Any) -> Any:
        if isinstance(item, Mapping):
            return {mask(key): (REDACTED if val is not None and (_private(key) or
                    re.sub(r'[^a-z0-9]', '', str(key).casefold()) in _FREE_TEXT) else mask(val))
                    for key, val in item.items()}
        if isinstance(item, (list, tuple)):
            return [mask(child) for child in item]
        if isinstance(item, str):
            item = repeats.sub(REDACTED, item) if repeats else item
            return _PHONE.sub(REDACTED, _EMAIL.sub(REDACTED, item))
        return item

    return mask(value)
