# eval_metric_gen

Per-codebase feature extractor: runs static-analysis tools across multiple languages, normalizes their output into a long-format CSV of `(codebase, tool, rule, metric, aggregation, value)` rows for downstream ML training.

## Pipeline

```
codebase/ -> Detector -> Runner -> Parsers -> Normalizer -> Aggregator -> Writer -> features.csv
```

`Pipeline` (in `src/pipeline.py`) loops over `detected_languages x registered_tools`. No tool-specific code in the pipeline itself — everything routes through the registry.

## Layout

```
config/
  tools.yaml              language -> [tools, extensions, image];  tool -> command
  rule_to_category.csv    rule -> universal category mapping (Style/Complexity/...)
docker/
  python.Dockerfile       pinned tool versions per language family
src/
  schema.py               Record, Feature, Tool dataclasses
  registry.py             YAML -> Tool instances; PARSERS map (tool_name -> ParserBase class)
  detector.py             file extensions -> set of languages
  runner.py               generic `run(tool, codebase)`; invokes Docker
  parsers/
    base.py               ParserBase ABC: parse(output_path, codebase) -> list[Record]
    pylint_parser.py
  normalizer.py           attaches codebase_path, author, category to Records
  aggregator.py           groups Records into 9 aggregations -> list[Feature]
  writer.py               long-format CSV
  pipeline.py             Pipeline class wires the layers
  cli.py                  command-line entry
tests/                    per-tool golden fixtures + invariant tests
out/                      raw tool outputs (gitignored)
results/                  features.csv outputs
```

## Usage

First-time setup (one-off):

```bash
make install                                       # creates .venv and installs pandas/click/pyyaml
make build                                         # builds Docker images for each language
```

Then for any codebase:

```bash
make run CODEBASE=../codes/python/merge_sort_code/good AUTHOR=merge_sort
make run CODEBASE=../codes/python/merge_sort_code/bad  AUTHOR=merge_sort
make test
```

The Makefile uses a project-local venv at `.venv/` (Homebrew Python blocks `pip install` outside a venv per PEP 668). `make run` re-creates the venv automatically if it's missing.

## Cleanup

```bash
make clean             # remove out/ and results/ contents
make clean-docker      # remove only containers labeled app=emg (other projects untouched)
make stop-docker       # quit Docker Desktop to free its VM memory (~4-8GB)
```

Each tool container is constrained to `--memory=1g --cpus=2`, and runner streams stdout to disk instead of buffering in Python RAM — both keep memory usage flat on large codebases.

## Adding a new tool

1. Write `src/parsers/<tool>_parser.py` — subclass `ParserBase`, return `list[Record]`.
2. Register it in `src/registry.py`: add `"<tool>": <Tool>Parser` to `PARSERS`.
3. Add it to `config/tools.yaml`:
   ```yaml
   tools:
     <tool>:
       language: <python|javascript|java|cpp>
       command: "<shell command writing JSON to stdout>"
   ```
   And add `<tool>` to that language's `tools:` list.
4. Add a default category in `config/rule_to_category.csv`: `<tool>,*,<Category>`.
5. Install the binary in the corresponding `docker/<language>.Dockerfile`.
6. Save a fixture under `tests/fixtures/<tool>_sample.json` and an expected output under `tests/golden/<tool>_expected.csv`.

Pipeline code never changes.

## Adding a new language

1. Write `docker/<language>.Dockerfile`.
2. Add a `languages:` block in `config/tools.yaml` with `extensions`, `image`, and `tools: []`.
3. Add tools per the workflow above.


---

## Running

Single codebase:

```bash
make run CODEBASE=../codes/python/merge_sort_code/good AUTHOR=merge_sort
```

The pipeline auto-detects the language from file extensions and runs every tool registered for that language. Output lands in `results/features_<safe_codebase_path>.csv`.

Batch run over many codebases:

```bash
make clean
for c in ../codes/python/merge_sort_code/good \
         ../codes/python/merge_sort_code/bad \
         ../codes/js/<project>/good \
         ../codes/js/<project>/bad \
         ../codes/java/<project>/good \
         ../codes/java/<project>/bad \
         ../codes/c/<project>/good \
         ../codes/c/<project>/bad; do
  make run CODEBASE=$c AUTHOR=test
done
```

Same `make run` for every language — no per-language flags. Language detection is automatic.