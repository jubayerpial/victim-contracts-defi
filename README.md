# Victim Contracts Mislead Exploit Detection in Decentralized Finance

Code for the paper **"Victim Contracts Mislead Exploit Detection in Decentralized Finance"** by Al Jubayer Pial and Md Arif Hassan (University of Technology Sydney), submitted to *Empirical Software Engineering*.

The data, scores, expert annotations and the fine-tuned adapter are archived on Zenodo: **https://doi.org/10.5281/zenodo.25718085**

## What the study does

Detectors for smart contract vulnerabilities are often evaluated on real DeFi exploits whose labels come from replaying the attack transactions. We measure how often those labels mark the contract that actually holds the flaw, and compare static analysis, learned screening, zero-shot and fine-tuned language models and an exploit-generating fuzzer under one leakage-free protocol:

- 681 replay-confirmed incidents, 1,029 exploited and 7,787 era-matched clean contracts on eight EVM chains
- near-copies removed, a time split (train to Dec 2024, validation Jan–Jun 2025, test from Jul 2025), and controls for contract type, size and compiler
- two rounds of expert audit (365 contracts), the second testing pre-registered claims
- the whole pipeline frozen and fingerprinted on 23 December 2026, before the final analyses

## Repository layout

```
notebooks/   every step of the pipeline, in order (outputs removed)
docs/DATA.md what each released data file contains
CITATION.cff how to cite this work
LICENSE      MIT (code); the data on Zenodo is CC BY 4.0
```

All notebooks run on free Google Colab or Kaggle notebooks and read and write a Drive folder `MyDrive/rebuild/`. Keys (Etherscan, Alchemy, NodeReal) are read from notebook secrets and never stored.

## Reproducing the results

1. Download the data release from Zenodo and unzip it into `MyDrive/rebuild/`.
2. Run `redownload_sources_00.ipynb` to download the verified source code again (see below).
3. To reproduce the tables and figures from the frozen scores, run `final_tables_23a.ipynb` and `final_figures_24a.ipynb` (CPU, about 30 minutes).
4. To rebuild everything from scratch, run the steps in order. Kaggle notebooks (names containing `kaggle`) need a T4 GPU (LLM steps) or a CPU session with 4 workers (fuzzing).

| Steps | What they do | Platform |
| --- | --- | --- |
| 01–09 | Collect incidents (DeFiHackLabs, EVM Hack Registry, TxBench), replay attacks, label exploited contracts and functions, sample clean contracts, remove copies, split by time, build `dataset_v1` | Colab CPU |
| 10a–10b | Build the code corpus; shortcut baselines (metadata, TF-IDF code words) | Colab CPU |
| 11 | Slither 0.11.6 on every contract | Colab CPU |
| 12a–12d | Split contracts into functions, embed them (Qwen3-Embedding-0.6B), retrieval and screening models, localization | Colab T4 / CPU |
| 13a–13c | Zero-shot language model (Qwen2.5-Coder-7B-Instruct, 4-bit) | Kaggle T4 |
| 14a–15c | Novelty of test exploits; training-period prompts; fusion | Colab / Kaggle |
| 16a–16c | QLoRA fine-tuning and evaluation | Kaggle T4 |
| 17a–18b, `triage_18c.py` | ItyFuzz pilot and frozen test run; fixed triage rules | Kaggle CPU |
| 19a | Freeze: SHA-256 fingerprints of data, scores, prompts, adapter and settings | Colab CPU |
| 20a–22d | Reviewer effort, figures, code families, expert label audit and pre-registered confirmation | Colab CPU |
| 23a–24b | Final tables (2,000 incident resamples), final figures, checks | Colab CPU |

Files in run order (each name ends with its step number):

1. `redownload_sources_00.ipynb`
2. `clean_and_recover_targets_04.ipynb`
3. `labels_splits_annotation_06.ipynb`
4. `clean_contracts_07.ipynb`
5. `dedup_types_hardneg_08.ipynb`
6. `shortcut_baselines_10.ipynb`
7. `build_corpus_10a.ipynb`
8. `shortcut_baselines_10b.ipynb`
9. `slither_baseline_11.ipynb`
10. `split_functions_12a.ipynb`
11. `embed_functions_12b.ipynb`
12. `first_detectors_12c.ipynb`
13. `combined_and_localisation_12d.ipynb`
14. `llm_judge_13.ipynb`
15. `build_prompts_13a.ipynb`
16. `llm_answers_13b.ipynb`
17. `llm_answers_kaggle_13b.ipynb`
18. `evaluate_llm_13c.ipynb`
19. `novelty_14a.ipynb`
20. `train_prompts_15a.ipynb`
21. `llm_answers_train_kaggle_15b.ipynb`
22. `novelty_fusion_15c.ipynb`
23. `ft_data_16a.ipynb`
24. `finetune_kaggle_16b.ipynb`
25. `evaluate_finetuned_16c.ipynb`
26. `pilot_targets_17a.ipynb`
27. `fuzz_pilot_kaggle_17b.ipynb`
28. `directed_targets_17c.ipynb`
29. `test_targets_18a.ipynb`
30. `test_run_kaggle_18b.ipynb`
31. `triage_18c.py`
32. `freeze_19a.ipynb`
33. `effort_20a.ipynb`
34. `figures_21a.ipynb`
35. `code_families_21b.ipynb`
36. `label_check_22a.ipynb`
37. `round2_sheet_22b.ipynb`
38. `confirmation_22c.ipynb`
39. `dataset_facts_22d.ipynb`
40. `final_tables_23a.ipynb`
41. `final_figures_24a.ipynb`
42. `checks_24b.ipynb`

Superseded drafts kept for transparency: `shortcut_baselines_10` (replaced by 10b), `llm_judge_13` and `llm_answers_13b` (replaced by 13a and the Kaggle version of 13b).

## Verified source code

The release does not redistribute verified contract source code. Instead, `dataset_v1/source_manifest.csv` lists every source file of every contract with its SHA-256 fingerprint, and `redownload_sources_00.ipynb` downloads the code from the Etherscan V2 API (free key needed) and keeps a file only when its fingerprint matches, which rebuilds exactly the inputs used in the paper. LLM prompts quote source code and are rebuilt from it by Steps 13a, 15a and 16a.

## What is withheld

Fuzzer traces, raw fuzzer results and the identity of the six clean contracts on which the fuzzer reported a plausible attack are not published: that code is live today. The triage table is released with those six contracts marked `withheld`. Attack replays and fuzzing were run only on local forks; no transaction was sent to a live network.

## Citation

If you use this code or data, please cite the paper (see `CITATION.cff`) and the Zenodo record.

## Contact

Al Jubayer Pial, AlJubayer.Pial@student.uts.edu.au
