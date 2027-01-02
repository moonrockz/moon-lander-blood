"""Kill the release binary during its second delivery, then restart it twice."""
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile


def exercise(binary, width):
    env = dict(os.environ, BLOOD_THREADS=str(width))
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "ledger.json"
        cmd = [binary, str(path)]
        with subprocess.Popen(cmd + ["--pause"], env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, bufsize=0) as child:
            try:
                for event in (b"a", b"b"):
                    assert select.select([child.stderr], [], [], 10)[0], "delivery timed out"
                    line = child.stderr.readline()
                    assert line == b"delivering " + event + b"\n", line
                child.kill()
                assert child.wait(timeout=5) == -signal.SIGKILL
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)
        stream, = json.loads(path.read_bytes())["streams"]
        assert [e["id"] for e in stream["events"]] == ["a", "b"]
        progress, = stream["saved"]
        assert progress["position"] == 1
        assert json.loads(progress["state"]) == {"receipts": 1, "cents": 250}
        for expected in ("delivering b\n", ""):
            result = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=10, check=True)
            assert result.stderr == expected, result
            assert result.stdout == "2 receipts, 750 cents, checkpoint 2\n", result
        # A readable journal can still contain state incompatible with this consumer.
        # The worker must unblock the waiting command on failure before its 30s timeout.
        image = json.loads(path.read_bytes())
        image["streams"][0]["saved"][0]["state"] = "false"
        incompatible = json.dumps(image, separators=(",", ":")).encode()
        path.write_bytes(incompatible)
        result = subprocess.run(cmd, env=env, capture_output=True, timeout=10)
        assert result.returncode == 1 and b"receipt processing failed" in result.stderr, result
        assert not result.stdout and path.read_bytes() == incompatible
        broken = b'{"version":1,"streams":'
        path.write_bytes(broken)
        result = subprocess.run(cmd, env=env, capture_output=True, timeout=10)
        assert result.returncode == 1 and not result.stdout and path.read_bytes() == broken
        print(f"width {width}, killed before commit 2, replayed b once, 750 cents, corrupt store preserved")


if __name__ == "__main__":
    for width in (1, 4):
        exercise(str(Path(sys.argv[1]).resolve()), width)
