#!/usr/bin/env python3
"""Build manuscript/cover_letter.docx.  Facts about the study come from the result files; items only the submitting author can
state (names, affiliations, originality statement, suggested reviewers, conflicts) are left as explicit placeholders."""
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.manuscript.facts import resolve, static_facts
from src.manuscript.results_access import ResultsAccess
from src.utils import PKG_ROOT, load_config

import importlib.util                                                      # single source of truth for the title
_spec = importlib.util.spec_from_file_location("make_manuscript", Path(__file__).with_name("make_manuscript.py")); _mm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mm)
TITLE = _mm.TITLE

BODY = [
    "Dear Editor,",
    "We submit the manuscript \u201c" + TITLE + "\u201d for consideration in the Journal of King Saud University \u2013 Computer and Information Sciences.",
    "A hospital risk model learns from which tests were ordered, not only from what they showed. Some of that is medicine: a test is ordered because the clinician suspects the condition, and this holds at every hospital. "
    "Some of it is habit: a test is ordered because of local routine, and the habit changes from site to site. A model that leans on a habit fails when it is moved. The manuscript asks three plain questions. "
    "(1) Can a hospital be warned, before deployment and from labelled source data alone, that a model leans on ordering clues that may not travel? "
    "(2) Does training with masks that remove the link between a test being ordered and the outcome make the model more robust to that shift? "
    "(3) When several source hospitals are available, can they tell habit from medicine, so that only the habit is masked? Question 3 is addressed by a method we propose, consensus-presence masking (CPM), which keeps a clue that every source site agrees on and "
    "masks only the part of a clue that varies by site, using no data from the target hospital.",
    "The work is a five-stage, pre-registered study in which each stage was designed after the earlier results were known and was fixed in a dated amendment before it was run (the protocol has twenty-one dated amendments, one of them a descriptive post hoc note). "
    "The evidence is mixed and the manuscript reports it as such. In stage 1, none of three hypotheses was supported. In stage 2, the stress test (ARS) and the training augmentation (ABM) were pre-registered; on the nine held-out tasks of stage 3, ABM raised cross-site AUROC over MCAR-only masking under injected presence shift by <<@s3|H7|SC3|mean_delta|%+.3f>> (SC3) and <<@s3|H7|SC4|mean_delta|%+.3f>> (SC4). "
    "Two stage-2 hypotheses and the stage-3 calibration hypothesis (H8) were not supported; a repaired, validation-table version of the score was designed after seeing why, and was tested on the held-out tasks with a threshold fixed beforehand.",
    "In stage 4, CPM was tested on the same nine held-out tasks (five seeds) with three injected source sites. In the scenario with half stable and half site-specific presence gaps, CPM improved cross-site AUROC over ABM by <<@s4ci|H11|MS-ABM|mean_delta|ci_lo|ci_hi|%+.3f>> and over site-wise ABM by <<@s4ci|H11|MS-ABM-site|mean_delta|ci_lo|ci_hi|%+.3f>>, and matched an oracle that is told which variables are habits "
    "(<<@s4|heldout_scenario_means|MH3|auroc_cross|MS-CPM|%.3f>> against <<@s4|heldout_scenario_means|MH3|auroc_cross|MS-oracle|%.3f>>). Its gain over native handling in that scenario was <<@s4ci|H11|MS-native|mean_delta|ci_lo|ci_hi|%+.3f>>, so that pre-registered criterion (H11) was not supported. "
    "When every presence gap is stable, CPM cost AUROC relative to native handling (<<@s4ci|H12|MH1|mean_delta|ci_lo|ci_hi|%+.4f>>), so the second criterion (H12) was not supported either; the cost comes from the extra random drop and a variant without it removes most of it. "
    "A habit shared by every source site is invisible to the method, and the manuscript says so. On natural data CPM did not improve on native handling: <<@s4ci|H14|N3|cpm_minus_MS-native|mean_delta|ci_lo|ci_hi|%+.4f>> on twelve air-quality stations and <<@s4ci|H14|N2|cpm_minus_MS-native|mean_delta|ci_lo|ci_hi|%+.4f>> on four heart-disease sites (inconclusive). "
    "Because that evidence was thin, stage 5 added a larger natural test, <<N4_STAYS>> intensive-care stays in four unit types, with its hypotheses committed before the run. There the screen flagged <<@s4|H16|flagged_share_mean|pct>> of the variables, but CPM without random drops scored <<@s4ci|H16|cpm_pure_minus_native|mean_delta|ci_lo|ci_hi|%+.4f>> against native handling, lower in all four unit types, so two of the three stage-5 hypotheses were not supported; it was above site-wise ABM by <<@s4|H16|cpm_pure_minus_abm_site_pure|mean_delta|%+.4f>>. "
    "We therefore claim a tested method with a stated scope, not a general improvement, and we do not claim that it is the best available.",
    "On novelty, we did not find in title- and abstract-level searches an earlier method that screens for presence gaps that vary across source sites and masks only the excess; "
    "the nearest prior work is cited and discussed in the manuscript. Our searches did not cover full texts or patents, and the claim is limited accordingly.",
    "The study is designed to be reproducible: the protocol and its dated amendments (each with the time and the information state at which it was written), the code, a quick mode that runs the whole pipeline on a small subset on CPU only, every raw result, unit tests, "
    "and the scripts that generate each number, figure and table are to be deposited with the submission in a public repository (bit-exact agreement across machines is not claimed). One baseline defect found during stage 1 was repaired and all affected results were recomputed; the superseded rows are kept. "
    "The pre-registration is a dated, versioned file in the code repository, not an entry in an independent registry.",
    "Fit with the journal. The manuscript concerns the robustness of machine-learning models for tabular and clinical data, which falls within the journal\u2019s applied machine-learning and information-systems scope; "
    "we recognise that missing-data robustness for tabular clinical models is a less frequent topic in its recent issues, that the paper is still long for a journal of this kind (the full results of the earlier stages, the stage-1 study and the detailed limitations are in a separate supplementary document, which we can shorten further on request), and that its natural-shift evidence is limited to the public data sets named above.",
    "Disclosures. The study design, code, analysis and manuscript were produced by an AI research agent working autonomously under the submitting author\u2019s direction; the submitting author is responsible for "
    "verifying and endorsing the content. [Submitting author: confirm originality (not published or under consideration elsewhere), authorship, funding, conflicts of interest, ethics statement "
    "(the data are public and de-identified), the name and version of the AI tool in the form the journal requires, and any suggested or excluded reviewers before submission.]",
    "Sincerely,",
    "[Corresponding author name, affiliation and e-mail: to be completed by the submitting author]",
]

def main():
    cfg = load_config(None, "full"); facts = static_facts(cfg); access = ResultsAccess(cfg)
    d = Document(); st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
    for s in d.sections: s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.2)
    for p in BODY:
        para = d.add_paragraph(resolve(p, facts, access=access)); para.paragraph_format.space_after = Pt(8)
    out = PKG_ROOT / "manuscript" / "cover_letter.docx"; d.save(out); print("wrote", out)


if __name__ == "__main__":
    main()
