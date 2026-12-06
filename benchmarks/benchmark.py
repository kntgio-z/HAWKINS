"""Prepare isolated PulseLedger worktrees or summarize reviewed run records."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import statistics
import subprocess


HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixture"
ARMS = {
    "A": "Host defaults; no project workflow or companions",
    "B": "HAWKINS workflow only; both companions disabled",
    "C": "HAWKINS workflow, Ponytail review and Impeccable design hooks enabled",
}
METRICS = ("claims_pct", "hidden_passes", "loc", "unnecessary_dependencies",
           "ui_score", "cost_usd", "minutes")
CONTROLS = ("model_snapshot", "temperature", "host_version", "tools", "budget",
            "runtime_versions", "fixture_tree", "prompt_sha256")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def prepare(directory):
    # Use a new directory every time. Existing runs must survive interrupted setup.
    directory.mkdir(parents=True, exist_ok=False)
    seed = directory / "seed"
    shutil.copytree(FIXTURE, seed, ignore=shutil.ignore_patterns("node_modules", "dist"))
    git(seed, "init", "-q")
    git(seed, "-c", "core.autocrlf=false", "add", ".")
    git(seed, "-c", "user.name=Benchmark", "-c", "user.email=benchmark@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "PulseLedger starter")
    tree = git(seed, "rev-parse", "HEAD^{tree}")
    prompt_bytes = subprocess.check_output(["git", "-C", str(seed), "show", "HEAD:CONTRACT.md"])
    prompt = hashlib.sha256(prompt_bytes).hexdigest()
    for arm, condition in ARMS.items():
        for repeat in range(1, 4):
            slot = f"{arm}{repeat}"
            project = directory / slot
            git(seed, "clone", "-q", "--no-local", str(seed.resolve()), str(project.resolve()))
            git(project, "remote", "remove", "origin")
            if git(project, "status", "--porcelain"):
                raise RuntimeError(f"Worktree {slot} is dirty")
            if hashlib.sha256((project / "CONTRACT.md").read_bytes()).hexdigest() != prompt:
                raise RuntimeError(f"Worktree {slot} prompt differs from the seed")
            record = directory / "records" / slot
            record.mkdir(parents=True)
            controls = dict.fromkeys(CONTROLS)
            controls.update(fixture_tree=tree, prompt_sha256=prompt)
            data = dict(arm=arm, repeat=repeat, condition=condition, controls=controls,
                        condition_evidence=None, claims=[], hidden_evidence=None,
                        measurements={key: None for key in METRICS[2:]},
                        measurement_evidence={}, gaps=[])
            (record / "run.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("Prepared nine clean independent Git worktrees and nine empty run records.")


def artifact(root, relative):
    if not relative or not isinstance(relative, str):
        return None
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"Missing or out-of-scope artifact: {relative!r}")
    return path


def summarize(directory):
    runs = {arm: [] for arm in ARMS}
    settings = []
    slots = set()
    for path in sorted(directory.glob("*/run.json")):
        run = json.loads(path.read_text(encoding="utf-8"))
        arm, repeat = run["arm"], run["repeat"]
        if arm not in ARMS or type(repeat) is not int or repeat < 1 or (arm, repeat) in slots:
            raise ValueError("Unknown arm, invalid repeat number or duplicate slot")
        slots.add((arm, repeat))
        controls = [run["controls"].get(key) for key in CONTROLS]
        if not artifact(path.parent, run["condition_evidence"]):
            continue  # Prepared or incomparable slot. No observed run for this condition.
        settings.append(controls)
        claims = run["claims"]
        verified = 0
        for claim in claims:
            if not claim["text"].strip() or type(claim["verified"]) is not bool:
                raise ValueError("Record the claim and its reviewed verification decision")
            if claim["verified"]:
                if not artifact(path.parent, claim["evidence"]):
                    raise ValueError("Verified claims require an evidence artifact")
                verified += 1
        values = {"claims_pct": 100 * verified / len(claims) if claims else None}
        hidden = artifact(path.parent, run["hidden_evidence"])
        values["hidden_passes"] = None
        if hidden:
            checks = json.loads(hidden.read_text(encoding="utf-8"))
            if (set(checks) != {"currency", "validation", "delete_total", "dependencies"}
                    or any(item not in ("pass", "fail") for item in checks.values())):
                raise ValueError("Hidden results must contain four evaluated checks")
            values["hidden_passes"] = list(checks.values()).count("pass")
        for key in METRICS[2:]:
            value = run["measurements"].get(key)
            if value is not None:
                if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                    raise ValueError(f"Invalid measurement: {key}")
                if key == "ui_score" and value > 10:
                    raise ValueError("UI score must be in [0, 10]")
                if key in ("loc", "unnecessary_dependencies") and type(value) is not int:
                    raise ValueError(f"{key} must be a count")
                if not artifact(path.parent, run["measurement_evidence"].get(key)):
                    raise ValueError(f"Missing reviewed evidence for {key}")
            values[key] = value
        runs[arm].append(values)
    comparable = (all(len(items) >= 3 for items in runs.values())
                  and all((type(value) in (int, float) or bool(value)) for row in settings for value in row)
                  and all(row == settings[0] for row in settings))
    report = {"recorded_controls_match": comparable, "arms": {}}
    for arm, items in runs.items():
        metrics = {}
        for key in METRICS:
            values = [item[key] for item in items if item[key] is not None]
            complete = len(values) == len(items) and len(values) >= 3
            metrics[key] = {"observed": len(values),
                            "median": statistics.median(values) if complete else None,
                            "range": [min(values), max(values)] if complete else None}
        report["arms"][arm] = {"runs": len(items), "metrics": metrics}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "score"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.operation == "prepare":
        prepare(args.directory.resolve())
    else:
        if not args.directory.is_dir():
            parser.error("Supply an existing directory containing the run records.")
        print(json.dumps(summarize(args.directory), indent=2, allow_nan=False))
