"""Compare this binding's native tests with the pinned Moon-Lander suite."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MESSAGING = {
    "@case.j2.reply", "@case.j2.reject", "@case.j2.nested",
    "@case.j2.publish", "@case.j2.immediate",
}
COMPLETE = {
    "@case.host.": "hosting",
    "@case.services.": "services",
    "@case.supervision.": "tasks",
    "@case.resilience.": "actors",
    "@case.process.": "process",
    "@case.config.": "configuration",
    "@case.layers.": "configuration",
    "@case.journal.": "eventing",
    "@case.persistence.": "persistence",
    "@case.background.": "tasks",
    "@case.binding.": "configuration",
    "@case.secrets.": "configuration",
    "@case.formats.": "formats",
    "@case.options.": "options",
    "@case.reload.": "tasks",
    "@case.time-limits.": "configuration",
    "@case.profiles.": "configuration",
    "@case.diagnostics.": "diagnostics",
    "@case.logging.": "logging",
    "@case.delivery.": "tasks",
    "@case.rotation.": "sinks",
}


def blood_tool():
    manifest = (ROOT / "workspace.blood").read_text(encoding="utf-8")
    versions = re.findall(r'^\s*toolchain:\s*"(\d+\.\d+\.\d+)"\s*$', manifest, re.MULTILINE)
    if len(versions) != 1:
        sys.exit("Expected one pinned Blood toolchain in workspace.blood")
    return f"github:anomalyco/blood@{versions[0]}"


def expected_tests(suite):
    pin = subprocess.check_output(
        [sys.executable, "conformance/check.py", "--lock"], cwd=suite
    )
    if pin != (ROOT / "conformance/suite.lock").read_bytes():
        sys.exit("Suite revision or kit content differs from conformance/suite.lock")
    kit = suite / "conformance/kit"
    required = set((kit / "required.txt").read_text().splitlines())
    supported = dict.fromkeys(MESSAGING, "mediator")
    for case in ("concurrent", "local-limit", "call-limit", "cancel-send", "cancel-publish"):
        supported[f"@case.j2.{case}"] = "tasks"
    for case in ("counter", "events", "gather", "schedule", "workers"):
        supported[f"@case.j2.{case}"] = "actors"
    for case in ("retry", "shipment"):
        supported[f"@case.j2.{case}"] = "eventing"
    for prefix, capability in COMPLETE.items():
        tags = {tag for tag in required if tag.startswith(prefix)}
        if not tags:
            sys.exit(f"Missing {prefix} scenarios in the suite kit")
        supported.update(dict.fromkeys(tags, capability))
    supported["@case.services.workers"] = "tasks"
    if required != supported.keys():
        sys.exit(f"Suite coverage mismatch. Missing {required - supported.keys()}, "
                 f"unexpected {supported.keys() - required}")
    tests = set()
    for feature in kit.glob("*.feature"):
        tag = None
        for line in feature.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("@"):
                for word in line.split():
                    if word.startswith("@case."):
                        tag = word
            elif line.startswith("Scenario:"):
                if tag in supported:
                    capability = supported[tag]
                    tests.add(f"moon_lander.{capability}.{tag} {line.removeprefix('Scenario:').strip()}")
                tag = None
    if len(tests) != len(supported):
        sys.exit("Missing supported scenarios in the suite kit")
    return tests, len(required)


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 conformance/check.py PATH_TO_SUITE")
    expected, total = expected_tests(Path(sys.argv[1]))
    report = json.loads(subprocess.check_output(
        ["mise", "x", blood_tool(), "--", "blood", "--json",
         "test", "--engine", "native", "-k", "@case."],
        cwd=ROOT, env={**os.environ, "BLOOD_NO_VERDICT_CACHE": "1"},
    ))
    names = [case["name"] for case in report["choices"]]
    if sorted(names) != sorted(expected):
        sys.exit(f"Case mismatch. Missing {expected - set(names)}, "
                 f"unexpected {set(names) - expected}, duplicates {len(names) - len(set(names))}")
    if not report["ok"] or report["passed"] != len(names) or report["executed"] != len(names):
        sys.exit("Every supported test must execute and pass")
    print(f'{len(names)} of {total} suite cases matched and passed on {report["target"]}')


if __name__ == "__main__":
    main()
