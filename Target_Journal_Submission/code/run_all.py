#!/usr/bin/env python3
"""One-command reproduction of the whole study.

  python run_all.py --mode quick     # tiny pipeline verification (minutes), writes to results_quick/
  python run_all.py --mode full      # the complete experiment (hours on 4 CPU cores), writes results/ figures/ tables/

Stages (default: all, in order):  data  main  ablation  robustness  followup (stage 2, PREREGISTRATION A11)  sweep (A12)  shape (A13)  arsnull (stage 3, A14)  heldout (A15)  arsval (A16)  analysis  report (figures + tables)
Re-running resumes: finished (setting, seed, method) rows are skipped.
"""
import argparse, json, logging, os, platform, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.utils import load_config, out_dir, get_device, write_json

STAGES = ["data", "main", "ablation", "robustness", "followup", "sweep", "shape", "arsnull", "heldout", "arsval", "msdev", "msheldout", "analysis", "report"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["quick", "full"], default="quick")
    ap.add_argument("--stages", nargs="*", default=STAGES, choices=STAGES)
    ap.add_argument("--config", default=None)
    a = ap.parse_args()
    cfg = load_config(a.config, mode=a.mode)
    logdir = out_dir(cfg, "results") / "experiment_logs"; logdir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                        handlers=[logging.FileHandler(logdir / f"run_{a.mode}.log"), logging.StreamHandler()])
    log = logging.info
    env = {"python": platform.python_version(), "platform": platform.platform(), "cpu_count": os.cpu_count(),
           "device": get_device(), "mode": a.mode, "seeds": cfg["seeds"]}
    for pkg in ("numpy", "pandas", "scipy", "sklearn", "lightgbm", "xgboost", "catboost", "torch"):
        try: env[pkg] = __import__(pkg).__version__
        except Exception: env[pkg] = None
    write_json(env, logdir / f"environment_{a.mode}.json"); log(f"environment: {json.dumps(env)}")
    t0 = time.time()
    main_m, abl_m = cfg["methods"]["main"], cfg["methods"]["ablation"]
    if "data" in a.stages:
        from src.utils import data_root
        from src.data import tabular
        from src.data.sepsis import load_sepsis_site
        root = data_root(cfg)
        if not (root / "sepsis_raw" / "setA").exists():
            log("downloading datasets (scripts/download_data.py) ..."); os.system(f"{sys.executable} {Path(__file__).parent / 'scripts' / 'download_data.py'}")
        tabular.load_heart(root); tabular.load_air(root, cfg); tabular.select_openml_tasks(root, cfg)
        for s in "AB": load_sepsis_site(root, s, n_stays=cfg["data"].get("sepsis_n_stays"))
        log("data ready")
    if "main" in a.stages:
        from src.training.runner_sepsis import run_sepsis
        from src.training import runner_tabular as RT
        log("== N1 sepsis (main)");     run_sepsis(cfg, main_m, "main", log=log)
        log("== N2 heart (main)");      RT.run_heart(cfg, main_m, "main", log=log)
        log("== N3 air quality (main)"); RT.run_air(cfg, main_m, "main", log=log)
        log("== C controlled (main)");  RT.run_controlled(cfg, main_m, "main", log=log)
    if "ablation" in a.stages:
        from src.training.runner_sepsis import run_sepsis
        from src.training import runner_tabular as RT
        log("== N1 ablation"); run_sepsis(cfg, abl_m, "ablation", save_preds=False, log=log)
        log("== N2 ablation"); RT.run_heart(cfg, abl_m, "ablation", log=log)
        log("== C ablation");  RT.run_controlled(cfg, abl_m, "ablation", log=log)
    if "robustness" in a.stages:
        from src.training.robustness import run_robustness
        run_robustness(cfg, log=log)
    if "followup" in a.stages:
        from src.training.runner_sepsis import run_sepsis
        from src.training import runner_tabular as RT
        fm = cfg["methods"]["followup"]
        log("== stage 2 follow-up: N1");  run_sepsis(cfg, fm, "followup", save_preds=True, log=log, ars=True)
        log("== stage 2 follow-up: N2");  RT.run_heart(cfg, fm, "followup", log=log, ars=True)
        log("== stage 2 follow-up: N3");  RT.run_air(cfg, fm, "followup", log=log, ars=True)
        log("== stage 2 follow-up: C");   RT.run_controlled(cfg, fm, "followup", log=log, ars=True)
    if "sweep" in a.stages:
        import copy
        from src.training import runner_tabular as RT
        cfg_sw = copy.deepcopy(cfg); cfg_sw["controlled_scenarios"] = cfg["sweep"]["scenarios"]
        log("== stage 2 sweep (A12): strength of the informative-presence pattern, C series"); RT.run_controlled(cfg_sw, cfg["sweep"]["methods"], "sweep", log=log, ars=True)
    if "shape" in a.stages:
        import copy
        from src.training import runner_tabular as RT
        cfg_sh = copy.deepcopy(cfg); cfg_sh["controlled_scenarios"] = cfg["shape"]["scenarios"]
        log("== stage 2 shape (A13): non-uniform presence patterns and a negative control, C series"); RT.run_controlled(cfg_sh, cfg["shape"]["methods"], "shape", log=log, ars=True)
    if "arsnull" in a.stages:                    # stage 3 (A14): permutation-calibrated ARS; re-fit of GB-native on every development testbed
        import copy
        from src.training.runner_sepsis import run_sepsis
        from src.training import runner_tabular as RT
        s3 = cfg["stage3"]; R = s3["ars_null_R"]; nm = s3["null_methods"]
        cfg_all = copy.deepcopy(cfg); cfg_all["controlled_scenarios"] = {**cfg["controlled_scenarios"], **cfg["sweep"]["scenarios"], **cfg["shape"]["scenarios"]}
        log(f"== stage 3 ARS null (A14): R = {R}; N1");  run_sepsis(cfg, nm, "arsnull", save_preds=False, log=log, ars=True, ars_null=R, null_methods=tuple(nm))
        log("== stage 3 ARS null: N2");  RT.run_heart(cfg, nm, "arsnull", log=log, ars=True, ars_null=R)
        log("== stage 3 ARS null: N3");  RT.run_air(cfg, nm, "arsnull", log=log, ars=True, ars_null=R)
        log("== stage 3 ARS null: C, thirteen scenarios"); RT.run_controlled(cfg_all, nm, "arsnull", log=log, ars=True, ars_null=R)
    if "heldout" in a.stages:                    # stage 3 (A15): held-out replication on the nine eligible OpenML tasks never fitted before
        import copy
        from src.training import runner_tabular as RT
        s3 = cfg["stage3"]
        cfg_all = copy.deepcopy(cfg); cfg_all["controlled_scenarios"] = {**cfg["controlled_scenarios"], **cfg["sweep"]["scenarios"], **cfg["shape"]["scenarios"]}
        log("== stage 3 held-out replication (A15): C series, held-out datasets, thirteen scenarios")
        RT.run_controlled(cfg_all, s3["heldout_methods"], "heldout", log=log, ars=True, ars_null=s3["ars_null_R"], datasets="heldout")
    if "arsval" in a.stages:                     # stage 3 (A16, post hoc): ARS_rev and ARS^val; GB-native re-fit on the development and held-out tasks
        import copy
        from src.training.runner_sepsis import run_sepsis
        from src.training import runner_tabular as RT
        s3 = cfg["stage3"]; nm = s3["null_methods"]
        cfg_all = copy.deepcopy(cfg); cfg_all["controlled_scenarios"] = {**cfg["controlled_scenarios"], **cfg["sweep"]["scenarios"], **cfg["shape"]["scenarios"]}
        log("== stage 3 ARS variants (A16): N1");  run_sepsis(cfg, nm, "arsval", save_preds=False, log=log, ars=True, null_methods=tuple(nm), ars_variants=True)
        log("== stage 3 ARS variants: N2");  RT.run_heart(cfg, nm, "arsval", log=log, ars=True, ars_variants=True)
        log("== stage 3 ARS variants: N3");  RT.run_air(cfg, nm, "arsval", log=log, ars=True, ars_variants=True)
        log("== stage 3 ARS variants: C development, thirteen scenarios"); RT.run_controlled(cfg_all, nm, "arsval", log=log, ars=True, ars_variants=True)
        log("== stage 3 ARS variants: C held-out, thirteen scenarios");   RT.run_controlled(cfg_all, nm, "heldout_arsval", log=log, ars=True, ars_variants=True, datasets="heldout")
    if "msdev" in a.stages:                      # stage 4 (A17): multi-site series on the development tasks and the natural leave-one-site-out testbeds
        from src.training import multisite as MS
        s4 = cfg["stage4"]
        log("== stage 4 (A17): injected multi-site series, development tasks"); MS.run_injected(cfg, s4["methods"], "dev", "dev", log=log)
        log("== stage 4 (A17): natural multi-site (N2, N3), leave-one-site-out");  MS.run_natural(cfg, s4["natural_methods"], log=log)
    if "msheldout" in a.stages:                  # stage 4 (A17): confirmatory run on the nine held-out tasks; start only after the method is frozen
        from src.training import multisite as MS
        log("== stage 4 (A17): injected multi-site series, held-out tasks"); MS.run_injected(cfg, cfg["stage4"]["methods"], "heldout", "heldout", log=log)
    if "analysis" in a.stages:
        from src.statistics.analysis import run_analysis
        run_analysis(cfg, log=log)
    if "report" in a.stages:
        from src.visualization.figures import make_all_figures
        from src.visualization.tables import make_all_tables
        make_all_tables(cfg, log=log); make_all_figures(cfg, log=log)
    log(f"finished stages {a.stages} in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
