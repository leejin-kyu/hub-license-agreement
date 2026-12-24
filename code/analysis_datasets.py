# -*- coding: utf-8 -*-
"""D sample: match Hub dataset repos to upstream registry by whole-token alias (plan v1)."""
import json, os, re, collections, random
from licmap import family, agreement, first_license, wilson, RESTRICTIVE
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.join(HERE,"..","data","raw"); OUT=os.path.join(HERE,"..","results")
reg=json.load(open(os.path.join(RAW,"upstream_datasets.json"),encoding="utf-8"))
SEARCHED=["mvtec","visa","coco","mscoco","cifar10","cifar-10","cifar100","cifar-100","mnist","fashion-mnist","fashion_mnist","fashionmnist","imagenet","imagenet-1k","ilsvrc","celeba","lfw","svhn","stl10","stl-10","oxford-iiit-pet","oxford_pets","oxford-pets","flowers102","oxford_flowers102","oxford-flowers","food101","food-101","cityscapes","pascal-voc","voc2012","voc2007","eurosat","gtsrb","places365","caltech101","caltech-101","imdb","sst2","sst-2","squad","ag_news","ag-news","agnews","yelp","wikitext","wikitext-103","nsmc","korquad","naver-shopping","naver_shopping","iris","adult","census-income","fer2013","fer-2013","ucf101","tiny-imagenet","tinyimagenet"]
tok=lambda s:[t for t in re.split(r"[-_/.\s]+",s.lower()) if t]
norm=lambda s:"-".join(tok(s))
searched_norm={norm(a) for a in SEARCHED}
alias2ds={}
for d in reg:
    for a in d["aliases"]:
        if "/" in a: continue
        if norm(a) in searched_norm: alias2ds.setdefault(norm(a),d["canonical_name"])
# also include searched aliases not in registry aliases but clearly the same (e.g., cifar-10)
cat={d["canonical_name"]:d["upstream_category"] for d in reg}
def match(repo_id):
    name=repo_id.split("/",1)[1] if "/" in repo_id else repo_id
    t=tok(name); best=None
    for a,ds in alias2ds.items():
        at=a.split("-"); L=len(at)
        for i in range(len(t)-L+1):
            if t[i:i+L]==at:
                if best is None or len("".join(at))>len("".join(best[0].split("-"))): best=(a,ds)
                break
    return best
repos=json.load(open(os.path.join(RAW,"datasets_search.json"),encoding="utf-8"))
rows=[]
for r in repos:
    m=match(r["id"])
    if not m: continue
    a,ds=m; lic=first_license(r["tags"]); fam=family(lic); up=cat[ds]
    rows.append(dict(id=r["id"],dataset=ds,alias=a,up_fam=up,lic=lic,fam=fam,agree=agreement(fam,up),dl=r.get("downloads") or 0,created=r.get("createdAt"),gated=r.get("gated")))
json.dump(rows,open(os.path.join(OUT,"datasets_coded.json"),"w",encoding="utf-8"),ensure_ascii=False)
print("searched repos",len(repos),"matched",len(rows))
cats=["consistent","missing","understated","overstated","cross-restrictive","indeterminate","unsupported-assertion"]
def tab(sel):
    c=collections.Counter(r["agree"] for r in sel); n=len(sel)
    return {"n":n, **{k:{"k":c.get(k,0),"p":round(wilson(c.get(k,0),n)[0],4),"lo":round(wilson(c.get(k,0),n)[1],4),"hi":round(wilson(c.get(k,0),n)[2],4)} for k in cats}}
res={"n":len(rows),"by_upfam":{f:tab([r for r in rows if r["up_fam"]==f]) for f in sorted({r["up_fam"] for r in rows})},
     "by_dataset":{d:tab([r for r in rows if r["dataset"]==d]) for d in sorted({r["dataset"] for r in rows})}}
restr=[r for r in rows if r["up_fam"] in RESTRICTIVE or r["up_fam"]=="other-custom"]
res["restrictive_all"]=tab(restr)
res["understated_lic"]=collections.Counter(r["lic"] for r in restr if r["agree"]=="understated").most_common(10)
res["unsupported_lic"]=collections.Counter(r["lic"] for r in rows if r["agree"]=="unsupported-assertion").most_common(10)
def wshare(sel):
    tot=sum(r["dl"] for r in sel) or 1
    return {k:round(sum(r["dl"] for r in sel if r["agree"]==k)/tot,4) for k in cats}|{"total_dl":tot}
res["dl_weighted_restrictive"]=wshare(restr)
res["dl_weighted_unspec_mixed"]=wshare([r for r in rows if r["up_fam"] in ("unspecified","mixed-per-item")])
top1={}
for d in sorted({r["dataset"] for r in rows}):
    s=sorted([r for r in rows if r["dataset"]==d],key=lambda r:-r["dl"])[0]; top1[d]=(s["agree"],s["lic"],s["dl"])
res["top1"]=top1
res["restrictive_dl10"]=tab([r for r in restr if r["dl"]>=10])
res["C1_recall_restrictive"]=round(sum(r["fam"] in RESTRICTIVE for r in restr)/len(restr),4)
perm=[r for r in rows if r["up_fam"]=="permissive"]
res["C1_flag_perm"]=round(sum(r["fam"] in RESTRICTIVE for r in perm)/len(perm),4)
random.seed(20261224); res["audit_sample"]=[r["id"] for r in random.sample(rows,100)]
json.dump(res,open(os.path.join(OUT,"datasets_results.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1,default=list)
print(json.dumps({k:res[k] for k in ["n","restrictive_all","understated_lic","unsupported_lic","dl_weighted_restrictive","C1_recall_restrictive","C1_flag_perm"]},ensure_ascii=False,default=list))
for f,v in res["by_upfam"].items(): print(f,v["n"],{k:v[k]["p"] for k in cats})
for d,v in res["by_dataset"].items(): print(d[:28],v["n"],{k:v[k]["k"] for k in cats if v[k]["k"]})
