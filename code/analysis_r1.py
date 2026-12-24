# -*- coding: utf-8 -*-
"""R1 robustness analyses (post hoc, after S07 R1 review). Uses only already-collected metadata."""
import json, os, re, math, collections, random
from licmap import family, agreement, wilson, RESTRICTIVE
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.join(HERE,"..","data","raw"); OUT=os.path.join(HERE,"..","results")
S={r["id"]:r for r in json.load(open(os.path.join(RAW,"datasets_search.json"),encoding="utf-8"))}
D=json.load(open(os.path.join(OUT,"datasets_coded.json"),encoding="utf-8"))
M=json.load(open(os.path.join(OUT,"models_coded.json"),encoding="utf-8"))
REST=set(RESTRICTIVE)|{"other-custom"}
for r in D: r["lics"]=[t[8:] for t in S[r["id"]]["tags"] if t.startswith("license:")]
R=[r for r in D if r["up_fam"] in REST]
res={}
def share(sel,key="agree"):
    n=len(sel); c=collections.Counter(r[key] for r in sel)
    return {"n":n, **{k:round(v/n,4) for k,v in c.most_common()}}
# 1 declared-only denominator
dec=[r for r in R if r["agree"]!="missing"]
u=sum(r["agree"]=="understated" for r in dec); c=sum(r["agree"]=="consistent" for r in dec)
res["declared_only"]={"n":len(dec),"understated":[u,*[round(x,4) for x in wilson(u,len(dec))]],"consistent":[c,*[round(x,4) for x in wilson(c,len(dec))]]}
# 2 multi-licence
multi=[r for r in D if len(r["lics"])>1]
res["multi_licence"]={"n_all":len(multi),"n_restrictive":sum(r in R for r in multi),"ids_restrictive":[(r["id"],r["lics"]) for r in R if len(r["lics"])>1][:20]}
def agree_any(r):
    if not r["lics"]: return "missing"
    ags=[agreement(family(l),r["up_fam"]) for l in r["lics"]]
    return "consistent" if "consistent" in ags else ags[0]
def agree_all(r):
    if not r["lics"]: return "missing"
    ags=[agreement(family(l),r["up_fam"]) for l in r["lics"]]
    return "consistent" if all(a=="consistent" for a in ags) else ("understated" if "understated" in ags else ags[0])
for r in R: r["agree_any"]=agree_any(r); r["agree_all"]=agree_all(r)
res["multi_any"]=share(R,"agree_any"); res["multi_all"]=share(R,"agree_all"); res["single_only"]=share([r for r in R if len(r["lics"])<=1])
# 3 canonical / creator-namespace repositories
CANON={"fancyzhx","uoft-cs","ethz","stanfordnlp","ILSVRC","ylecun","rajpurkar","ufldl-stanford","Salesforce","Yelp","zalando-datasets","e9t","KorQuAD","mvtec","MVTec"}
for r in D: r["canon"]=r["id"].split("/")[0] in CANON
res["canonical_repos"]=[(r["id"],r["dataset"],r["lics"],r["agree"],r["dl"]) for r in D if r["canon"]]
R3=[r for r in R if not r["canon"]]
res["restrictive_excl_canonical"]=share(R3)
def wshare(sel):
    tot=sum(r["dl"] for r in sel) or 1
    return {k:round(sum(r["dl"] for r in sel if r["agree"]==k)/tot,4) for k in ["consistent","missing","understated","indeterminate"]}|{"total_dl":tot}
res["dlw_excl_canonical"]=wshare(R3)
# 4 macro average and leave-one-upstream-out
by=collections.defaultdict(list)
for r in R: by[r["dataset"]].append(r)
per={d:{k:sum(x["agree"]==k for x in v)/len(v) for k in ["consistent","missing","understated"]}|{"n":len(v)} for d,v in by.items()}
res["per_upstream"]={d:{k:round(x,4) for k,x in v.items()} for d,v in per.items()}
res["macro"]={k:round(sum(v[k] for v in per.values())/len(per),4) for k in ["consistent","missing","understated"]}
loo={}
for d in by:
    sel=[r for r in R if r["dataset"]!=d]; loo[d]={k:round(sum(r["agree"]==k for r in sel)/len(sel),4) for k in ["consistent","missing","understated"]}
res["loo_range"]={k:[min(v[k] for v in loo.values()),max(v[k] for v in loo.values())] for k in ["consistent","missing","understated"]}
res["loo_dlw_consistent"]={d:wshare([r for r in R if r["dataset"]!=d])["consistent"] for d in by}
# cluster bootstrap over upstreams
random.seed(20261224); keys=list(by); bs={k:[] for k in ["consistent","missing","understated"]}
for _ in range(5000):
    pick=[random.choice(keys) for _ in keys]; sel=[r for d in pick for r in by[d]]
    for k in bs: bs[k].append(sum(r["agree"]==k for r in sel)/len(sel))
