# Engine reconstruction · PASS
Stage 1A hash-verified base from Calibration Engine Review/calibration_engine.py, 101,193 bytes
`1ce0db17bb2684fecd0f83357bd276f73ee3b6ad48da3085edbdbf7ff34b7e14`

Combined patch from Asloria-Expedition-Travel-v0.2-Collapse-and-Stabilization.zip (SHA-256 8d445402d4acc00648eecbaed6357fed017c46e3599450a0bc340bbdca7594ad), member sims/calibration_engine_c3e39f92_from_1ce0db17.patch, stored here as combined.patch
`c85f695cd7c9a9407a3b4af93b01ae8495d25627523e1fe2cb16183d7c35132d`

From this evidence directory in a disposable copy, GNU patch 2.8 successfully applied all 16 hunks without fuzz or offset. No other patch was applied. The output matched both the archived and staged campaign engines byte for byte.

```sh
patch -p0 --batch --fuzz=0 --verbose -o rebuilt.py < combined.patch
echo "c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6  rebuilt.py" | sha256sum -c -
```

The short-lived comparison output was discarded. The log is in proof.txt. Do not stack the older Shove patch. The 6868c00c legacy reference remains a historical comparator inside the frozen native tests only. Neither active engine uses it.
