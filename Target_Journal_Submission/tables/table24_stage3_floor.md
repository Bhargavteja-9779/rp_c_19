**Stage 3: the floor of the association-removal stress test (GB-native; mean over datasets, seed-averaged). Raw ARS is about 0.01 when presence carries no information; the permutation null of A14 does not remove it, the reversed-direction variant is negative there, and the validation-table variant ARS^val is close to zero. Development: 12 tasks; held-out: 9 tasks**

| Scenario | ARS (raw) | Null mean (A14) | ARS_rev | ARS^val | MTRS | Loss | ARS (held-out) | ARS^val (held-out) |
|---|---|---|---|---|---|---|---|---|
| SC0 no shift | 0.012 | 0.002 | -0.007 | 0.003 | 0.002 | 0.001 | 0.002 | 0.001 |
| SC1a rate 10→40% | 0.009 | 0.001 | -0.005 | 0.002 | 0.047 | 0.041 | 0.002 | 0.000 |
| SC1b rate 10→70% | 0.008 | 0.001 | -0.005 | 0.003 | 0.128 | 0.128 | 0.002 | 0.001 |
| SC2 mechanism | 0.012 | 0.002 | -0.007 | 0.003 | 0.001 | -0.004 | 0.002 | 0.001 |
| SC5 block outage | 0.009 | 0.002 | -0.005 | 0.003 | 0.022 | 0.008 | 0.002 | 0.001 |
| NC3 label-free control | 0.013 | 0.002 | -0.006 | 0.005 | 0.001 | -0.004 | 0.002 | 0.001 |
| SW1 gap 0.1 | 0.091 | 0.003 | -0.044 | 0.084 | 0.001 | 0.072 | 0.121 | 0.119 |
| SW2 gap 0.2 | 0.208 | 0.003 | -0.033 | 0.198 | 0.000 | 0.183 | 0.255 | 0.253 |
| SC3 gap 0.3 | 0.278 | 0.002 | -0.012 | 0.269 | 0.000 | 0.243 | 0.325 | 0.321 |
| SW4 gap 0.4 | 0.312 | 0.001 | -0.003 | 0.309 | 0.000 | 0.284 | 0.354 | 0.351 |
| SP3 25% of variables | 0.196 | 0.004 | -0.036 | 0.190 | 0.001 | 0.177 | 0.226 | 0.226 |
| CV3 covariate-driven | 0.028 | 0.002 | -0.011 | 0.018 | 0.002 | 0.007 | 0.011 | 0.010 |
| SC4 gap 0.3, reversed | 0.278 | 0.002 | -0.011 | 0.269 | 0.000 | 0.782 | 0.325 | 0.323 |
