from pathlib import Path

import click

from src.detector import LanguageDetector
from src.normalizer import Normalizer
from src.pipeline import Pipeline
from src.registry import load_registry
from src.runner import Runner
from src.writer import CsvWriter

ROOT = Path(__file__).resolve().parent.parent


@click.command()
@click.option("--codebase", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--author", required=True, type=str)
@click.option("--tools-config", default=ROOT / "config" / "tools.yaml", type=click.Path(path_type=Path))
@click.option("--mapping", default=ROOT / "config" / "rule_to_category.csv", type=click.Path(path_type=Path))
@click.option("--out-dir", default=ROOT / "out", type=click.Path(path_type=Path))
@click.option("--results-dir", default=ROOT / "results", type=click.Path(path_type=Path))
def main(codebase, author, tools_config, mapping, out_dir, results_dir):
    registry = load_registry(tools_config)
    runner = Runner(out_dir=out_dir, image_for={lang: cfg.image for lang, cfg in registry.languages.items()})
    detector = LanguageDetector(ext_to_language=registry.ext_to_language())
    normalizer = Normalizer(mapping)
    writer = CsvWriter()

    pipeline = Pipeline(
        registry=registry,
        runner=runner,
        detector=detector,
        normalizer=normalizer,
        writer=writer,
        results_dir=results_dir,
    )
    csv_path = pipeline.run(codebase=codebase, author=author)
    click.echo(f"wrote {csv_path}")


if __name__ == "__main__":
    main()
