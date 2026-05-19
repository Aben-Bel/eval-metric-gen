from pathlib import Path

import pandas as pd

from src.schema import Record


class Normalizer:
    """Attaches codebase metadata + category to each Record. Language is set by the caller per-tool."""

    def __init__(self, mapping_csv: Path):
        df = pd.read_csv(mapping_csv)
        self.specific: dict[tuple[str, str], str] = {}
        self.prefix: dict[tuple[str, str], str] = {}
        self.tool_default: dict[str, str] = {}
        for _, row in df.iterrows():
            tool, rule_id, category = row["tool"], row["rule_id"], row["category"]
            if rule_id == "*":
                self.tool_default[tool] = category
            elif rule_id.endswith("*"):
                self.prefix[(tool, rule_id[:-1])] = category
            else:
                self.specific[(tool, rule_id)] = category

    def categorize(self, tool: str, rule_id: str) -> str:
        if (tool, rule_id) in self.specific:
            return self.specific[(tool, rule_id)]
        for (t, pfx), cat in self.prefix.items():
            if t == tool and rule_id.startswith(pfx):
                return cat
        return self.tool_default.get(tool, "Uncategorized")

    def normalize(self, records: list[Record], codebase_path: str, author: str) -> list[Record]:
        for r in records:
            r.codebase_path = codebase_path
            r.author = author
            r.category = self.categorize(r.tool, r.rule_id)
        return records
