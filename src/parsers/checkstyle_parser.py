import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from src.parsers.base import ParserBase
from src.schema import Record


class CheckstyleParser(ParserBase):
    tool_name = "checkstyle"

    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        raw = output_path.read_text().strip()
        if not raw:
            return []

        m = re.search(r"<\?xml[\s\S]*?</checkstyle>", raw)
        xml = m.group(0) if m else raw

        try:
            root = ET.fromstring(xml)
        except ET.ParseError:
            return []

        counts: Counter[tuple[str, str]] = Counter()
        for file_elem in root.iter("file"):
            file = file_elem.get("name", "")
            for err in file_elem.iter("error"):
                source = err.get("source", "")
                rule_id = source.rsplit(".", 1)[-1] if source else ""
                if file and rule_id:
                    counts[(file, rule_id)] += 1

        return [
            Record(file=f, tool=self.tool_name, rule_id=r, rule_name=r,
                   metric="violation", value_type="count", value=float(n))
            for (f, r), n in counts.items()
        ]
