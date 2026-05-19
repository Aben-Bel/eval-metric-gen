import json
import re
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class RadonParser(ParserBase):
    tool_name = "radon"

    _RAW_FIELDS = ["loc", "lloc", "sloc", "comments", "multi", "blank", "single_comments"]
    _HAL_FIELDS = ["h1", "h2", "N1", "N2", "vocabulary", "length", "volume",
                   "difficulty", "effort", "time", "bugs"]

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text()
        if not raw.strip():
            return []

        sections = self._split_sections(raw)
        records: list[Record] = []

        for fname, data in sections.get("raw", {}).items():
            if not isinstance(data, dict):
                continue
            for f in self._RAW_FIELDS:
                if f in data:
                    records.append(self._make(fname, f, "score" if f == "mi" else "count", float(data[f])))

        for fname, fns in sections.get("cc", {}).items():
            if not isinstance(fns, list):
                continue
            for fn in fns:
                if isinstance(fn, dict) and "complexity" in fn:
                    records.append(self._make(fname, "cyclomatic_complexity", "score", float(fn["complexity"])))

        for fname, data in sections.get("mi", {}).items():
            if isinstance(data, dict) and "mi" in data:
                records.append(self._make(fname, "maintainability_index", "score", float(data["mi"])))

        for fname, data in sections.get("hal", {}).items():
            if not isinstance(data, dict):
                continue
            total = data.get("total") or data
            if isinstance(total, dict):
                for f in self._HAL_FIELDS:
                    if f in total:
                        records.append(self._make(fname, f"halstead_{f}", "score", float(total[f])))

        return records

    @staticmethod
    def _split_sections(text: str) -> dict[str, dict]:
        parts = re.split(r"^===(\w+)===\s*$", text, flags=re.MULTILINE)
        out: dict[str, dict] = {}
        for i in range(1, len(parts), 2):
            name = parts[i]
            try:
                out[name] = json.loads(parts[i + 1].strip() or "{}")
            except json.JSONDecodeError:
                out[name] = {}
        return out

    def _make(self, file: str, metric: str, value_type: str, value: float) -> Record:
        return Record(
            file=file, tool=self.tool_name, rule_id=metric, rule_name=metric,
            metric=metric, value_type=value_type, value=value,
        )
