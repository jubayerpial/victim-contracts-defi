# The data release (Zenodo)

`victim-contracts-defi-data-v1.zip` unzips to the same folder layout the notebooks use (`MyDrive/rebuild/`).
`MANIFEST.csv` gives the size and SHA-256 of every file, and `COLUMNS.md` lists the columns of every table.

| Folder | Contents |
| --- | --- |
| `dataset_v1/` | The dataset: incidents, exploited and clean contracts (chain, address, split, labels, contract type, size, compiler, copy groups), function labels, the clone set, the source index, and `source_manifest.csv` with the SHA-256 of every verified source file (the code itself is not included; rebuild it with `redownload_sources_00.ipynb`) |
| `annotation/` | Expert label audit: both authors' sheets for round 1 and round 2, with the settled round-2 answers |
| `freeze_2026-12-23/` | The freeze file with the SHA-256 fingerprints of data, scores, prompts, adapter and settings, as published in the public gist |
| `step10/`–`step16/` | Method outputs: shortcut and Slither scores, function index and function scores, zero-shot and fine-tuned LLM answers (score and pick per contract), the frozen test scores (`step16/step16c_test_scores.csv`) |
| `step18/` | `step18c_triage_public.csv`: every fuzzer confirmation with its triage class; the six plausible findings on clean contracts have their contract id withheld |
| `step20/`–`step24/` | Effort curves, code families, label-audit and pre-registered confirmation results, final tables and figures |

The fine-tuned adapter is a separate file, `qwen25coder7b-exploit-adapter-v1.zip` (QLoRA, rank 16, on Qwen2.5-Coder-7B-Instruct; load it with PEFT on top of the base model).

## Not included

- Verified source code and the LLM prompts that quote it (rebuilt by Steps 00, 13a, 15a and 16a)
- Function embeddings (rebuilt by Step 12b) and other files larger than 500 MB
- Fuzzer traces, raw fuzzer results and fuzzer target lists, and the identity of the six clean contracts with plausible findings (live code)
- Raw caches of third-party sources (DeFiHackLabs, EVM Hack Registry, TxBench, Etherscan responses); the paper gives their snapshots

## Licences

Data: CC BY 4.0. Code: MIT. The adapter inherits the Apache 2.0 licence of Qwen2.5-Coder-7B-Instruct.
