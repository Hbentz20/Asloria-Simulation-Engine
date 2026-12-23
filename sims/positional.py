"""Maintained positional entry point. Run in a fresh interpreter, separately from replay.py."""
from importlib import import_module
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1] / "candidates/u1"
_DRIVER = _ROOT / "controlled/sims"
_CLEARED = _ROOT / "host_v2"


def _load(folder, name):
    # The accepted standalone modules use absolute sibling imports. Never reuse
    # the campaign engine or the archived evacuation adapter under those names.
    sys.path.insert(0, str(folder))
    try:
        module = import_module(name)
    finally:
        sys.path.pop(0)
    if Path(module.__file__).resolve() != folder / (name + ".py"):
        raise ImportError(f"Conflicting {name}. Use a fresh positional process.")
    return module


engine = _load(_DRIVER, "calibration_engine")


def fight_pos(s1, s2, maxr=60, *, u1=None, actions=None, rolls=None, end_after=None):
    """Pass a casualty.Host to opt in. Round keys are local to this call."""
    if u1 is None:
        if any(value is not None for value in (actions, rolls, end_after)):
            raise ValueError("U1 inputs require an explicit host")
        return engine.fight_pos(s1, s2, maxr, events=None)

    from .casualty import Host
    if not isinstance(u1, Host):
        raise TypeError("Expected a maintained casualty.Host")
    return u1._fight(s1, s2, maxr, actions, rolls, end_after)
