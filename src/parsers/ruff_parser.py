import json
from collections import Counter
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class RuffParser(ParserBase):
    tool_name = "ruff"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []
        items = json.loads(raw)

        counts: Counter[tuple[str, str]] = Counter()
        for item in items:
            file = item.get("filename", "")
            rule_id = item.get("code") or ""
            if file and rule_id:
                counts[(file, rule_id)] += 1

        return [
            Record(file=f, tool=self.tool_name, rule_id=r, rule_name=r,
                   metric="violation", value_type="count", value=float(n))
            for (f, r), n in counts.items()
        ]
