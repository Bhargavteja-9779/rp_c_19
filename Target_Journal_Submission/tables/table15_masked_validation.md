**Post hoc (A10): early stopping on a masked validation set (unmasked rows plus three masked copies) for the i.i.d. tabular testbeds; paired differences to the same recipe with unmasked early stopping, unadjusted Wilcoxon p**

| Testbed | Variant | Early stopping on | Mean cross AUROC | Mean in-site AUROC | Δ vs same recipe, unmasked validation | Wilcoxon p (unadjusted) |
|---|---|---|---|---|---|---|
| N2 heart (12 pairs) | GB-native | unmasked validation | 0.7014 | 0.7574 |  |  |
| N2 heart (12 pairs) | GB-MCAR | unmasked validation | 0.7427 | 0.7421 |  |  |
| N2 heart (12 pairs) | MCAR-mval | masked validation | 0.7441 | 0.7212 | +0.0014 | 0.677 |
| N2 heart (12 pairs) | GB-MRM | unmasked validation | 0.7194 | 0.7094 |  |  |
| N2 heart (12 pairs) | MRM-mval | masked validation | 0.7313 | 0.7402 | +0.0118 | 0.110 |
| C injected (84 units) | GB-native | unmasked validation | 0.7068 | 0.8782 |  |  |
| C injected (84 units) | GB-MCAR | unmasked validation | 0.7592 | 0.8752 |  |  |
| C injected (84 units) | MCAR-mval | masked validation | 0.7620 | 0.8766 | +0.0028 | <0.001 |
| C injected (84 units) | GB-MRM | unmasked validation | 0.7552 | 0.8756 |  |  |
| C injected (84 units) | MRM-mval | masked validation | 0.7585 | 0.8759 | +0.0032 | <0.001 |
