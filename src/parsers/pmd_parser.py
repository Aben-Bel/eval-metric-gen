import json
from collections import Counter
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class PmdParser(ParserBase):
    tool_name = "pmd"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []
        data = json.loads(raw)

        counts: Counter[tuple[str, str]] = Counter()
        for file_report in data.get("files", []):
            file = file_report.get("filename", "")
            for v in file_report.get("violations", []):
                rule_id = v.get("rule", "")
                if file and rule_id:
                    counts[(file, rule_id)] += 1

        return [
            Record(file=f, tool=self.tool_name, rule_id=r, rule_name=r,
                   metric="violation", value_type="count", value=float(n))
            for (f, r), n in counts.items()
        ]
