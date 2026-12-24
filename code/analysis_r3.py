# -*- coding: utf-8 -*-
"""R3 post hoc supplement (2026-12-24): cross-tab of restriction type x form of terms, audit cross-tabs,
audit-adjusted estimate with Wilson interval, triage increment over C1. Output: results/r3_supplement.json"""
import json, collections, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "code"))
from licmap import wilson, family
D = json.load(open(os.path.join(BASE, "results", "datasets_coded.json"), encoding="utf-8"))
REST = {"non-commercial", "share-alike", "no-derivatives", "other-custom"}
CC = {"MVTec AD", "Oxford-IIIT Pet", "SQuAD v1.1 / v2.0", "WikiText-103 (and WikiText-2)", "KorQuAD 1.0"}
dec = [r for r in D if r["up_fam"] in REST and r["agree"] != "missing"]
out = {}
tab = collections.defaultdict(collections.Counter)
for r in dec: tab[(r["up_fam"], "CC" if r["dataset"] in CC else "nonstd")][r["agree"]] += 1
out["crosstab_type_x_form"] = {f"{k[0]}|{k[1]}": dict(v) | {"n": sum(v.values())} for k, v in tab.items()}
a = json.load(open(os.path.join(BASE, "results", "r2_understated_audit.json"), encoding="utf-8"))
out["audit_content_x_comparable"] = {f"{k[0]}|{k[1]}": v for k, v in collections.Counter((x["content"], x["comparable"]) for x in a["random50"]).items()}
out["audit_identity_x_content"] = {f"{k[0]}|{k[1]}": v for k, v in collections.Counter((x["identity"], x["content"]) for x in a["random50"]).items()}
lo, hi = wilson(30, 50)[1:]
out["audit_adjusted"] = {"point": round(408 / 712 * 0.6, 4), "lo": round(408 / 712 * lo, 4), "hi": round(408 / 712 * hi, 4), "if_unclear_comparable": round(408 / 712 * 44 / 50, 4)}
R = [r for r in D if r["up_fam"] in REST]; perm = [r for r in D if r["up_fam"] == "permissive"]
c1 = lambda r: r["fam"] in REST
tri = lambda r: r["fam"] in REST or r["lic"] is None or r["fam"] == "other"
inc_r = sum(tri(r) and not c1(r) for r in R); inc_p = sum(tri(r) and not c1(r) for r in perm)
out["triage_increment"] = {"added_restrictive": inc_r, "added_permissive": inc_p, "added_total": inc_r + inc_p,
                           "restrictive_share_of_added": round(inc_r / (inc_r + inc_p), 4),
                           "strict_understated_passed_by_triage": sum(r["agree"] == "understated" and family(r["lic"]) == "permissive" for r in R)}
json.dump(out, open(os.path.join(BASE, "results", "r3_supplement.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
