"""Restricted unpickler for SAFE rollout pickles (untrusted data).

Only a small allowlist of globals is resolved; anything else raises and is reported.
numpy arrays are rebuilt from their raw bytes by stub objects (no numpy reconstruct code
from the pickle is trusted beyond dtype construction). bfloat16 arrays (ml_dtypes, not
installed here) are returned as BF16 wrappers holding the raw uint16 bits.
"""
import io
import pickle
import pickletools
import collections

import numpy as np


class BF16:
    """Raw bfloat16 bits (uint16 array)."""
    def __init__(self, u16):
        self.u16 = u16
        self.shape = u16.shape

    def to_f32(self):
        return bf16_bits_to_f32(self.u16)


def bf16_bits_to_f32(u16):
    return (u16.astype(np.uint32) << 16).view(np.float32)


def f32_to_bf16_bits(x):
    """Round-to-nearest-even float32 -> bfloat16 bits (same as ml_dtypes / Eigen for finite values)."""
    x = np.ascontiguousarray(x, dtype=np.float32)
    u = x.view(np.uint32).astype(np.uint64)
    bias = ((u >> 16) & 1) + 0x7FFF
    out = ((u + bias) >> 16).astype(np.uint16)
    nan = np.isnan(x)
    if nan.any():
        out[nan] = 0x7FC0
    return out


class _BF16Marker:
    pass


class _DtypeStub:
    def __init__(self, *args):
        self.args = args
        self.is_bf16 = len(args) > 0 and args[0] is _BF16Marker
        self.real = None
        if not self.is_bf16:
            self.real = np.dtype(*args)

    def __setstate__(self, state):
        self.state = state
        if self.real is not None:
            # byte order is the 2nd element of the dtype state tuple
            if isinstance(state, tuple) and len(state) > 1 and state[1] in ("<", ">", "|", "="):
                bo = state[1]
                if bo in ("<", ">"):
                    self.real = self.real.newbyteorder(bo)


class _ArrayStub:
    def __init__(self, *args):
        self.args = args
        self.value = None

    def __setstate__(self, state):
        version, shape, dt, fortran, raw = state[0], state[1], state[2], state[3], state[4]
        if not isinstance(raw, (bytes, bytearray)):
            raise pickle.UnpicklingError("object-dtype ndarray not allowed")
        order = "F" if fortran else "C"
        if isinstance(dt, _DtypeStub) and dt.is_bf16:
            a = np.frombuffer(raw, dtype="<u2").reshape(shape, order=order).copy()
            self.value = BF16(a)
        else:
            d = dt.real if isinstance(dt, _DtypeStub) else np.dtype(dt)
            if d.hasobject:
                raise pickle.UnpicklingError("object dtype not allowed")
            self.value = np.frombuffer(raw, dtype=d).reshape(shape, order=order).copy()


def _reconstruct(cls, shape, typecode):
    return _ArrayStub()


def _frombuffer(buf, dt, shape, order):
    raw = bytes(buf)
    if isinstance(dt, _DtypeStub) and dt.is_bf16:
        return BF16(np.frombuffer(raw, dtype="<u2").reshape(shape, order=order).copy())
    d = dt.real if isinstance(dt, _DtypeStub) else np.dtype(dt)
    if d.hasobject:
        raise pickle.UnpicklingError("object dtype not allowed")
    return np.frombuffer(raw, dtype=d).reshape(shape, order=order).copy()


def _scalar(dt, raw=None):
    d = dt.real if isinstance(dt, _DtypeStub) else dt
    if isinstance(dt, _DtypeStub) and dt.is_bf16:
        return BF16(np.frombuffer(raw, dtype="<u2").copy().reshape(()))
    if d.hasobject:
        raise pickle.UnpicklingError("object scalar not allowed")
    return np.frombuffer(raw, dtype=d)[0]


ALLOWED_BUILTINS = {"int", "float", "complex", "bool", "str", "bytes", "bytearray",
                    "list", "tuple", "dict", "set", "frozenset", "slice", "range"}


class RestrictedUnpickler(pickle.Unpickler):
    def __init__(self, f, seen_globals=None):
        super().__init__(f)
        self.seen_globals = seen_globals if seen_globals is not None else collections.Counter()

    def find_class(self, module, name):
        self.seen_globals[f"{module}.{name}"] += 1
        if module in ("numpy.core.multiarray", "numpy._core.multiarray"):
            if name == "_reconstruct":
                return _reconstruct
            if name == "scalar":
                return _scalar
        if module in ("numpy.core.numeric", "numpy._core.numeric") and name == "_frombuffer":
            return _frombuffer
        if module == "numpy" and name == "ndarray":
            return np.ndarray  # only passed as an argument to _reconstruct (ignored)
        if module == "numpy" and name == "dtype":
            return _DtypeStub
        if module.startswith("ml_dtypes") and name == "bfloat16":
            return _BF16Marker
        if module == "builtins" and name in ALLOWED_BUILTINS:
            import builtins
            return getattr(builtins, name)
        if module == "_codecs" and name == "encode":
            import _codecs  # used by protocol-2 pickles to encode bytes objects
            return _codecs.encode
        if module == "collections" and name in ("OrderedDict", "defaultdict"):
            return getattr(collections, name)
        raise pickle.UnpicklingError(f"global not allowed: {module}.{name}")

    def persistent_load(self, pid):
        raise pickle.UnpicklingError(f"persistent id not allowed: {pid!r}")


def _resolve(obj):
    if isinstance(obj, _ArrayStub):
        return obj.value
    if isinstance(obj, dict):
        return {k: _resolve(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_resolve(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_resolve(v) for v in obj)
    if isinstance(obj, _DtypeStub):
        return obj.real if obj.real is not None else "bfloat16"
    return obj


def restricted_load(data: bytes, seen_globals=None):
    return _resolve(RestrictedUnpickler(io.BytesIO(data), seen_globals).load())


def list_globals(data: bytes):
    """Static scan with pickletools (no execution): GLOBAL / STACK_GLOBAL names referenced
    (memo-aware for protocol 4/5) and counts of object-building opcodes."""
    out = collections.Counter()
    stack_strs = []   # recent string pushes (incl. memo gets)
    memo = {}
    last = None
    n_memo = 0
    for op, arg, pos in pickletools.genops(io.BytesIO(data)):
        nm = op.name
        if nm == "GLOBAL":
            out[arg.replace(" ", ".")] += 1
        if nm in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE", "BINUNICODE8"):
            last = arg; stack_strs.append(arg)
        elif nm in ("BINGET", "LONG_BINGET", "GET"):
            v = memo.get(arg); stack_strs.append(v); last = v
        elif nm == "MEMOIZE":
            memo[n_memo] = last; n_memo += 1
        elif nm in ("BINPUT", "LONG_BINPUT", "PUT"):
            memo[arg] = last
        elif nm == "STACK_GLOBAL":
            out[f"{stack_strs[-2]}.{stack_strs[-1]}" if len(stack_strs) >= 2 else "?"] += 1
        else:
            if nm not in ("MEMOIZE", "BINPUT", "LONG_BINPUT", "PUT"):
                last = None
        if nm in ("REDUCE", "BUILD", "INST", "OBJ", "NEWOBJ", "NEWOBJ_EX", "PERSID", "BINPERSID", "EXT1", "EXT2", "EXT4"):
            out[f"<op {nm}>"] += 1
    return out
