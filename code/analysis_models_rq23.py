# -*- coding: utf-8 -*-
"""RQ2 regression and RQ3 checker C2 for M sample (plan v1)."""
import json, os, math, collections
import pandas as pd, numpy as np, statsmodels.api as sm
from licmap import family, RESTRICTIVE
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.join(HERE,"..","data","raw"); OUT=os.path.join(HERE,"..","results")
rows=pd.DataFrame(json.load(open(os.path.join(OUT,"models_coded.json"),encoding="utf-8")))
cards=pd.DataFrame(json.load(open(os.path.join(RAW,"models_card_restrictive.json"),encoding="utf-8"))+json.load(open(os.path.join(RAW,"models_card_permissive.json"),encoding="utf-8")))
cards=cards.drop_duplicates(["base","id"])
df=rows.merge(cards,on=["base","id"],how="left")
print("merge coverage", df["has_card"].notna().mean())
RESTR_WORDS=("llama","gemma","nc","non-commercial","noncommercial","rail","agpl","cc-by-sa","openrail","bloom","cc-by-nc")
def c2(r):
    if r["fam"] in RESTRICTIVE: return True
    for v in (r.get("license_name"),r.get("license_link"),r.get("card_license")):
        if isinstance(v,str) and any(w in v.lower() for w in RESTR_WORDS): return True
    return False
df["C1"]=df["fam"].isin(RESTRICTIVE); df["C2"]=df.apply(c2,axis=1)
restr=df[df["up_fam"].isin(RESTRICTIVE)]; perm=df[df["up_fam"]=="permissive"]
res={"C1_recall":round(restr["C1"].mean(),4),"C2_recall":round(restr["C2"].mean(),4),
     "C1_falseflag_perm":round(perm["C1"].mean(),4),"C2_falseflag_perm":round(perm["C2"].mean(),4),
     "n_restr":int(len(restr)),"n_perm":int(len(perm)),
     "C2_gain_from_card_fields":int((restr["C2"]&~restr["C1"]).sum())}
# recall by upstream family and relation
res["C1_by_upfam"]=restr.groupby("up_fam")["C1"].mean().round(4).to_dict()
res["C2_by_upfam"]=restr.groupby("up_fam")["C2"].mean().round(4).to_dict()
res["C1_by_rel"]=restr.groupby("rel")["C1"].mean().round(4).to_dict()
res["license_file_present_restr"]=round(restr["has_license_file"].mean(),4)
res["license_file_present_among_missing"]=round(restr[restr["agree"]=="missing"]["has_license_file"].mean(),4)
res["gated_share_restr"]=round((restr["gated"].astype(str)!="False").mean(),4)
# RQ2 exploratory logit: understated vs consistent among restrictive copies
sub=restr[restr["agree"].isin(["understated","consistent"])].copy()
sub["y"]=(sub["agree"]=="understated").astype(int)
sub["logdl"]=np.log1p(sub["dl"])
ref=pd.Timestamp("2026-12-24",tz="UTC")
sub["age"]=(ref-pd.to_datetime(sub["created"],utc=True)).dt.days/365.25
sub["licfile"]=sub["has_license_file"].fillna(False).astype(int)
for k in ["adapter","quantized","merge"]: sub["rel_"+k]=(sub["rel"]==k).astype(int)
X=sm.add_constant(sub[["logdl","age","licfile","rel_adapter","rel_quantized","rel_merge"]].astype(float))
m=sm.Logit(sub["y"],X).fit(disp=0,cov_type="cluster",cov_kwds={"groups":pd.factorize(sub["base"])[0]})
res["logit_n"]=int(len(sub)); res["logit_events"]=int(sub["y"].sum())
res["logit"]={k:{"OR":round(float(np.exp(m.params[k])),3),"lo":round(float(np.exp(m.conf_int().loc[k,0])),3),"hi":round(float(np.exp(m.conf_int().loc[k,1])),3),"p":round(float(m.pvalues[k]),4)} for k in m.params.index}
# missing vs labelled (any tag) logit
sub2=restr.copy(); sub2["y"]=(sub2["agree"]=="missing").astype(int); sub2["logdl"]=np.log1p(sub2["dl"]); sub2["age"]=(ref-pd.to_datetime(sub2["created"],utc=True)).dt.days/365.25
for k in ["adapter","quantized","merge"]: sub2["rel_"+k]=(sub2["rel"]==k).astype(int)
X2=sm.add_constant(sub2[["logdl","age","rel_adapter","rel_quantized","rel_merge"]].astype(float))
m2=sm.Logit(sub2["y"],X2).fit(disp=0,cov_type="cluster",cov_kwds={"groups":pd.factorize(sub2["base"])[0]})
res["logit_missing"]={k:{"OR":round(float(np.exp(m2.params[k])),3),"lo":round(float(np.exp(m2.conf_int().loc[k,0])),3),"hi":round(float(np.exp(m2.conf_int().loc[k,1])),3),"p":round(float(m2.pvalues[k]),4)} for k in m2.params.index}
# share of bases whose most-downloaded copy is consistent
top1=df.sort_values("dl",ascending=False).groupby("base").head(1)
res["top1_consistent"]={r["base"]:r["agree"] for _,r in top1.iterrows()}
json.dump(res,open(os.path.join(OUT,"models_rq2_rq3.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=0))
