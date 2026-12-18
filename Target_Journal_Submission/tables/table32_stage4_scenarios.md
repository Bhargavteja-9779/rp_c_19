**Stage 4: mean cross-site AUROC by multi-site scenario and method (mean over tasks × 5 seeds; target = shifted site); in-site AUROC on pooled source test rows; 'CPM flags' is the mean share of variables that the habit screen flagged**

| Tasks | Scenario | native | MCAR | ABM | ABM-site | CPM | CPM-pure | ABM-site-pure | oracle | CPM in-site | Native in-site | CPM flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| held-out | MH0 no pattern | 0.8261 | 0.8287 | 0.8294 | 0.8291 | 0.8284 | 0.8269 | 0.8275 |  | 0.8284 | 0.8262 | 0.004 |
| held-out | MH1 stable only | 0.9908 | 0.9840 | 0.9619 | 0.9623 | 0.9818 | 0.9907 | 0.9582 | 0.9818 | 0.9816 | 0.9909 | 0.005 |
| held-out | MH2 habits only | 0.3679 | 0.4828 | 0.6749 | 0.6470 | 0.6470 | 0.7119 | 0.7119 | 0.6470 | 0.8701 | 0.9003 | 1.000 |
| held-out | MH3 half stable, half habit | 0.9384 | 0.9243 | 0.9109 | 0.9161 | 0.9483 | 0.9674 | 0.9079 | 0.9484 | 0.9663 | 0.9748 | 0.522 |
| held-out | MH4 shared habit (unidentifiable) | 0.1329 | 0.3526 | 0.5430 | 0.5423 | 0.3929 | 0.1342 | 0.5736 | 0.5423 | 0.9820 | 0.9911 | 0.003 |
| held-out | MH5 weak habits (0.15) | 0.9649 | 0.9566 | 0.9296 | 0.9322 | 0.9598 | 0.9692 | 0.9209 | 0.9601 | 0.9634 | 0.9714 | 0.510 |
| held-out | MH6 sparse: d/8 stable, d/8 habit | 0.8680 | 0.8720 | 0.8595 | 0.8605 | 0.8907 | 0.8961 | 0.8526 | 0.8905 | 0.8972 | 0.9030 | 0.151 |
| development | MH0 no pattern | 0.8281 | 0.8311 | 0.8331 | 0.8309 | 0.8301 | 0.8288 | 0.8311 |  | 0.8325 | 0.8302 | 0.005 |
| development | MH1 stable only | 0.9856 | 0.9701 | 0.9360 | 0.9329 | 0.9687 | 0.9830 | 0.9328 | 0.9688 | 0.9683 | 0.9841 | 0.002 |
| development | MH2 habits only | 0.4862 | 0.6310 | 0.7515 | 0.7474 | 0.7474 | 0.7588 | 0.7588 | 0.7474 | 0.8654 | 0.8877 | 1.000 |
| development | MH3 half stable, half habit | 0.9349 | 0.9062 | 0.8820 | 0.8848 | 0.9383 | 0.9576 | 0.8826 | 0.9391 | 0.9510 | 0.9659 | 0.515 |
| development | MH4 shared habit (unidentifiable) | 0.2031 | 0.4634 | 0.6698 | 0.6738 | 0.5015 | 0.2565 | 0.6821 | 0.6738 | 0.9671 | 0.9844 | 0.002 |
| development | MH5 weak habits (0.15) | 0.9534 | 0.9378 | 0.9015 | 0.9039 | 0.9429 | 0.9546 | 0.8933 | 0.9438 | 0.9468 | 0.9563 | 0.445 |
| development | MH6 sparse: d/8 stable, d/8 habit | 0.8751 | 0.8705 | 0.8534 | 0.8553 | 0.8852 | 0.8946 | 0.8522 | 0.8847 | 0.8926 | 0.9045 | 0.142 |
