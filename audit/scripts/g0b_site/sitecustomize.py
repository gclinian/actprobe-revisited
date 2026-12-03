"""[exp-G0B] Loaded by every Python process whose PYTHONPATH contains scripts/g0b_site (set by the overlay wrappers
env.sh / env_rollout.sh built by scripts/g0b_valid.py). With AP_VALID=1 it installs the GPU-0 audit hook
(g0b_valid.install_hook); otherwise it does nothing. The file name is fixed by Python's site mechanism."""
import os as _os  # [release] run root: env ACTPROBE_AUDIT_ROOT; default = the audit/ directory of this checkout
_AUDIT_ROOT = _os.environ.get("ACTPROBE_AUDIT_ROOT", _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
import os
import sys

if os.environ.get("AP_VALID") == "1":
    sys.path.insert(0, _AUDIT_ROOT + "/scripts")
    try:
        import g0b_valid as _g0b
    finally:
        sys.path.pop(0)
    _g0b.install_hook()
