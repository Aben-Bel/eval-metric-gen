from pathlib import Path


class LanguageDetector:
    def __init__(self, ext_to_language: dict[str, str]):
        self.ext_to_language = ext_to_language

    def detect(self, codebase: Path) -> set[str]:
        found: set[str] = set()
        for p in codebase.rglob("*"):
            if not p.is_file():
                continue
            if any(part in {"__pycache__", ".git", "node_modules", "build", ".vs"} for part in p.parts):
                continue
            lang = self.ext_to_language.get(p.suffix)
            if lang:
                found.add(lang)
        return found
