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

TITLE = ("Does randomising the missingness mechanism during training protect tree-ensemble risk models against measurement-pattern shift? "
         "A pre-registered evaluation on natural and injected shift")

BODY = [
    "Dear Editor,",
    "We submit the manuscript \u201c" + TITLE + "\u201d for consideration in the Journal of King Saud University \u2013 Computer and Information Sciences.",
    "Risk models trained at one institution are deployed at another, where the measurement process (which variables are recorded, and how often) differs. "
    "We pre-registered two proposals for tree-ensemble models, mechanism-randomised masking and a label-free mask-transplant stress test, and evaluated them on two natural "
    "between-site shifts (PhysioNet/CinC 2019 sepsis; four heart-disease sites), a low-shift control (twelve air-quality stations) and twelve public tasks with seven injected scenarios, "
    "against nine baselines, with five seeds and paired, multiplicity-corrected tests.",
    "The principal finding is negative and we report it as such: none of the three pre-registered hypotheses was supported. On the natural shifts the proposed recipe did not beat standard "
    "tree baselines (sepsis cross-site AUROC <<@n1|A->B|GB-MRM|auroc_cross|%.3f>> and <<@n1|B->A|GB-MRM|auroc_cross|%.3f>> versus <<@n1|A->B|GB-native|auroc_cross|%.3f>> and <<@n1|B->A|GB-native|auroc_cross|%.3f>> for native handling); "
    "under injected shift it improved on native handling (<<@met|C|GB-MRM|auroc_cross_mean|%.3f>> versus <<@met|C|GB-native|auroc_cross_mean|%.3f>>) but not on the simpler MCAR-only masking "
    "(<<@met|C|GB-MCAR|auroc_cross_mean|%.3f>>). Ablations, including a data-volume control, attribute the gain to how much is masked rather than to which mechanism, and the stress test is accurate for rate shifts "
    "but blind to shifts in the association between measurement and outcome. These results suggest that mechanism-diverse masking should be tested locally rather than adopted in the expectation of better transfer.",
    "The study is designed to be reproducible (seeds, versions and logs are fixed and released, although bit-exact agreement across machines is not claimed): the protocol and its ten dated amendments, the code, a quick mode that runs the whole pipeline on a small subset on CPU only, every raw result and the scripts that generate each number, "
    "figure and table of the manuscript are released with the submission. One baseline defect found during the study was repaired and all affected results were recomputed; the superseded rows are kept.",
    "Disclosures. The study design, code, analysis and manuscript were produced by an AI research agent working autonomously under the submitting author\u2019s direction; the submitting author is responsible for "
    "verifying and endorsing the content. [Submitting author: confirm originality (not published or under consideration elsewhere), authorship, funding, conflicts of interest, ethics statement "
    "(the data are public and de-identified) and any suggested or excluded reviewers before submission.]",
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
