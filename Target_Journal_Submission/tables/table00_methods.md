**Compared methods**

| Method | Description | Uses target data? | Uses target labels? |
|---|---|---|---|
| LR-imp | Logistic regression, median-imputed values + presence block | no | no |
| MLP-imp | 2 x 128 ReLU MLP, same inputs, early stopping on source validation | no | no |
| XGB-native | XGBoost, native missing-value routing, value block only | no | no |
| CatBoost-native | CatBoost, missing values as minimum, value block only | no | no |
| GB-native | LightGBM, native missing-value routing, value block only (reference baseline) | no | no |
| GB-presence | GB-native + presence block (indicators / time-since / counts) | no | no |
| GB-impute | LightGBM on median-imputed values (no indicators) | no | no |
| GB-MCAR | GB-native trained on original + K = 3 MCAR-masked copies (rate ~ U(0, 0.5)) | no | no |
| GB-IW | GB-native with importance weights on missingness patterns from a source-vs-target domain classifier | yes: unlabelled target presence features | no |
| GB-MRM (proposed) | GB-native trained on original + K = 3 copies masked by a randomly drawn mechanism (MCAR / MAR / MNAR-self / block), events masked before feature rebuild | no | no |
