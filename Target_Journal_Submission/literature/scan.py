import requests, json, sys, time
Q = {
 "C1 test-time missingness mechanism shift (tabular)": 'missing values distribution shift between training and deployment missingness mechanism supervised learning tabular',
 "C2 out-of-time validation/model selection tabular": 'temporal distribution shift tabular classification model selection validation out-of-time gradient boosting',
 "C3 cross-dataset NIDS generalization": 'cross-dataset generalization network intrusion detection machine learning NetFlow domain shift',
 "C4 explanation stability retraining": 'stability of feature attributions SHAP across retraining random seeds model multiplicity tabular',
 "C5 conformal / selective prediction under shift security": 'selective classification abstention conformal prediction distribution shift intrusion detection alerts',
 "C6 HAR cross-dataset subject-independent": 'human activity recognition cross-dataset generalization subject-independent wearable sensors leakage',
 "C7 forecasting foundation models vs local": 'time series foundation models zero-shot forecasting versus statistical baselines benchmark calibration prediction intervals',
 "C8 cost-aware cascade tabular inference": 'cascade early exit tabular classification inference cost gradient boosting lightweight model deferral',
 "C9 label noise tabular GBDT": 'label noise robustness gradient boosted trees tabular benchmark',
 "C10 phishing temporal drift evaluation": 'phishing url detection temporal drift concept drift evaluation leakage dataset',
 "C11 near-duplicate leakage in benchmarks": 'duplicate samples data leakage inflated performance benchmark dataset intrusion detection',
 "C12 TabPFN under shift/missing/noise": 'TabPFN robustness distribution shift missing values label noise tabular foundation model',
 "C13 tree-ensemble compression/distillation edge": 'tree ensemble compression pruning distillation resource constrained devices lookup table inference',
 "C14 calibration under drift tabular": 'probability calibration under dataset shift tabular classifiers recalibration temporal drift',
 "C15 prequential drift adaptation retraining policy": 'when to retrain machine learning model drift detection retraining policy cost evaluation streaming tabular',
 "C16 feature-drift robust feature selection": 'feature selection robust to covariate shift tabular stable features invariant across time',
}
out = {}
for name, q in Q.items():
    r = requests.get("https://api.openalex.org/works", params={"search": q, "filter": "from_publication_date:2021-01-01,type:article|preprint", "per-page": 8, "select": "title,publication_year,cited_by_count,doi,primary_location"}, timeout=60)
    if r.status_code != 200:
        print(name, "ERR", r.status_code); continue
    j = r.json(); out[name] = j
    print(f"\n### {name}  (hits since 2021: {j['meta']['count']})")
    for w in j["results"][:6]:
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name")
        print(f"  {w['publication_year']} | cit {w['cited_by_count']:>4} | {w['title'][:105]} | {str(src)[:30]}")
    time.sleep(0.3)
json.dump(out, open("scan_raw.json", "w"))
