import hashlib
import subprocess
from pathlib import Path

from src.schema import Tool


class Runner:
    """Runs any Tool in its language's Docker image. No per-tool logic."""

    def __init__(self, out_dir: Path, image_for: dict[str, str]):
        self.out_dir = out_dir
        self.image_for = image_for

    def run(self, tool: Tool, codebase: Path) -> Path:
        codebase = codebase.resolve()
        h = hashlib.md5(str(codebase).encode()).hexdigest()[:8]
        out_dir = self.out_dir / h
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"{tool.name}.json"

        image = self.image_for[tool.language]
        cmd = [
            "docker", "run", "--rm",
            "--label", "app=emg",
            "--memory=1g", "--cpus=2",
            "-v", f"{codebase}:/code:ro",
            "-w", "/code",
            image,
            "sh", "-c", tool.command,
        ]
        with out_file.open("w") as f:
            subprocess.run(cmd, stdout=f, stderr=subprocess.DEVNULL, timeout=600)
        return out_file