res["cluster_boot_95"]={k:[round(sorted(v)[125],4),round(sorted(v)[4874],4)] for k,v in bs.items()}
# 5 download concentration
Rs=sorted(R,key=lambda r:-r["dl"]); tot=sum(r["dl"] for r in R)
res["dl_concentration"]={"top1":round(Rs[0]["dl"]/tot,4),"top5":round(sum(r["dl"] for r in Rs[:5])/tot,4),"top10":round(sum(r["dl"] for r in Rs[:10])/tot,4),"top1_id":Rs[0]["id"]}
k1=max(1,len(Rs)//100); res["dlw_excl_top1pct"]=wshare(Rs[k1:]); res["dlw_excl_top1"]=wshare(Rs[1:]); res["dlw_excl_top5"]=wshare(Rs[5:])
lt=sum(math.log1p(r["dl"]) for r in R); res["dlw_log"]={k:round(sum(math.log1p(r["dl"]) for r in R if r["agree"]==k)/lt,4) for k in ["consistent","missing","understated","indeterminate"]}
# 6 condition-level (L1 exact, L2 NC/SA/ND bits) for CC upstreams
UPID={"MVTec AD":"cc-by-nc-sa-4.0","Oxford-IIIT Pet":"cc-by-sa-4.0","SQuAD v1.1 / v2.0":"cc-by-sa-4.0","WikiText-103 (and WikiText-2)":"cc-by-sa-3.0","KorQuAD 1.0":"cc-by-nd-2.0"}
def bits(l):
    l=(l or "").lower()
    if not l.startswith("cc-by") : return None
    return ("-nc" in l, "-sa" in l, "-nd" in l)
cc=[r for r in R if r["dataset"] in UPID and r["agree"]!="missing"]
L1=sum((r["lic"] or "").lower()==UPID[r["dataset"]] or (r["dataset"].startswith("WikiText") and "cc-by-sa-3.0" in r["lics"]) for r in cc)
L2=sum(bits(r["lic"])==bits(UPID[r["dataset"]]) for r in cc)
L3=sum(r["agree"]=="consistent" for r in cc)
res["cc_upstreams_declared"]={"n":len(cc),"L1_exact":L1,"L2_conditions":L2,"L3_family":L3}
nc_custom=[r for r in R if r["up_fam"]=="non-commercial" and r["agree"]!="missing"]
res["nc_upstreams_declared_NCbit"]={"n":len(nc_custom),"declares_NC":sum(bool(bits(r["lic"])) and bits(r["lic"])[0] for r in nc_custom)}
# 7 triage strategy: flag restrictive OR missing OR other/unknown
def flag(r): return r["agree"]!="consistent" and (r["fam"] in REST or r["lic"] is None or r["fam"]=="other") or r["fam"] in REST
perm=[r for r in D if r["up_fam"]=="permissive"]
res["triage_datasets"]={"recall_restrictive":round(sum(flag(r) for r in R)/len(R),4),"flag_rate_permissive":round(sum(flag(r) for r in perm)/len(perm),4)}
MR=[m for m in M if m["up_fam"] in REST]; MP=[m for m in M if m["up_fam"]=="permissive"]
def mflag(m): return m["fam"] in REST or m["lic"] is None or m["fam"]=="other"
res["triage_models"]={"recall_restrictive":round(sum(mflag(m) for m in MR)/len(MR),4),"flag_rate_permissive":round(sum(mflag(m) for m in MP)/len(MP),4)}
# 8 models: unique, multi-parent, capped bases
res["models_unique_ids"]=len({m["id"] for m in M}); res["models_unique_restrictive"]=len({m["id"] for m in MR})
res["models_multiparent_pairs"]=sum((m.get("nbase") or 1)>1 for m in M)
cap={"google/gemma-2b","google-bert/bert-base-uncased"}
res["models_restr_excl_capped"]=share([m for m in MR if m["base"] not in cap])
res["models_restr_single_parent"]=share([m for m in MR if (m.get("nbase") or 1)==1])
seen=set(); uniq=[]
for m in sorted(MR,key=lambda m:-m["dl"]):
    if m["id"] in seen: continue
    seen.add(m["id"]); uniq.append(m)
res["models_restr_dedup"]=share(uniq)
# 9 precision on determinate audit cases
a=json.load(open(os.path.join(OUT,"audit_precision.json"),encoding="utf-8"))
res["audit_keys"]=list(a.keys())[:10]
# 10 missing range per family
res["missing_by_family"]={f:round(sum(r["agree"]=="missing" for r in D if r["up_fam"]==f)/sum(r["up_fam"]==f for r in D),4) for f in sorted({r["up_fam"] for r in D})}
json.dump(res,open(os.path.join(OUT,"r1_robustness.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
for k,v in res.items():
    if k not in("canonical_repos","per_upstream","loo_dlw_consistent"): print(k,":",json.dumps(v,ensure_ascii=False)[:400])
print("canonical", len(res["canonical_repos"]), [x for x in res["canonical_repos"] if x[1] in ("MVTec AD","Oxford-IIIT Pet","SQuAD v1.1 / v2.0","WikiText-103 (and WikiText-2)","ImageNet / ILSVRC","SVHN","AG News","Yelp Open Dataset (and Yelp Review Polarity/Full derived sets)","KorQuAD 1.0")])
print("loo dlw", res["loo_dlw_consistent"])
