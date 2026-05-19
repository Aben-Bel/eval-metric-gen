from dataclasses import dataclass
from pathlib import Path

import yaml

from src.parsers.base import ParserBase
from src.parsers.bandit_parser import BanditParser
from src.parsers.checkstyle_parser import CheckstyleParser
from src.parsers.cppcheck_parser import CppcheckParser
from src.parsers.eslint_parser import EslintParser
from src.parsers.jscpd_parser import JscpdParser
from src.parsers.mypy_parser import MypyParser
from src.parsers.osv_parser import OsvParser
from src.parsers.pmd_parser import PmdParser
from src.parsers.pylint_parser import PylintParser
from src.parsers.radon_parser import RadonParser
from src.parsers.ruff_parser import RuffParser
from src.parsers.semgrep_parser import SemgrepParser
from src.schema import Tool


PARSERS: dict[str, type[ParserBase]] = {
    "pylint": PylintParser,
    "ruff": RuffParser,
    "bandit": BanditParser,
    "radon": RadonParser,
    "mypy": MypyParser,
    "semgrep": SemgrepParser,
    "osv-scanner": OsvParser,
    "eslint": EslintParser,
    "jscpd": JscpdParser,
    "pmd": PmdParser,
    "checkstyle": CheckstyleParser,
    "cppcheck": CppcheckParser,
}


@dataclass
class LanguageConfig:
    name: str
    extensions: list[str]
    tools: list[str]
    image: str


@dataclass
class Registry:
    tools: dict[str, Tool]
    languages: dict[str, LanguageConfig]

    def ext_to_language(self) -> dict[str, str]:
        return {ext: lang.name for lang in self.languages.values() for ext in lang.extensions}

    def tools_for(self, language: str) -> list[Tool]:
        cfg = self.languages.get(language)
        if cfg is None:
            return []
        return [self.tools[t] for t in cfg.tools if t in self.tools]

    def image_for(self, language: str) -> str:
        return self.languages[language].image


def load_registry(config_path: Path) -> Registry:
    data = yaml.safe_load(config_path.read_text())

    languages = {
        name: LanguageConfig(name=name, extensions=cfg["extensions"],
                             tools=cfg["tools"], image=cfg["image"])
        for name, cfg in data["languages"].items()
    }

    tools = {}
    for tool_name, cfg in data["tools"].items():
        if tool_name not in PARSERS:
            continue
        tools[tool_name] = Tool(
            name=tool_name,
            language=cfg["language"],
            command=cfg["command"],
            parser=PARSERS[tool_name](),
        )

    return Registry(tools=tools, languages=languages)
