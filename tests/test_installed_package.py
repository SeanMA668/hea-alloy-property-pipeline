"""The built wheel must predict on its own, away from the repository."""

import json
import os
import subprocess
import sys
import zipfile

import pytest

from pipeline import paths as P
from pipeline.api import predict

R5_1 = {"W": 35.0, "Mo": 21.4, "Ta": 28.8, "Nb": 8.4, "V": 6.4}


@pytest.fixture(scope="module")
def installed(tmp_path_factory):
    """The wheel unpacked in an empty folder."""
    t = tmp_path_factory.mktemp("wheel")
    cmd = [sys.executable, "-m", "pip", "wheel", "-q", "--no-deps", "-w", str(t), str(P.ROOT)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        pytest.fail(r.stderr[-2000:])
    with zipfile.ZipFile(next(t.glob("*.whl"))) as z:
        z.extractall(t / "site")
    return t / "site"


def _run(installed, code):
    env = {**os.environ, "PYTHONPATH": str(installed)}
    return subprocess.run(
        [sys.executable, "-c", code], cwd=installed, env=env, capture_output=True, text=True
    )


def test_wheel_predicts_the_same_as_the_repository(installed):
    code = f"import json, pipeline.api as a; print(a.__file__); print(json.dumps(a.predict({R5_1})))"
    r = _run(installed, code)
    assert r.returncode == 0, r.stderr[-2000:]
    where, out = r.stdout.splitlines()[-2:]
    assert where.startswith(str(installed))
    got, ref = json.loads(out), predict(R5_1)
    assert got["thermocalc"] == ref["thermocalc"]
    assert got["solidus"]["mean_C"] == pytest.approx(ref["solidus"]["mean_C"], abs=0.01)
    assert got["yield_strength_MPa"] == pytest.approx(ref["yield_strength_MPa"])
    assert got["gamma_usf_Jm2"] == pytest.approx(ref["gamma_usf_Jm2"], abs=1e-3)
    assert got["cost"] == pytest.approx(ref["cost"])


def test_report_commands_explain_that_they_need_a_clone(installed):
    r = _run(installed, "from pipeline.cli import main; raise SystemExit(main(['creep']))")
    assert r.returncode == 2 and "needs a clone" in r.stderr
