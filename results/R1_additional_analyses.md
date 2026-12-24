# R1 additional analyses (post hoc, run 2026-12-24 with EXP_실험/code/analysis_r1.py on the already-collected metadata; output results/r1_robustness.json)

All analyses below were NOT in the pre-registered plan v1 (commit c357984). Report them as post hoc robustness analyses.

R1-1 Declared-only denominator (restrictive-upstream dataset copies with any licence tag, n = 712): understated 408 (57.3%, Wilson 95% CI 53.6-60.9%); family-consistent 142 (19.9%, 17.2-23.0%); other categories 162 (22.8%).

R1-2 Multiple licence tags: 32 dataset repositories carry more than one licence tag (31 of them restrictive-upstream). Alternative codings over the 3,342 restrictive-upstream copies: any-match (consistent if any tag matches) missing 78.7%, understated 12.2%, consistent 4.25%; all-match missing 78.7%, understated 12.3%, consistent 4.2%; single-tag repositories only (n = 3,311) missing 79.4%, understated 12.3%, consistent 3.4%. Salesforce/wikitext declares cc-by-sa-3.0 and gfdl (both share-alike family).

R1-3 Canonical / creator-namespace repositories. 19 matched repositories sit in creator or legacy canonical namespaces (fancyzhx, uoft-cs, ethz, stanfordnlp, ILSVRC, ylecun, rajpurkar, ufldl-stanford, Salesforce, Yelp, zalando-datasets, e9t, KorQuAD). 11 of them are restrictive-upstream (e.g., ILSVRC/imagenet-1k other; ufldl-stanford/svhn other; rajpurkar/squad cc-by-sa-4.0; rajpurkar/squad_v2 cc-by-sa-4.0; fancyzhx/ag_news unknown; Yelp/yelp_review_full other; Salesforce/wikitext cc-by-sa-3.0+gfdl; KorQuAD/squad_kor_v1 and v2 cc-by-nd-4.0, which are KorQuAD repositories mis-matched to SQuAD). Excluding them (n = 3,331): missing 78.9%, understated 12.2%, consistent 4.2%. Download-weighted shares excluding them: consistent 19.7%, missing 39.5%, understated 23.5%, indeterminate 17.1% (total downloads 1,407,825).

R1-4 Clustering by upstream (13 restrictive upstreams). Macro-average over upstreams: consistent 5.9%, missing 73.7%, understated 14.8%. Leave-one-upstream-out ranges: consistent 3.3-5.3%, missing 77.5-79.8%, understated 11.0-13.4%. Cluster bootstrap over upstreams (5,000 resamples, seed 20261224) 95% intervals: consistent 1.4-7.7%, missing 73.3-81.9%, understated 9.0-16.0%. Leave-one-upstream-out download-weighted consistency: 77.8-79.3% for every exclusion except WikiText (23.6%) and ImageNet (90.3%).

R1-5 Download concentration (restrictive-upstream dataset copies, total 6,401,013 downloads in 30 days). Top 1 repository (Salesforce/wikitext) 69.4%; top 5 77.6%; top 10 83.2%. Download-weighted shares excluding the top 1: consistent 27.6%, missing 29.0%, understated 16.9%, indeterminate 26.3%; excluding the top 5: consistent 18.4%, missing 39.6%, understated 13.0%; excluding the top 1% (33 repositories): consistent 4.9%, missing 60.8%, understated 20.9%. Log(1+downloads) weights: consistent 5.8%, missing 72.9%, understated 14.4%.

R1-6 Identifier- and condition-level agreement for the five upstreams with Creative Commons terms (MVTec AD CC BY-NC-SA 4.0; Oxford-IIIT Pet CC BY-SA 4.0; SQuAD CC BY-SA 4.0; WikiText CC BY-SA 3.0; KorQuAD 1.0 CC BY-ND 2.0 KR). Among their copies with a licence tag (n = 317): exact identifier match (L1) 119; same NC/SA/ND conditions (L2) 127; same family (L3, main analysis) 132. Among copies of non-commercial upstreams with a tag (n = 419), 31 declare a licence carrying the NC condition.

R1-7 Triage check (flag a copy if its tag is restrictive, missing, or other/unknown): flags 87.9% of restrictive-upstream dataset copies but also 81.9% of permissive-upstream dataset copies; for derived models 91.7% of restrictive-base derivatives vs 28.3% of permissive-control derivatives.

R1-8 Model sample units: 32,574 base-derivative pairs = 32,571 unique model repositories; 475 pairs involve a derivative with more than one base listed. Restrictive-base pairs single-parent only (n = 16,064): missing 47.5%, consistent 41.0%, understated 8.4%. Excluding the two capped bases (Gemma 2B, BERT-base; n = 11,215): consistent 56.6%, missing 28.3%, understated 11.3%. Deduplicated by model id: unchanged to one decimal (missing 47.8%, consistent 40.8%, understated 8.4%).

R1-9 Corrections found while checking:
- Missing range by upstream family for dataset copies is 70.3-97.5% (not 75-98%).
- The most-downloaded ImageNet-matched repository (helenqu/ImageNet-Paste, MIT, 144,302 downloads) is an ImageNet-derived benchmark, not a plain copy; describe it as "ImageNet-derived repository".
- Matching precision on determinate audit cases: 87/95 = 91.6% (5 unclear cases excluded); report both 87/100 and 87/95.
- The Hub search tags for the 9,930 dataset repositories contained no source_datasets entries (0 repositories); card YAML (where source_datasets is defined) was not collected, so its coverage is unknown. Do not claim dataset copies "have no lineage metadata"; say provenance metadata exists in the card schema (source_datasets) but is not exposed in search metadata and is not linked to upstream terms.
- C2 (card fields) was computed only for models; for datasets only tags were collected.
- Dataset downloads and model downloads are counted differently by the Hub; describe weighted shares as "download-weighted share of recorded downloads", not users.
- Licence-file presence for models: share of derivatives whose file list contains LICENSE/LICENCE/USE_POLICY-like files (1.7% of restrictive-base derivatives; 0.3% among those with missing tags).
- Upstream registry and audit were coded by one person (the author). No independent second coder exists at this point. Do not claim inter-rater agreement. State single-coder coding as a threat, and state that every registry entry carries a verbatim quote, URL and access date so that it can be checked.
