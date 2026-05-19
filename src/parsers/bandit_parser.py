import json
from collections import Counter
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class BanditParser(ParserBase):
    tool_name = "bandit"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []
        data = json.loads(raw)

        counts: Counter[tuple[str, str, str]] = Counter()
        for r in data.get("results", []):
            file = r.get("filename", "")
            rule_id = r.get("test_id", "")
            rule_name = r.get("test_name", "") or rule_id
            if file and rule_id:
                counts[(file, rule_id, rule_name)] += 1

        return [
            Record(file=f, tool=self.tool_name, rule_id=rid, rule_name=rname,
                   metric="violation", value_type="count", value=float(c))
            for (f, rid, rname), c in counts.items()
        ]
