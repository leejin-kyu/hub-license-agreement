# Analysis plan v1 (written 2026-12-24 before any outcome is computed)

Working title: License declarations on re-hosted and derived copies of widely taught datasets and models on the Hugging Face Hub: agreement with upstream terms, exposure, and detectability.

## Units and samples
- M (models): for each base model in a fixed list (restrictive and permissive controls, Section "Base models"), all Hub models whose tags contain `base_model:<base id>` (any relation: finetune, adapter, quantized, merge), retrieved through the public API sorted by downloads, all pages. If a base has more than 5,000 derived repositories, the top 5,000 by downloads are kept and the cap is reported.
- D (datasets): for each upstream dataset in a fixed registry (official terms verified on the creators' pages, URL and access date recorded), all Hub dataset repositories returned by the public search API for each alias token, kept only if (a) the repository name contains an alias token as a whole token (split on -, _, /, . and case-folded), and (b) the repository is not owned by the upstream creator. A random sample of 100 kept repositories (seed 20261224) is inspected by reading the dataset card to estimate the precision of the matching rule (is it a copy, subset, format conversion, or derivative of the upstream dataset).
- Snapshot: metadata collected on 2026-12-24 (KST). Only metadata; no dataset or model files are downloaded.

## Base models (fixed before collection)
- Non-commercial: skt/kogpt2-base-v2, facebook/nllb-200-distilled-600M, CohereForAI/aya-23-8B, facebook/musicgen-small, CohereForAI/c4ai-command-r-v01
- Community / custom licence: meta-llama/Llama-2-7b-hf, meta-llama/Meta-Llama-3-8B, meta-llama/Llama-3.2-1B, google/gemma-2b, google/gemma-2-2b
- Responsible-AI (RAIL) licence: bigscience/bloom-560m, CompVis/stable-diffusion-v1-4
- Copyleft: Ultralytics/YOLOv8
- Permissive controls: openai-community/gpt2, google-bert/bert-base-uncased, mistralai/Mistral-7B-v0.1, Qwen/Qwen2.5-0.5B, EleutherAI/polyglot-ko-1.3b, microsoft/phi-2
- The base licence is the licence declared on the base repository by its publisher (API tag and card), cross-checked against the publisher's licence text where linked.

## Outcome coding (deterministic table, fixed now)
- Declared licence of a copy = Hub `license:` tag (first if several); if none, `missing`.
- Licence family map: permissive = {apache-2.0, mit, bsd*, cc-by-4.0, cc-by-3.0, cc0-1.0, unlicense, artistic-2.0, isc, zlib, pddl, odc-by, wtfpl, bsl-1.0, ecl-2.0, afl-3.0, ms-pl, postgresql, cc-by-2.0, cc-by-2.5}; share-alike = {cc-by-sa-*, odbl, gpl-*, lgpl-*, agpl-*, gfdl, mpl-2.0, epl-*, osl-3.0}; non-commercial = {cc-by-nc-*, cc-by-nc-sa-*, cc-by-nc-nd-*}; no-derivatives = {cc-by-nd-4.0}; use-restricted = {openrail*, creativeml-openrail-m, bigscience-*-rail-*, bigcode-openrail-m, llama2, llama3, llama3.1, llama3.2, llama3.3, gemma, deepfloyd-if-license, apple-ascl, c-uda}; other/unknown = {other, unknown, unlicense-like custom}.
- Agreement categories for each copy relative to its upstream: consistent (same family as upstream, or identical identifier), missing, understated (copy declares a family with fewer obligations than upstream: e.g., permissive on a non-commercial, use-restricted, share-alike or no-derivatives upstream; share-alike on a non-commercial upstream), overstated (more obligations than upstream), indeterminate (other/unknown declared, or upstream unspecified/mixed).
- Upstream unspecified or mixed-per-item (e.g., COCO images): copies declaring a specific permissive licence are coded `unsupported-assertion` and reported separately; they are not counted as understated.

## Research questions and analyses
- RQ1 prevalence: proportions (with Wilson 95% CI) of missing and understated by upstream family, separately for M and D, and by derivation relation for M (finetune, adapter, quantized, merge).
- RQ2 exposure: download-weighted shares of each category; share of upstreams whose most-downloaded copy is consistent. Exploratory logistic regression for understated vs consistent among restrictive-upstream copies (predictors: organisation vs user account by API `author` type if available else name heuristic is NOT used; relation type; log downloads; repository age in years; presence of a licence link in card metadata). Reported as exploratory with cluster-robust standard errors by upstream.
- RQ3 detectability: three checkers applied to copies of restrictive upstreams (non-commercial, use-restricted, share-alike, no-derivatives): C1 tag-only (flags if tag family is not permissive or tag missing->no flag), C2 tag plus card-metadata licence fields, C3 lineage-aware (flags if base_model tag or name-registry match points to a restrictive upstream). Report recall on restrictive-upstream copies and false-flag rate on permissive-control copies.
- Robustness: (i) exclude repositories with < 10 downloads; (ii) treat `other` as consistent for use-restricted upstreams; (iii) for D, restrict to card-text-verified matches.

## Hypotheses (directional, stated before data)
- H1: Among copies of restrictive upstreams, missing + understated together exceed 25% in both M and D.
- H2: Understated declarations are more common for use-restricted (community/RAIL) and non-commercial upstreams than for share-alike upstreams.
- H3: Tag-only checking (C1) misses more than half of restrictive-upstream copies that lineage-aware checking (C3) flags.

## Ethics and reporting
- Aggregate reporting; individual uploaders are not named in the paper. No legal conclusions; we report declaration agreement only. No personal data.
