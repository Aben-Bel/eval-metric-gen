import json
from collections import Counter
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


class OsvParser(ParserBase):
    tool_name = "osv-scanner"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return []

        sev_counts: Counter[str] = Counter()
        total = 0
        for result in data.get("results", []):
            for pkg in result.get("packages", []):
                for v in pkg.get("vulnerabilities", []):
                    total += 1
                    sev = self._severity(v)
                    sev_counts[sev] += 1

        records: list[Record] = [
            Record(file="<codebase>", tool=self.tool_name,
                   rule_id="total_vulnerabilities", rule_name="total_vulnerabilities",
                   metric="vulnerability", value_type="count", value=float(total),
                   scope="codebase"),
        ]
        for sev, n in sev_counts.items():
            records.append(Record(
                file="<codebase>", tool=self.tool_name,
                rule_id=f"{sev}_vulnerabilities", rule_name=f"{sev}_vulnerabilities",
                metric="vulnerability", value_type="count", value=float(n),
                scope="codebase",
            ))
        return records

    @staticmethod
    def _severity(v: dict) -> str:
        for s in v.get("severity", []):
            score = s.get("score", "")
            if isinstance(score, str):
                if "CRITICAL" in score.upper(): return "critical"
                if "HIGH" in score.upper(): return "high"
                if "MEDIUM" in score.upper() or "MODERATE" in score.upper(): return "medium"
                if "LOW" in score.upper(): return "low"
        return "unknown"
