**Ablations of the MRM design (mean cross-site AUROC over units; Holm-adjusted Wilcoxon p versus full GB-MRM; N1 has two units so no test is reported)**

| Testbed | Variant | Mean cross AUROC | Δ vs full GB-MRM | Holm p (paired) |
|---|---|---|---|---|
| N1 | GB-native | 0.7648 | +0.0056 |  |
| N1 | MRM-featlevel | 0.7635 | +0.0042 |  |
| N1 | MRM-presence | 0.7624 | +0.0031 |  |
| N1 | MRM-K1 | 0.7621 | +0.0029 |  |
| N1 | GB-MCAR | 0.7617 | +0.0024 |  |
| N1 | MRM-noMNAR | 0.7612 | +0.0020 |  |
| N1 | MRM-noMAR | 0.7610 | +0.0017 |  |
| N1 | MRM-noBlock | 0.7609 | +0.0017 |  |
| N1 | MRM-dup | 0.7607 | +0.0014 |  |
| N1 | MRM-rho75 | 0.7604 | +0.0011 |  |
| N1 | MRM-K6 | 0.7603 | +0.0010 |  |
| N1 | GB-MRM | 0.7593 | +0.0000 |  |
| N1 | MRM-wAug0.5 | 0.7575 | -0.0017 |  |
| N1 | MRM-rho25 | 0.7573 | -0.0019 |  |
| N1 | MRM-strat | 0.7566 | -0.0027 |  |
| N2 | GB-MCAR | 0.7427 | +0.0233 | 0.552 |
| N2 | MRM-rho25 | 0.7358 | +0.0163 | 0.627 |
| N2 | MRM-noMNAR | 0.7313 | +0.0119 | 1.000 |
| N2 | MRM-noBlock | 0.7276 | +0.0081 | 1.000 |
| N2 | MRM-K6 | 0.7274 | +0.0080 | 1.000 |
| N2 | MRM-dup | 0.7212 | +0.0018 | 1.000 |
| N2 | MRM-wAug0.5 | 0.7212 | +0.0017 | 1.000 |
| N2 | GB-MRM | 0.7194 | +0.0000 |  |
| N2 | MRM-K1 | 0.7188 | -0.0007 | 1.000 |
| N2 | MRM-featlevel | 0.7182 | -0.0013 | 1.000 |
| N2 | MRM-strat | 0.7162 | -0.0033 | 1.000 |
| N2 | MRM-noMAR | 0.7114 | -0.0080 | 1.000 |
| N2 | MRM-presence | 0.7078 | -0.0116 | 1.000 |
| N2 | GB-native | 0.7014 | -0.0180 | 1.000 |
| N2 | MRM-rho75 | 0.7007 | -0.0188 | 0.007 |
| C | MRM-K6 | 0.7665 | +0.0112 | <0.001 |
| C | MRM-rho75 | 0.7650 | +0.0098 | <0.001 |
| C | MRM-noBlock | 0.7603 | +0.0050 | 0.016 |
| C | GB-MCAR | 0.7592 | +0.0039 | 0.119 |
| C | GB-MRM | 0.7552 | +0.0000 |  |
| C | MRM-noMNAR | 0.7536 | -0.0016 | 1.000 |
| C | MRM-wAug0.5 | 0.7525 | -0.0027 | 0.665 |
| C | MRM-featlevel | 0.7517 | -0.0035 | 1.000 |
| C | MRM-noMAR | 0.7500 | -0.0053 | 0.065 |
| C | MRM-strat | 0.7488 | -0.0065 | 0.170 |
| C | MRM-rho25 | 0.7343 | -0.0209 | <0.001 |
| C | MRM-K1 | 0.7287 | -0.0266 | <0.001 |
| C | MRM-presence | 0.7124 | -0.0429 | <0.001 |
| C | MRM-dup | 0.7100 | -0.0453 | <0.001 |
| C | GB-native | 0.7068 | -0.0484 | <0.001 |
