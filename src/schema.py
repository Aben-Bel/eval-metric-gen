from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.parsers.base import ParserBase


@dataclass
class Record:
    file: str
    tool: str
    rule_id: str
    rule_name: str
    metric: str
    value_type: str
    value: float
    scope: str = "file"
    codebase_path: str = ""
    author: str = ""
    language: str = ""
    category: str = ""


@dataclass
class Feature:
    codebase_path: str
    author: str
    language: str
    tool: str
    category: str
    rule_id: str
    rule_name: str
    metric: str
    aggregation: str
    value_type: str
    value: float


@dataclass
class Tool:
    name: str
    language: str
    command: str
    parser: "ParserBase"
