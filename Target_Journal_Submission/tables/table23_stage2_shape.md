**Stage 2 (A13): non-uniform presence patterns and a label-free negative control (test mechanism MCAR 25%); mean cross-site AUROC over 12 datasets × 5 seeds; the interval resamples datasets and refers to ABM − MCAR. SC0 and SC3 are shown for reference**

| Scenario | Class gap | GB-native | GB-MCAR | GB-ABM | ABM − MCAR | 95% CI | ABM − native | ARS (native) | Loss (native) | ARS (ABM) |
|---|---|---|---|---|---|---|---|---|---|---|
| SC0 none (g = 0) | 0.023 | 0.8244 | 0.8257 | 0.8282 | +0.0025 | [-0.0018, +0.0080] | +0.0038 | 0.012 | 0.001 | 0.003 |
| NC3 label-free control | 0.022 | 0.8250 | 0.8276 | 0.8300 | +0.0024 | [-0.0003, +0.0054] | +0.0050 | 0.013 | -0.004 | 0.004 |
| CV3 covariate-driven | 0.080 | 0.8264 | 0.8297 | 0.8358 | +0.0061 | [+0.0009, +0.0118] | +0.0093 | 0.028 | 0.007 | 0.000 |
| SP3 25% of variables | 0.100 | 0.7617 | 0.8057 | 0.8262 | +0.0205 | [+0.0109, +0.0294] | +0.0645 | 0.196 | 0.177 | 0.065 |
| SC3 uniform (g = 0.3) | 0.299 | 0.7397 | 0.7898 | 0.8197 | +0.0299 | [+0.0188, +0.0407] | +0.0801 | 0.278 | 0.243 | 0.126 |
