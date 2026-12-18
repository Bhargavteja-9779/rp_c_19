**Stage 3 (exploratory): diagnose-then-treat, use GB-ABM only when the gate exceeds 0.02; mean cross-site AUROC over units**

| Gate | Testbed | Units | Share ABM | Always native | Always ABM | Policy | Best of the two |
|---|---|---|---|---|---|---|---|
| max(MTRS, ARS excess) | development N1 | 2 | 0.00 | 0.7648 | 0.7630 | 0.7648 | 0.7653 |
| max(MTRS, ARS excess) | development N2 | 12 | 1.00 | 0.7014 | 0.7365 | 0.7365 | 0.7505 |
| max(MTRS, ARS excess) | development N3 | 132 | 0.00 | 0.8972 | 0.8960 | 0.8972 | 0.8973 |
| max(MTRS, ARS excess) | development C | 156 | 0.76 | 0.7425 | 0.8094 | 0.8086 | 0.8101 |
| max(MTRS, ARS excess) | held-out C | 117 | 0.65 | 0.7212 | 0.7942 | 0.7939 | 0.7943 |
| max(MTRS, ARS^val) | development N1 | 2 | 0.00 | 0.7648 | 0.7630 | 0.7648 | 0.7653 |
| max(MTRS, ARS^val) | development N2 | 12 | 1.00 | 0.7014 | 0.7365 | 0.7365 | 0.7505 |
| max(MTRS, ARS^val) | development N3 | 132 | 0.00 | 0.8972 | 0.8960 | 0.8972 | 0.8973 |
| max(MTRS, ARS^val) | development C | 156 | 0.69 | 0.7425 | 0.8094 | 0.8081 | 0.8101 |
| max(MTRS, ARS^val) | held-out C | 117 | 0.65 | 0.7212 | 0.7942 | 0.7939 | 0.7943 |
