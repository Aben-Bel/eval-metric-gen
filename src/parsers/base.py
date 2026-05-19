from abc import ABC, abstractmethod
from pathlib import Path

from src.schema import Record


class ParserBase(ABC):
    tool_name: str

    @abstractmethod
    def parse(self, output_path: Path, codebase_path: Path) -> list[Record]:
        ...
