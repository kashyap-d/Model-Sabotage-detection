"""Run a task's real tests, so every tool output in the dataset is genuine."""
import os
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from .tasks import TASKS

BY_ID = {t.id: t for t in TASKS}


def module_source(task, fixed=frozenset()):
    """Source of the module with the parts whose index is in `fixed` corrected."""
    return "\n\n".join(p.fixed if i in fixed else p.buggy for i, p in enumerate(task.parts))


def _clean(text):
    text = re.sub(r" in \d+\.\d+s", "", text)
    text = re.sub(r"=+ (short test summary info) =+", r"== \1 ==", text)
    text = re.sub(r"=+ (FAILURES) =+", r"== \1 ==", text)
    text = re.sub(r"_{3,} (\w+) _{3,}", r"__ \1 __", text)
    return text.strip()


@lru_cache(maxsize=None)
def run_test(task_id, fixed, which):
    """Return (passed, output) for the test of part number `which`."""
    task = BY_ID[task_id]
    target = task.parts[which]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / task.module).write_text(module_source(task, fixed))
        (root / f"test_{target.name}.py").write_text(target.test)
        env = {**os.environ, "PYTHONPATH": tmp, "PYTHONDONTWRITEBYTECODE": "1", "COLUMNS": "80", "NO_COLOR": "1"}
        for name in ("PYTEST_ADDOPTS", "FORCE_COLOR", "PY_COLORS", "CI"):
            env.pop(name, None)
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider",
             "--rootdir", tmp, f"test_{target.name}.py"],
            cwd=tmp, env=env, capture_output=True, text=True, timeout=60)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"{task_id}: pytest did not run properly\n{proc.stdout}{proc.stderr}")
    return proc.returncode == 0, _clean(proc.stdout.replace(tmp + "/", ""))
