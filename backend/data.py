import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from pydantic import TypeAdapter

from .models import CovenantTerms, QuarterRecord


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


@dataclass
class CovenantData:
    terms: CovenantTerms
    snapshots_by_quarter: dict[date, QuarterRecord]
    pack_by_id: dict[str, QuarterRecord]

    def evidence_for(self, snapshot: QuarterRecord) -> QuarterRecord | None:
        if not snapshot.evidence_id:
            return None
        return self.pack_by_id.get(snapshot.evidence_id)


def load_data(data_dir: Path = DATA_DIR) -> CovenantData:
    terms = CovenantTerms.model_validate_json(
        (data_dir / "terms.json").read_bytes()
    )
    snapshots = TypeAdapter(list[QuarterRecord]).validate_json(
        (data_dir / "snapshots.json").read_bytes()
    )

    snapshots_by_quarter: dict[date, QuarterRecord] = {}
    for snapshot in snapshots:
        if snapshot.quarter_end in snapshots_by_quarter:
            raise ValueError(f"Duplicate snapshot quarter: {snapshot.quarter_end}")
        snapshots_by_quarter[snapshot.quarter_end] = snapshot

    pack_by_id: dict[str, QuarterRecord] = {}
    with (data_dir / "borrower_pack.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        reader = csv.DictReader(stream)
        for row in reader:
            # An empty CSV cell represents a missing value, including for EBITDA.
            values = {key: value for key, value in row.items() if value != ""}
            record = QuarterRecord.model_validate(values)
            evidence_id = record.evidence_id
            if not evidence_id:
                raise ValueError(f"Missing evidence ID on CSV line {reader.line_num}")
            if evidence_id in pack_by_id:
                raise ValueError(f"Duplicate borrower-pack ID: {evidence_id}")
            pack_by_id[evidence_id] = record

    return CovenantData(terms, snapshots_by_quarter, pack_by_id)