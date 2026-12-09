"""Install one wheel in a clean environment and exercise the installed CLI."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import venv


def check(wheel: Path) -> None:
    wheel = wheel.resolve(strict=True)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        project = root / "project"
        project.mkdir()
        install = root / "venv"
        venv.EnvBuilder(with_pip=True).create(install)
        windows = os.name == "nt"
        scripts = install / ("Scripts" if windows else "bin")
        python = scripts / ("python.exe" if windows else "python")
        cli = scripts / ("hawkins.exe" if windows else "hawkins")
        env = os.environ.copy()
        for key in ("PYTHONPATH", "PYTHONHOME", "HAWKINS_CONTEXT_DIR"):
            env.pop(key, None)

        def run(*command):
            return subprocess.run(command, cwd=project, env=env, check=True,
                                  stdout=subprocess.PIPE, text=True).stdout

        run(python, "-I", "-m", "pip", "--isolated", "install", "--no-index", "--no-deps", wheel)
        run(cli, "--help")
        run(cli, "init", "--yes", "--target", "universal,codex")
        if Path(run(cli, "context").strip()).resolve() != project / ".hawkins.md":
            raise RuntimeError("Installed CLI did not resolve the initialized project")
        for relative in (".hawkins.md", ".hawkins/workflow.json", ".hawkins/reference/setup.md",
                         ".agents/skills/hawkins/SKILL.md", ".codex/agents/steve.toml"):
            if not (project / relative).is_file():
                raise RuntimeError(f"Installed CLI did not generate {relative}")
        run(python, ".hawkins/workflow.py", "--help")
    print(f"Installed CLI and project initialization passed for {wheel.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    check(parser.parse_args().wheel)
