**Stage 3: how well each source-only score separates scenarios with a presence-label association (63 present, 54 absent units on the held-out tasks; 84 and 72 on the development tasks) from those without; intervals resample datasets; the flag rule is the fixed threshold 0.02**

| Score | Detection AUROC (development) | Detection AUROC (held-out) | Absent units flagged (> 0.02), development | Absent units flagged (> 0.02), held-out | Present units flagged, development / held-out |
|---|---|---|---|---|---|
| MTRS (rate-matched transplant) | 0.147 [0.093, 0.224] | 0.273 [0.228, 0.319] | 0.42 [0.33, 0.49] | 0.41 [0.33, 0.48] | 0.00 / 0.00 |
| ARS (raw, A11) | 0.973 [0.964, 0.989] | 0.997 [0.991, 1.000] | 0.19 [0.04, 0.38] | 0.00 [0.00, 0.00] | 0.94 / 0.86 |
| ARS excess (permutation null, A14) | 0.976 [0.966, 0.991] | 0.997 [0.989, 1.000] |  |  |  |
| ARS^val (validation table, A16) | 0.986 [0.975, 0.996] | 1.000 [1.000, 1.000] | 0.01 [0.00, 0.04] | 0.00 [0.00, 0.00] | 0.92 / 0.86 |
| E = max(MTRS, ARS) | 0.892 [0.869, 0.917] | 0.903 [0.869, 0.935] | 0.57 [0.42, 0.72] | 0.41 [0.33, 0.48] | 0.94 / 0.86 |
| max(MTRS, ARS excess) | 0.891 [0.866, 0.917] | 0.902 [0.867, 0.934] |  |  |  |
| max(MTRS, ARS^val) | 0.889 [0.866, 0.909] | 0.903 [0.867, 0.933] | 0.43 [0.35, 0.50] | 0.41 [0.33, 0.48] | 0.92 / 0.86 |
