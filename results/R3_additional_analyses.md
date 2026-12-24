# R3 supplementary numbers (post hoc, 2026-12-24, results/r3_supplement.json; computed from the coded data, not inferred)

R3-1 Cross-tabulation of tagged restrictive-upstream repositories by restriction type and form of terms (counts):
- non-commercial, Creative Commons upstream (MVTec AD only): n = 35; consistent 21, understated 12, indeterminate 2.
- non-commercial, non-standard terms (7 upstreams): n = 384; understated 244, indeterminate 126, consistent 10, cross-restrictive 4.
- share-alike, Creative Commons (Oxford-IIIT Pet, SQuAD, WikiText): n = 281; understated 142, consistent 111, indeterminate 14, overstated 9, cross-restrictive 5.
- no-derivatives, Creative Commons (KorQuAD): n = 1; understated 1.
- other custom (FER2013): n = 11; understated 9, cross-restrictive 2.
So licence form is confounded with restriction type and with upstream identity; the standard-NC group is one upstream.

R3-2 Targeted audit, content x comparable (random 50): transformation 13 yes / 1 unclear; subset 10 yes / 1 unclear; full copy 7 yes / 1 unclear; derived-only 6 no; content unclear 11 unclear. Identity x content: confirmed 43 (transformation 13, subset 10, full copy 7, derived-only 5, content unclear 8); identity unclear 6 (content unclear 3, full copy 1, subset 1, transformation 1); incorrect 1 (derived-only). The three items with known content but 'unclear' comparability are those with unclear identity.

R3-3 Audit-adjusted estimate: 408/712 x 30/50 = 34.4% of tagged repositories; using the Wilson 95% interval of 30/50 (46.2-72.4%) gives an approximate range of 26.5-41.5% (sampling uncertainty only; coding errors not included). If all 14 unclear cases were comparable: 50.4%. These are post hoc approximations, not bounds.

R3-4 Triage rule increment over C1 (pool of 4,496): the triage rule adds 3,695 repositories to review (2,772 restrictive-upstream, 923 permissive-upstream; 75.0% of the added repositories are restrictive-upstream). By construction, all 405 strictly understated repositories (permissive tag on a restrictive upstream) pass both C1 and the triage rule; this is a consequence of the rule definitions, not an empirical finding.

R3-5 Reference that may be added (verified via Crossref): Baltes S, Angermeir F, Arora C, Muñoz Barón M, Chen C, Böhme L, Calefato F, Ernst N, Falessi D, Fitzgerald B, Fucci D, He J, Treude C, Kalinowski M, Lambiase S, Russo D, Lungu M, Martinez Montes C, Prechelt L, Ralph P, van Tonder R, Wagner S (2026) Guidelines for empirical studies in software engineering involving large language models. Empirical Software Engineering 32(2):64. https://doi.org/10.1007/s10664-026-10922-3

R3-6 No author re-check or human second coding has been done. Do not write that the author verified the codings.
