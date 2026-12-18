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
    "Risk models trained at one institution are deployed at another, where the measurement process (which variables are recorded, and how often) differs. Tree ensembles with native missing-value handling can use "
    "the presence of a measurement as a signal, which fails when its association with the outcome changes. The manuscript reports a three-stage, pre-registered study of this problem. In stage 1 we tested two proposals made "
    "in advance (mechanism-randomised masking and a label-free mask-transplant stress test); none of the three pre-registered hypotheses was supported, and the stress test was blind to association shifts. "
    "Stage 2, designed after those results were known and pre-registered before it was run, adds an association-removal stress test (ARS), which needs only labelled source data, and association-breaking masking (ABM), "
    "a training augmentation that equalises per-class observation rates in every masked copy. Stage 3 asks whether these findings hold on nine held-out public tasks that were never fitted during development, and whether the floor of the stress test, which stage 2 had exposed, can be removed.",
    "The evidence is mixed and the manuscript says so. Under injected informative-presence shift, ABM improved cross-site AUROC over MCAR-only masking by <<@s3|H7|SC3|mean_delta|%+.3f>> (SC3) and <<@s3|H7|SC4|mean_delta|%+.3f>> (SC4) "
    "on the nine held-out tasks (all nine tasks for each scenario; <<@s2|H5|SC3|mean_delta|%+.3f>> and <<@s2|H5|SC4|mean_delta|%+.3f>> on the twelve development tasks), and the gain grew with the strength of the pattern; it held, at smaller sizes, when the pattern covered a quarter of the variables or depended on covariates, and vanished in a label-free negative control. "
    "Two stage-2 hypotheses (the diagnostic criterion of the stress test and the cost of ABM off association shift) and one stage-3 hypothesis were not supported: a permutation-calibrated version of ARS flagged <<@s3ci|H8|fpr|rate|ci_lo|ci_hi|%.2f>> of association-free held-out fits, against a criterion of at most 0.15 (its detection accuracy was high). "
    "Post hoc, and without a direct test, we attribute this to the stress test\u2019s floor (a chance presence\u2013label association in the training sample that the fitted model leans on), and repaired the score with the validation table\u2019s own class rates (ARS^val), and tested the repaired score on the held-out tasks with a threshold fixed beforehand: it flagged none of <<@s3|H10|flag_rule|ars_val|n_absent|%d>> association-free units and <<@s3|H10|flag_rule|ars_val|power|%.2f>> of the units with an injected association. "
    "That test is easy (the smallest injected gap is 0.1) and the covariate-driven pattern is missed; the manuscript states both. "
    "On natural shift (two hospital systems for sepsis prediction, four heart-disease sites, twelve air-quality stations) ABM did not improve on native handling (sepsis AUROC <<@s2n1|A->B|GB-ABM|auroc_cross|%.3f>> and <<@s2n1|B->A|GB-ABM|auroc_cross|%.3f>> "
    "versus <<@s2n1|A->B|GB-native|auroc_cross|%.3f>> and <<@s2n1|B->A|GB-native|auroc_cross|%.3f>>). We do not claim a general improvement: ARS and ABM address association shift, and in the natural data we could examine "
    "such associations were weak.",
    "The study is designed to be reproducible: the protocol and its sixteen dated amendments (each with the time and information state at which it was written), the code, a quick mode that runs the whole pipeline on a small subset on CPU only, every raw result, a determinism check showing that the "
    "stage-2 and stage-3 re-fits reproduce the earlier numbers exactly, and the scripts that generate each number, figure and table are to be deposited with the submission in a public repository (bit-exact agreement across machines is not claimed). One baseline defect found "
    "during stage 1 was repaired and all affected results were recomputed; the superseded rows are kept. The pre-registration is a dated, versioned file in the code repository, not an entry in an independent registry.",
    "Fit with the journal. The manuscript concerns the robustness of machine-learning models for tabular and clinical data, which falls within the journal\u2019s applied machine-learning and information-systems scope; "
    "we recognise that missing-data robustness for tabular clinical models is a less frequent topic in its recent issues, that the paper is long, and that the natural-shift evidence of the study is limited to the public data sets named above.",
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
