"""Exercise actual POSIX signals against the release binary supplied by CI."""
import json
import os
import select
import signal
import subprocess
import sys
import time


def run(width, first, *, late=False, budget="2s"):
    args = [sys.argv[1]]
    if late:
        args.append("--fail-command")
    env = dict(os.environ, BLOOD_THREADS=str(width), DAEMON_HOST__WORKERS="2",
               DAEMON_HOST__SHUTDOWN_TIMEOUT=budget)
    lines = []
    with subprocess.Popen(args, stderr=subprocess.PIPE, bufsize=0, env=env) as child:
        try:
            deadline = time.monotonic() + 10
            until = '{"Phase":"stopping"}' if late else 'ready'
            while True:
                timeout = max(0, deadline - time.monotonic())
                assert select.select([child.stderr], [], [], timeout)[0], lines
                raw = child.stderr.readline()
                assert raw, lines
                lines.append(raw.decode().strip())
                if lines[-1] == until:
                    break
            child.send_signal(first)
            rest = child.communicate(timeout=10)[1]
            lines.extend(rest.decode().splitlines())
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()

    code = 130 if first == signal.SIGINT else 143
    assert child.returncode == code, (child.returncode, lines)
    records = [json.loads(line) for line in lines if line.startswith("{")]
    assert [r["Phase"] for r in records if set(r) == {"Phase"}] == ["started", "stopping", "stopped"], lines
    assert sorted(lines[2:4]) == ["worker 0 stopped", "worker 1 stopped"], lines
    assert lines[4] == '{"Phase":"stopping"}', lines
    stages = [r["Stage"] for r in records if "Stage" in r]
    expected = ["command"] if late else ["hook", "shutdown"] if budget == "15ms" else []
    assert stages == expected, lines
    assert records[-1] == dict(Reason="failed" if late else "requested",
                               Signal=first.name, ExitCode=code), lines
    print(f"width {width}, {first.name}, {budget}, failures {stages}, exit {code}")


if __name__ == "__main__":
    for width in (1, 4):
        run(width, signal.SIGINT)
        run(width, signal.SIGTERM)
        run(width, signal.SIGTERM, late=True)
        run(width, signal.SIGINT, budget="15ms")
    bad = subprocess.run([sys.argv[1]], env=dict(os.environ, DAEMON_HOST__SHUTDOWN_TIMEOUT="0s"),
                         capture_output=True, timeout=10)
    assert bad.returncode == 2 and b"DAEMON_HOST__SHUTDOWN_TIMEOUT" in bad.stderr, bad
    assert b"started" not in bad.stderr and b"ready" not in bad.stderr, bad
