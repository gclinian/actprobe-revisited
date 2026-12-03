import sys
from . import assert_gpu1
assert_gpu1(cuda="--cpu" not in sys.argv, render="--no-render" not in sys.argv)
print("[gpuguard] ok")
