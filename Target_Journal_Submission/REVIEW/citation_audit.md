# Citation audit

* references cited in the manuscript text: **51**; entries in `literature/references_verified.json`: **68**
* cited but not in the verified list: **0** 
* verified entries not cited (kept out of the reference list): **17** ['delong1988comparing', 'gorishniy2021revisiting', 'jarrett2022hyperimpute', 'lipton2018detecting', 'mitra2023structured', 'niculescu2005predicting', 'ouyang2021mmd', 'perezlebel2022bench', 'saerens2002adjusting', 'shwartz2022tabular', 'sperrin2020missing', 'stekhoven2012missforest', 'tranchellini2026sepsis', 'tsvetanova2025compat', 'twala2008good', 'vanbuuren2011mice', 'you2026conformal']
* problems: **0**


Verification method: every entry was resolved against a bibliographic registry (Crossref DOI lookup, arXiv API or OpenAlex; see `literature/`), never typed from memory; the stored title must equal the registry title.

| key | DOI / arXiv id | year | venue | title = registry | cited in |
|---|---|---|---|---|---|
| agniel2018biases | 10.1136/bmj.k1479 | 2018 | BMJ | yes | 01_introduction, 02_related_work, 06_discussion, S14_extended_discussion |
| benjamini1995controlling | 10.1111/j.2517-6161.1995.tb02031.x | 1995 | Journal of the Royal Statistical Society Series  | yes | 03_methods |
| bischl2021openml | 1708.03731v3 | 2017 |  | yes | 04_experimental_setup, S13_setup_details |
| che2018grud | 10.1038/s41598-018-24271-9 | 2018 | Scientific Reports | yes | 02_related_work, S15_limitations_full |
| chen2016xgboost | 10.1145/2939672.2939785 | 2016 | Proceedings of the 22nd ACM SIGKDD International | yes | 02_related_work, 03_methods |
| delord2026nested | 2609.02836 | 2026 |  | yes | 02_related_work |
| demsar2006statistical | no DOI (OpenAlex title+author match (sim>=0.99)) | 2006 | Journal of Machine Learning Research | yes | S11_statistics |
| detrano1989heart | 10.1016/0002-9149(89)90524-9 | 1989 | The American Journal of Cardiology | yes | 04_experimental_setup, 99_declarations |
| finlayson2021clinician | 10.1056/nejmc2104626 | 2021 | New England Journal of Medicine | yes | 02_related_work |
| friedman2001greedy | 10.1214/aos/1013203451 | 2001 | The Annals of Statistics | yes | 02_related_work |
| futoma2020myth | 10.1016/s2589-7500(20)30186-2 | 2020 | The Lancet Digital Health | yes | 02_related_work |
| gama2014survey | 10.1145/2523813 | 2014 | ACM Computing Surveys | yes | 02_related_work |
| gardner2023tableshift | 2312.07577v3 | 2023 |  | yes | 02_related_work |
| globerson2006nightmare | 10.1145/1143844.1143889 | 2006 | Proceedings of the 23rd international conference | yes | 02_related_work |
| goldberger2000physionet | 10.1161/01.cir.101.23.e215 | 2000 | Circulation | yes | 04_experimental_setup, 99_declarations, S16_stage5_icu |
| grinsztajn2022tree | 2207.08815v1 | 2022 |  | yes | 02_related_work |
| guo2017calibration | 1706.04599v2 | 2017 |  | yes | 04_experimental_setup, S13_setup_details |
| hollmann2025tabpfn | 10.1038/s41586-024-08328-6 | 2025 | Nature | yes | 03_methods, 07_limitations, S15_limitations_full |
| holm1979simple | no DOI (OpenAlex title+author match (sim>=0.99)) | 1979 | Scandinavian Journal of Statistics | yes | 03_methods, S11_statistics |
| ipsen2021notmiwae | 2006.12871v2 | 2020 |  | yes | 02_related_work, S15_limitations_full |
| jang2026masking | 10.1109/ACCESS.2026.3695538 | 2026 | IEEE Access | yes | 02_related_work, 06_discussion |
| jeanselme2025presence | 2508.05472v1 | 2025 |  | yes | 02_related_work, 06_discussion |
| josse2019consistency | 1902.06931v5 | 2019 |  | yes | 02_related_work |
| ke2017lightgbm | no DOI (OpenAlex title+author match (sim>=0.99)) | 2017 | neural information processing systems | yes | 02_related_work, 03_methods |
| lasko2023transport | 2311.04787v2 | 2023 |  | yes | 02_related_work, 06_discussion |
| lee2025mirrams | 2507.08280v2 | 2025 |  | yes | 01_introduction, 02_related_work, 06_discussion, 07_limitations, S15_limitations_full |
| lemorvan2020neumiss | 2007.01627v4 | 2020 |  | yes | 02_related_work |
| lemorvan2021good | 2106.00311v2 | 2021 |  | yes | 02_related_work |
| mattei2019miwae | 1812.02633v2 | 2018 |  | yes | 02_related_work, S15_limitations_full |
| morenotorres2012unifying | 10.1016/j.patcog.2011.06.019 | 2012 | Pattern Recognition | yes | 02_related_work |
| paszke2019pytorch | 1912.01703v1 | 2019 |  | yes | 04_experimental_setup, S13_setup_details |
| pedregosa2011sklearn | 1201.0490v4 | 2012 |  | yes | 04_experimental_setup, S13_setup_details |
| pike2026observation | 2610.42126 | 2026 |  | yes | 01_introduction, 02_related_work, 06_discussion, S14_extended_discussion |
| prokhorenkova2018catboost | 1706.09516v5 | 2017 |  | yes | 02_related_work, 03_methods |
| reyna2020sepsis | 10.22489/cinc.2019.412 | 2019 | Computing in Cardiology Conference (CinC) | yes | 01_introduction, 04_experimental_setup, 99_declarations |
| rockenschaub2024robust | 2406.16484 | 2024 |  | yes | 01_introduction, 02_related_work, 06_discussion, S15_limitations_full |
| rubachev2025tabred | 2406.19380v4 | 2024 |  | yes | 02_related_work |
| rubin1976inference | 10.1093/biomet/63.3.581 | 1976 | Biometrika | yes | 02_related_work |
| shimodaira2000improving | 10.1016/s0378-3758(00)00115-4 | 2000 | Journal of Statistical Planning and Inference | yes | 02_related_work |
| silva2012physionet | no DOI (OpenAlex record W1522684182 (volume 39, pages 245-248) and the dataset page of the challenge on PhysioNet) | 2012 | Computing in Cardiology | yes | 04_experimental_setup, 99_declarations, S16_stage5_icu |
| sisk2021informative | 10.1093/jamia/ocaa242 | 2020 | Journal of the American Medical Informatics Asso | yes | 01_introduction, 02_related_work, 06_discussion, S14_extended_discussion |
| srivastava2014dropout | no DOI (OpenAlex title+author match (sim>=0.99)) | 2014 | Journal of Machine Learning Research | yes | 02_related_work |
| stempfle2025avoid | 2505.03393 | 2025 |  | yes | 02_related_work, 06_discussion |
| stokes2025mnar | 2504.00322 | 2025 |  | yes | 02_related_work, 06_discussion, 07_limitations, S15_limitations_full |
| vanness2023missing | 10.1145/3580305.3599911 | 2023 | Proceedings of the 29th ACM SIGKDD Conference on | yes | 01_introduction, 02_related_work, 06_discussion, 07_limitations, S15_limitations_full |
| vanschoren2014openml | 10.1145/2641190.2641198 | 2014 | ACM SIGKDD Explorations Newsletter | yes | 04_experimental_setup, 99_declarations, S13_setup_details |
| virtanen2020scipy | 10.1038/s41592-019-0686-2 | 2020 | Nature Methods | yes | 04_experimental_setup, S13_setup_details |
| wilcoxon1945ranking | 10.2307/3001968 | 1945 | Biometrics Bulletin | yes | 03_methods, S11_statistics |
| wong2021external | 10.1001/jamainternmed.2021.2626 | 2021 | JAMA Internal Medicine | yes | 02_related_work |
| zhang2017beijing | 10.1098/rspa.2017.0457 | 2017 | Proceedings of the Royal Society A: Mathematical | yes | 04_experimental_setup, 99_declarations |
| zhou2023dams | 2211.02093v3 | 2022 |  | yes | 02_related_work, 03_methods, 06_discussion, 07_limitations, S15_limitations_full |
