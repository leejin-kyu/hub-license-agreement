# -*- coding: utf-8 -*-
"""R2 post hoc analyses after S07 R2 review (already-collected metadata only)."""
import json, os, re, math, random, collections
from licmap import family, agreement, wilson, RESTRICTIVE
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.join(HERE,"..","data","raw"); OUT=os.path.join(HERE,"..","results")
S={r["id"]:r for r in json.load(open(os.path.join(RAW,"datasets_search.json"),encoding="utf-8"))}
D=json.load(open(os.path.join(OUT,"datasets_coded.json"),encoding="utf-8"))
M=json.load(open(os.path.join(OUT,"models_coded.json"),encoding="utf-8"))
REST=set(RESTRICTIVE)|{"other-custom"}
for r in D: r["lics"]=[t[8:] for t in S[r["id"]]["tags"] if t.startswith("license:")]
R=[r for r in D if r["up_fam"] in REST]; dec=[r for r in R if r["agree"]!="missing"]
CC={"MVTec AD","Oxford-IIIT Pet","SQuAD v1.1 / v2.0","WikiText-103 (and WikiText-2)","KorQuAD 1.0"}
res={}
def cnt(sel):
    c=collections.Counter(r["agree"] for r in sel); n=len(sel)
    return {"n":n,**{k:[v,round(v/n,4)] for k,v in c.most_common()}}
res["split_declared"]={"standard_CC_upstreams":cnt([r for r in dec if r["dataset"] in CC]),"nonstandard_upstreams":cnt([r for r in dec if r["dataset"] not in CC])}
PERM_IDS={"mit","apache-2.0","cc-by-4.0","cc-by-3.0","cc-by-2.0","cc0-1.0","bsd-3-clause","bsd-2-clause","bsd","unlicense","openrail","afl-3.0"}
strict=[r for r in dec if r["agree"]=="understated" and family(r["lic"])=="permissive"]
res["strict_permissive_understated"]={"n":len(strict),"of_declared":round(len(strict)/len(dec),4),"top":collections.Counter(r["lic"] for r in strict).most_common(6)}
res["understated_nonpermissive"]=collections.Counter((r["up_fam"],r["lic"]) for r in dec if r["agree"]=="understated" and family(r["lic"])!="permissive").most_common()
# H2 declared-only
for f in ["non-commercial","share-alike"]:
    s=[r for r in dec if r["up_fam"]==f]; u=sum(r["agree"]=="understated" for r in s); res["H2_declared_"+f]=[u,len(s),round(u/len(s),4)]
# heterogeneity within upstream (specific tags only: exclude other/unknown)
het={}
for d in sorted({r["dataset"] for r in D}):
    s=[r["lic"].lower() for r in D if r["dataset"]==d and r["lic"] and r["lic"].lower() not in ("other","unknown")]
    n=len(s); c=collections.Counter(s)
    if n>=2:
        Dv=1-sum(v*(v-1) for v in c.values())/(n*(n-1))
        het[d]={"matched":sum(r["dataset"]==d for r in D),"specific":n,"distinct":len(c),"dominant":c.most_common(1)[0][0],"dominant_share":round(c.most_common(1)[0][1]/n,3),"D":round(Dv,3)}
