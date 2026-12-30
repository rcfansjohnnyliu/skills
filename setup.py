"""Include the skill resources and reference files with the Python distribution."""
from pathlib import Path
from collections import defaultdict

from setuptools import setup


def resources():
    directories = defaultdict(list)
    paths = list(Path(".").glob("*.md")) + list(Path(".").glob("requirements*.txt"))
    for folder in (".agents/skills", "docs", "examples", "scripts"):
        paths.extend(Path(folder).rglob("*"))
    for path in sorted(paths):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix in {
            ".md", ".json", ".py", ".ps1", ".txt", ".yaml", ".jpg", ".ply", ".html"
        }:
            directories[f"share/cad-engineering-agent/{path.parent.as_posix()}"].append(path.as_posix())
    return list(directories.items())


setup(data_files=resources())
