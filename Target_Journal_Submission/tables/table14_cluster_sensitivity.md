**Cluster-level sensitivity analysis (post hoc): the resampling unit is the source site (N2), the source station (N3) or the dataset (C) instead of the individual pair or dataset × scenario unit**

| Testbed (clusters) | Baseline | Mean Δ (GB-MRM − baseline) | 95% cluster-bootstrap CI | Clusters favouring GB-MRM | Holm p (Wilcoxon on cluster means) |
|---|---|---|---|---|---|
| N2 heart (4 source sites) | LR-imp | 0.0266 | [-0.0189, +0.0761] | 3/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | MLP-imp | 0.1375 | [+0.0328, +0.2422] | 4/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | XGB-native | 0.0215 | [-0.0451, +0.1143] | 2/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | CatBoost-native | -0.0264 | [-0.0438, -0.0052] | 1/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-native | 0.0180 | [-0.0283, +0.0822] | 2/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-presence | 0.0075 | [-0.0358, +0.0602] | 2/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-impute | -0.0172 | [-0.0631, +0.0372] | 1/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-MCAR | -0.0233 | [-0.0534, +0.0003] | 1/4 | n/a (<8 clusters) |
| N2 heart (4 source sites) | GB-IW | 0.0032 | [-0.0304, +0.0564] | 1/4 | n/a (<8 clusters) |
| N3 air (12 source stations) | LR-imp | 0.0154 | [+0.0127, +0.0180] | 12/12 | 0.004 |
| N3 air (12 source stations) | MLP-imp | 0.0068 | [+0.0040, +0.0109] | 12/12 | 0.004 |
| N3 air (12 source stations) | XGB-native | -0.0005 | [-0.0010, -0.0000] | 5/12 | 0.518 |
| N3 air (12 source stations) | CatBoost-native | -0.0017 | [-0.0024, -0.0010] | 2/12 | 0.015 |
| N3 air (12 source stations) | GB-native | -0.0006 | [-0.0008, -0.0004] | 1/12 | 0.007 |
| N3 air (12 source stations) | GB-presence | -0.0005 | [-0.0007, -0.0002] | 3/12 | 0.105 |
| N3 air (12 source stations) | GB-impute | -0.0002 | [-0.0005, +0.0001] | 5/12 | 1.000 |
| N3 air (12 source stations) | GB-MCAR | 0.0002 | [-0.0004, +0.0007] | 8/12 | 1.000 |
| N3 air (12 source stations) | GB-IW | -0.0000 | [-0.0003, +0.0003] | 6/12 | 1.000 |
| C injected (12 datasets) | LR-imp | 0.1360 | [+0.1042, +0.1648] | 12/12 | 0.004 |
| C injected (12 datasets) | MLP-imp | 0.1273 | [+0.0940, +0.1600] | 12/12 | 0.004 |
| C injected (12 datasets) | XGB-native | 0.0505 | [+0.0364, +0.0655] | 12/12 | 0.004 |
| C injected (12 datasets) | CatBoost-native | 0.0574 | [+0.0366, +0.0778] | 11/12 | 0.004 |
| C injected (12 datasets) | GB-native | 0.0484 | [+0.0361, +0.0599] | 12/12 | 0.004 |
| C injected (12 datasets) | GB-presence | 0.0876 | [+0.0619, +0.1118] | 11/12 | 0.004 |
| C injected (12 datasets) | GB-impute | 0.0107 | [-0.0001, +0.0213] | 8/12 | 0.185 |
| C injected (12 datasets) | GB-MCAR | -0.0039 | [-0.0078, +0.0003] | 3/12 | 0.185 |
| C injected (12 datasets) | GB-IW | 0.0500 | [+0.0375, +0.0616] | 12/12 | 0.004 |
