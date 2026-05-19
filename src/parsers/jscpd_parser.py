import json
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class JscpdParser(ParserBase):
    tool_name = "jscpd"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return []

        total = (data.get("statistics", {}) or {}).get("total", {}) or {}
        records: list[Record] = []
        if "clones" in total:
            records.append(self._m("clones", "count", float(total["clones"])))
        if "duplicatedLines" in total:
            records.append(self._m("duplicated_lines", "count", float(total["duplicatedLines"])))
        if "percentage" in total:
            records.append(self._m("duplication_percentage", "ratio", float(total["percentage"]) / 100.0))
        if "lines" in total:
            records.append(self._m("total_lines", "count", float(total["lines"])))
        return records

    def _m(self, metric: str, value_type: str, value: float) -> Record:
        return Record(
            file="<codebase>", tool=self.tool_name, rule_id=metric, rule_name=metric,
            metric=metric, value_type=value_type, value=value, scope="codebase",
        )
