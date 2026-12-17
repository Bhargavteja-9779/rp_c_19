**N1: realised cross-site AUROC loss (in-site minus cross-site) and the part that a rate-matched mask transplant (MTRS) reproduces**

| Direction | Method | Realised AUROC loss | MTRS (rate component) | MTRS / loss |
|---|---|---|---|---|
| A→B | GB-IW | 0.0384 | 0.0177 | 46% |
| A→B | GB-MCAR | 0.0440 | 0.0073 | 17% |
| A→B | GB-MRM | 0.0443 | 0.0080 | 18% |
| A→B | GB-native | 0.0340 | 0.0108 | 32% |
| A→B | GB-presence | 0.0354 | 0.0234 | 66% |
| B→A | GB-IW | 0.0836 | 0.0062 | 7% |
| B→A | GB-MCAR | 0.0861 | 0.0030 | 4% |
| B→A | GB-MRM | 0.0889 | 0.0034 | 4% |
| B→A | GB-native | 0.0857 | 0.0035 | 4% |
| B→A | GB-presence | 0.0935 | 0.0038 | 4% |
