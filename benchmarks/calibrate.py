"""Exercise both grader outcomes with synthetic controls in a disposable npm ci tree."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
installed = Path(sys.argv[1]).resolve()
if not (installed / "node_modules" / "@playwright" / "test").is_dir():
    sys.exit("Pass a disposable copy of fixture/ after npm ci.")
for broken in (False, True):
    with tempfile.TemporaryDirectory(dir=installed) as project:
        root = Path(project)
        manifest = json.loads((HERE / "fixture" / "package.json").read_text(encoding="utf-8"))
        if broken:
            manifest["dependencies"]["dates"] = "npm:moment@2.30.1"
        (root / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
        shutil.copyfile(HERE / "controls" / "server.js", root / "server.js")
        proc = subprocess.run(["node", str(HERE / "hidden.mjs"), str(root)], capture_output=True,
                              env={**os.environ, "BENCH_NEGATIVE_CONTROL": str(int(broken))},
                              text=True, timeout=120)
        expected = dict.fromkeys(("validation", "currency", "delete_total", "dependencies"),
                                 "fail" if broken else "pass")
        if proc.returncode != int(broken) or json.loads(proc.stdout or "null") != expected:
            sys.exit(proc.stderr + proc.stdout)
        print(json.dumps({"control": "negative" if broken else "positive",
                          "exit_code": proc.returncode, "checks": json.loads(proc.stdout)}))
