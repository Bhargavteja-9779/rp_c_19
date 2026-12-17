import sys; sys.path.insert(0, ".")
from src.utils import load_config
from src.training.runner_sepsis import run_sepsis
cfg = load_config(mode="quick")
cfg["paths"]["out_root"] = "/tmp/claude-0/s/534137621964/scratchpad/quickN1"
print(run_sepsis(cfg, cfg["methods"]["main"], tag="quick"))
