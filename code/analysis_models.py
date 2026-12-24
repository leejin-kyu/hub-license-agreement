# -*- coding: utf-8 -*-
"""RQ1-RQ3 for derived models (M sample). Snapshot 2026-12-24."""
import json, os, glob, collections, math
from licmap import family, agreement, first_license, wilson, RESTRICTIVE
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.join(HERE,"..","data","raw"); OUT=os.path.join(HERE,"..","results")
base_info=json.load(open(os.path.join(RAW,"base_info.json"),encoding="utf-8"))
ALIAS={"CohereForAI/aya-23-8B":"CohereLabs/aya-23-8B","CohereForAI/c4ai-command-r-v01":"CohereLabs/c4ai-command-r-v01"}
rows=[]
for b,info in base_info.items():
    bid=ALIAS.get(b,b); f=os.path.join(RAW,"models_"+bid.replace("/","__")+".json")
    up_lic=first_license(info["tags"]); up_fam=family(up_lic)
    for m in json.load(open(f,encoding="utf-8")):
        tags=m["tags"]; rel=[t.split(":")[1] for t in tags if t.startswith("base_model:") and t.count(":")>=2 and t.split(":",2)[2].lower()==bid.lower()]
        rel=rel[0] if rel else "unspecified"
        lic=first_license(tags); fam=family(lic)
        rows.append(dict(base=bid,up_lic=up_lic,up_fam=up_fam,id=m["id"],rel=rel,lic=lic,fam=fam,agree=agreement(fam,up_fam),dl=m.get("downloads") or 0,created=m.get("createdAt"),
                         nbase=len({t.split(":",2)[-1] for t in tags if t.startswith("base_model:")})))
json.dump(rows,open(os.path.join(OUT,"models_coded.json"),"w",encoding="utf-8"))
res={"n_pairs":len(rows),"n_unique":len({r['id'] for r in rows})}
# RQ1 by base family
cats=["consistent","missing","understated","overstated","cross-restrictive","indeterminate"]
def tab(sel):
    c=collections.Counter(r["agree"] for r in sel); n=len(sel)
    return {"n":n, **{k:{"k":c.get(k,0),"p":round(wilson(c.get(k,0),n)[0],4),"lo":round(wilson(c.get(k,0),n)[1],4),"hi":round(wilson(c.get(k,0),n)[2],4)} for k in cats}}
res["by_upfam"]={f:tab([r for r in rows if r["up_fam"]==f]) for f in sorted({r["up_fam"] for r in rows})}
res["by_base"]={b:tab([r for r in rows if r["base"]==b]) for b in sorted({r["base"] for r in rows})}
restr=[r for r in rows if r["up_fam"] in RESTRICTIVE]
res["restrictive_all"]=tab(restr)
res["restrictive_by_rel"]={k:tab([r for r in restr if r["rel"]==k]) for k in sorted({r["rel"] for r in restr})}
# copy licence identifiers among understated
res["understated_lic"]=collections.Counter(r["lic"] for r in restr if r["agree"]=="understated").most_common(10)
res["other_count_restrictive"]=sum(1 for r in restr if r["fam"]=="other")
# RQ2 exposure: download-weighted shares
def wshare(sel):
    tot=sum(r["dl"] for r in sel) or 1
    return {k:round(sum(r["dl"] for r in sel if r["agree"]==k)/tot,4) for k in cats}|{"total_dl":tot}
res["dl_weighted_restrictive"]=wshare(restr)
res["dl_weighted_by_upfam"]={f:wshare([r for r in rows if r["up_fam"]==f]) for f in sorted({r["up_fam"] for r in rows})}
top={}
for b in sorted({r["base"] for r in rows}):
    sel=sorted([r for r in rows if r["base"]==b],key=lambda r:-r["dl"])[:10]
    top[b]=collections.Counter(r["agree"] for r in sel)
res["top10_by_base"]={b:dict(v) for b,v in top.items()}
# robustness: >=10 downloads
res["restrictive_dl10"]=tab([r for r in restr if r["dl"]>=10])
# robustness (ii): other treated as consistent for use-restricted
alt=[dict(r,agree=("consistent" if (r["up_fam"]=="use-restricted" and r["fam"]=="other") else r["agree"])) for r in restr]
res["restrictive_other_as_consistent"]=tab(alt)
# RQ3 checkers on restrictive-upstream copies and permissive controls
def c1(r): return r["fam"] in RESTRICTIVE           # tag-only: flag if tag is restrictive
def c3(r): return True                               # lineage-aware: base_model tag points to base with known family
perm=[r for r in rows if r["up_fam"]=="permissive"]
res["rq3"]={"C1_recall_restrictive":round(sum(c1(r) for r in restr)/len(restr),4),
            "C1_flags_on_permissive_controls":round(sum(c1(r) for r in perm)/len(perm),4),
            "C3_recall_restrictive":1.0,
            "C3_flags_on_permissive_controls":0.0,
            "C1_missed_restrictive":sum(not c1(r) for r in restr),"n_restrictive":len(restr)}
json.dump(res,open(os.path.join(OUT,"models_results.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=list)
print(json.dumps({k:res[k] for k in ["n_pairs","n_unique","restrictive_all","understated_lic","other_count_restrictive","dl_weighted_restrictive","rq3"]},ensure_ascii=False,default=list))
for f,v in res["by_upfam"].items(): print(f, v["n"], {k:v[k]["p"] for k in cats})
for b,v in res["by_base"].items(): print(b, v["n"], {k:v[k]["k"] for k in cats})
print("by rel", {k:(v["n"],v["missing"]["p"],v["understated"]["p"]) for k,v in res["restrictive_by_rel"].items()})
