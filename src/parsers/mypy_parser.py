import re
from collections import Counter
from pathlib import Path

from src.parsers.base import ParserBase
from src.schema import Record


_LINE = re.compile(
    r"^(?P<file>[^:]+\.py):\d+(?::\d+)?:\s+(?P<sev>error|warning|note):\s+(?P<msg>.*?)\s*(?:\[(?P<code>[^\]]+)\])?$"
)


class MypyParser(ParserBase):
    tool_name = "mypy"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text()
        counts: Counter[tuple[str, str]] = Counter()
        for line in raw.splitlines():
            m = _LINE.match(line)
            if not m:
                continue
            file = m.group("file")
            code = m.group("code") or m.group("sev")
            counts[(file, code)] += 1

        return [
            Record(file=f, tool=self.tool_name, rule_id=c, rule_name=c,
                   metric="violation", value_type="count", value=float(n))
            for (f, c), n in counts.items()
        ]
