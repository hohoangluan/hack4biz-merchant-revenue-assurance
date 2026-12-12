import csv
import hashlib
import io
import json
from datetime import datetime

import pytest

from backend.data_integration.profiles import BTC_PROFILE
from backend.data_integration.service import ingest_package


@pytest.fixture
def received_at():
    return datetime.fromisoformat("2026-12-12T10:00:00+07:00")


@pytest.fixture
def package(tmp_path, received_at):
    return SyntheticPackage(tmp_path, received_at)


class SyntheticPackage:
    def __init__(self, root, received_at):
        self.root = root
        self.received_at = received_at
        self.files = {}
        self.write("merchants", [{"merchant_id": "tenant-a"}, {"merchant_id": "tenant-b"}])

    def write(self, collection, rows, *, encoding="utf-8", newline="\n", omit=(), extra=()):
        spec = BTC_PROFILE.spec(collection)
        defaults = {"str": "value", "instant": "2026-09-04T12:00:00+07:00", "date": "2026-09-04",
                    "int": "1", "vnd": "100", "bps": "1", "hour": "24", "flag01": "1"}
        fields = tuple(name for name in spec.column_names if name not in omit) + tuple(extra)
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator=newline)
        writer.writeheader()
        for row in rows:
            values = {field.name: defaults[field.type] for field in spec.fields if field.required}
            values.update(row)
            writer.writerow({name: values.get(name, "") for name in fields})
        data = buffer.getvalue().encode(encoding)
        path = self.root / spec.file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files[spec.file] = {"rows": len(rows), "md5": hashlib.md5(data).hexdigest()}
        return path

    def manifest(self):
        (self.root / BTC_PROFILE.manifest_file).write_text(json.dumps({"files": self.files}), encoding="utf-8")

    def ingest(self, receipt="first", **kwargs):
        return ingest_package(self.root, receipt, self.received_at, **kwargs)
