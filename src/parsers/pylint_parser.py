import json
from collections import Counter
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class PylintParser(ParserBase):
    tool_name = "pylint"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []
        items = json.loads(raw)

        counts: Counter[tuple[str, str, str]] = Counter()
        for item in items:
            file = item.get("path", "")
            rule_id = item.get("message-id", "")
            rule_name = item.get("symbol", "") or rule_id
            if file and rule_id:
                counts[(file, rule_id, rule_name)] += 1

        return [
            Record(file=f, tool=self.tool_name, rule_id=r, rule_name=n,
                   metric="violation", value_type="count", value=float(c))
            for (f, r, n), c in counts.items()
        ]
