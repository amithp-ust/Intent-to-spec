"""Launcher shim (experiment harness only). Runs the unchanged i2s CLI with two resilience tweaks:
1) tolerate Windows temp-folder cleanup races; 2) retry a judge call when the Copilot CLI could not
reach its model catalog (transport failure, no score was produced). Prompts, scoring and the
one-time-token protocol are untouched; every accepted score still comes from a real isolated call."""
import sys, time, tempfile
_Orig = tempfile.TemporaryDirectory
class _TD(_Orig):
    def __init__(self, *a, **k):
        k.setdefault("ignore_cleanup_errors", True); super().__init__(*a, **k)
tempfile.TemporaryDirectory = _TD

from i2s.gate import judge as _j
_orig_run = _j.CopilotJudge._run
TRANSIENT = ("Failed to load models", "Model catalog", "dns error", "handshake", "unexpected EOF", "ENOTFOUND", "ECONNRESET")
def _run(self, args, cwd=None, prompt=None, timeout=180):
    for attempt in range(1, 7):
        try:
            return _orig_run(self, args, cwd=cwd, prompt=prompt, timeout=timeout)
        except _j.JudgeUnavailable as exc:
            if attempt == 6 or not any(t in str(exc) for t in TRANSIENT):
                raise
            print(f"[shim] transient Copilot transport error, retry {attempt}/5", file=sys.stderr, flush=True)
            time.sleep(5 * attempt)
_j.CopilotJudge._run = _run

from i2s.cli import main
sys.exit(main())