res["heterogeneity"]=het
vals=sorted(v["D"] for v in het.values()); res["het_summary"]={"n_upstreams":len(vals),"median_D":vals[len(vals)//2],"min":vals[0],"max":vals[-1],"distinct_median":sorted(v["distinct"] for v in het.values())[len(vals)//2]}
rest_names={r["dataset"] for r in R}
res["het_restrictive"]={d:v for d,v in het.items() if d in rest_names}
# corrected / conservative matching
audit=json.load(open(os.path.join(OUT,"audit_precision.json"),encoding="utf-8"))
items=audit["items"]; 
bad={it["id"] for it in items if it.get("judgement")=="false-positive" or it.get("judgement")=="false_positive"}
unclear={it["id"] for it in items if it.get("judgement")=="unclear"}
res["audit_verdict_values"]=collections.Counter(str(it.get("judgement")) for it in items).most_common()
def wrong_rule(r): 
    n=r["id"].split("/")[-1].lower()
    return (r["dataset"].startswith("SQuAD") and ("kor" in n or r["id"].lower().startswith("korquad/")))
corr=[r for r in R if not wrong_rule(r) and r["id"] not in bad]
cons=[r for r in corr if r["id"] not in unclear]
res["corrected"]=cnt(corr); res["conservative"]=cnt(cons); res["squad_kor_rule_hits"]=[r["id"] for r in R if wrong_rule(r)]
# bootstrap difference understated - consistent over upstreams
by=collections.defaultdict(list)
for r in R: by[r["dataset"]].append(r)
keys=list(by); random.seed(20261224); diffs=[]; diffs_dec=[]
for _ in range(5000):
    sel=[x for d in (random.choice(keys) for _ in keys) for x in by[d]]
    u=sum(x["agree"]=="understated" for x in sel); c=sum(x["agree"]=="consistent" for x in sel); n=len(sel); nd=sum(x["agree"]!="missing" for x in sel)
    diffs.append((u-c)/n); diffs_dec.append((u-c)/nd if nd else 0)
diffs.sort(); diffs_dec.sort()
res["boot_diff_U_minus_C"]={"all":[round(diffs[125],4),round(diffs[4874],4)],"declared":[round(diffs_dec[125],4),round(diffs_dec[4874],4)]}
uc=collections.Counter()
for d,v in by.items():
    u=sum(x["agree"]=="understated" for x in v); c=sum(x["agree"]=="consistent" for x in v); uc["U>C" if u>c else ("U=C" if u==c else "U<C")]+=1
res["upstreams_U_vs_C"]=dict(uc)
# review workload (restrictive + permissive upstreams only)
perm=[r for r in D if r["up_fam"]=="permissive"]
def c1(r): return r["fam"] in REST
def tri(r): return r["fam"] in REST or r["lic"] is None or r["fam"]=="other"
for name,f in [("C1",c1),("triage",tri)]:
    fr=sum(f(r) for r in R); fp=sum(f(r) for r in perm); tot=len(R)+len(perm)
    res["workload_"+name]={"flag_restrictive":fr,"flag_permissive":fp,"flagged_total":fr+fp,"pool":tot,"per_1000":round(1000*(fr+fp)/tot,1),"restrictive_share_of_flagged":round(fr/(fr+fp),4),"recall":round(fr/len(R),4),"perm_rate":round(fp/len(perm),4)}
# download scenarios
def w(sel):
    t=sum(x["dl"] for x in sel) or 1
    return {k:round(sum(x["dl"] for x in sel if x["agree"]==k)/t,4) for k in ["consistent","missing","understated","indeterminate"]}
ex1={"Salesforce/wikitext"}; ex2={"helenqu/ImageNet-Paste"}
res["dl_scenarios"]={"A_all":w(R),"B_no_wikitext":w([x for x in R if x["id"] not in ex1]),"C_no_imagenet_paste":w([x for x in R if x["id"] not in ex2]),"D_neither":w([x for x in R if x["id"] not in ex1|ex2])}
ud=sum(x["dl"] for x in R if x["agree"]=="understated"); res["imagenet_paste_share_of_understated_dl"]=round(144302/ud,4)
# models: restrictive multi-parent pairs
MR=[m for m in M if m["up_fam"] in REST]; res["models_restr_multiparent_pairs"]=sum((m.get("nbase") or 1)>1 for m in MR)
json.dump(res,open(os.path.join(OUT,"r2_robustness.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
for k,v in res.items():
    if k not in ("heterogeneity",): print(k,":",json.dumps(v,ensure_ascii=False)[:600])
# targeted audit sample
random.seed(20261225)
und=[r for r in R if r["agree"]=="understated"]
samp=random.sample(und,50); top=sorted(und,key=lambda r:-r["dl"])[:10]
json.dump({"random50":[{k:r[k] for k in ("id","dataset","lic","dl")} for r in samp],"top10":[{k:r[k] for k in ("id","dataset","lic","dl")} for r in top]},open(os.path.join(OUT,"r2_understated_audit_sample.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("sample written", len(samp), len(top), len({r["id"] for r in samp}&{r["id"] for r in top}))

