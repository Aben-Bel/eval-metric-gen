import pandas as pd

from src.schema import Feature, Record


class Aggregator:
    """Groups Records by (tool, rule_id, metric, value_type) and emits 9 aggregations per group."""

    def __init__(self, sloc: int):
        self.sloc = max(sloc, 1)

    def aggregate(self, records: list[Record]) -> list[Feature]:
        if not records:
            return []
        df = pd.DataFrame([r.__dict__ for r in records])

        features: list[Feature] = []
        grouped = df.groupby(
            ["codebase_path", "author", "language", "tool", "category",
             "rule_id", "rule_name", "metric", "value_type"],
            dropna=False,
        )
        for keys, g in grouped:
            (codebase_path, author, language, tool, category,
             rule_id, rule_name, metric, value_type) = keys
            n_files = g["file"].nunique()
            vals = g["value"]
            present = (vals > 0).sum()

            aggs = {
                "sum": float(vals.sum()),
                "mean": float(vals.mean()),
                "median": float(vals.median()),
                "std": float(vals.std() if len(vals) > 1 else 0.0),
                "min": float(vals.min()),
                "max": float(vals.max()),
                "p95": float(vals.quantile(0.95)),
                "files_with_violation_count": float(present),
                "files_with_violation_ratio": float(present / n_files) if n_files else 0.0,
                "density_per_kloc": float(vals.sum() * 1000 / self.sloc),
            }
            for agg_name, agg_value in aggs.items():
                features.append(Feature(
                    codebase_path=codebase_path,
                    author=author,
                    language=language,
                    tool=tool,
                    category=category,
                    rule_id=rule_id,
                    rule_name=rule_name,
                    metric=metric,
                    aggregation=agg_name,
                    value_type=value_type,
                    value=agg_value,
                ))
        return features
