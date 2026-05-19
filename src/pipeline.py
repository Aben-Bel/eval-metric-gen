from dataclasses import dataclass
from pathlib import Path

from src.aggregator import Aggregator
from src.detector import LanguageDetector
from src.normalizer import Normalizer
from src.registry import Registry
from src.runner import Runner
from src.schema import Record
from src.writer import CsvWriter


def count_sloc(codebase: Path, extensions: set[str]) -> int:
    total = 0
    skip = {"__pycache__", ".git", "node_modules", "build", ".vs"}
    for p in codebase.rglob("*"):
        if not p.is_file() or p.suffix not in extensions:
            continue
        if any(part in skip for part in p.parts):
            continue
        try:
            total += sum(1 for line in p.read_text(errors="ignore").splitlines() if line.strip())
        except Exception:
            pass
    return total


@dataclass
class Pipeline:
    registry: Registry
    runner: Runner
    detector: LanguageDetector
    normalizer: Normalizer
    writer: CsvWriter
    results_dir: Path

    def run(self, codebase: Path, author: str) -> Path:
        codebase = codebase.resolve()
        languages = self.detector.detect(codebase)

        all_records: list[Record] = []
        for language in languages:
            for tool in self.registry.tools_for(language):
                out_file = self.runner.run(tool, codebase)
                records = tool.parser.parse(out_file, codebase)
                for r in records:
                    r.language = language
                all_records.extend(records)

                all_records.append(Record(
                    file="<codebase>",
                    tool=tool.name,
                    rule_id="_scan_summary",
                    rule_name="scan_summary",
                    metric="findings_total",
                    value_type="count",
                    value=float(len(records)),
                    language=language,
                ))

        self.normalizer.normalize(all_records, codebase_path=str(codebase), author=author)

        all_exts = {ext for lang in languages for ext in self.registry.languages[lang].extensions}
        sloc = count_sloc(codebase, all_exts)

        features = Aggregator(sloc=sloc).aggregate(all_records)

        parts = codebase.parts
        if "codes" in parts:
            rel = parts[parts.index("codes") + 1:]
        else:
            rel = parts[-3:]
        safe_name = "_".join(rel)
        out_csv = self.results_dir / f"features_{safe_name}.csv"
        self.writer.write(features, out_csv)
        return out_csv
