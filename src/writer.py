from dataclasses import fields
from pathlib import Path

import pandas as pd

from src.schema import Feature


class CsvWriter:
    def write(self, features: list[Feature], out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        columns = [f.name for f in fields(Feature)]
        df = pd.DataFrame([f.__dict__ for f in features], columns=columns)
        df.to_csv(out_path, index=False)
