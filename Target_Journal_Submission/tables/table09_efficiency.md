**Computational cost on N1 (4 CPU cores, no GPU; mean over seeds and directions)**

| Method | Training rows (mean) | Fit time (s) | Latency (ms / 1,000 rows) | Trees | Parameters |
|---|---|---|---|---|---|
| LR-imp | 193,798 | 3.3 | 2.17 |  | 181 |
| MLP-imp | 193,798 | 10.3 | 2.38 |  | 39,809 |
| XGB-native | 193,798 | 2.7 | 0.61 | 92 |  |
| CatBoost-native | 193,798 | 6.0 | 0.38 | 264 |  |
| GB-native | 193,798 | 1.5 | 1.82 | 68 |  |
| GB-presence | 193,798 | 2.7 | 3.16 | 99 |  |
| GB-impute | 193,798 | 2.1 | 3.22 | 119 |  |
| GB-MCAR | 775,002 | 10.8 | 3.20 | 124 |  |
| GB-IW | 193,798 | 4.5 | 3.55 | 123 |  |
| GB-MRM | 775,198 | 14.7 | 3.09 | 123 |  |
