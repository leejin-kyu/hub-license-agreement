# -*- coding: utf-8 -*-
"""R1 post hoc: re-query Hub dataset search for the same 59 aliases and keep source_datasets tags (dropped in the first collection)."""
import json, os, re, urllib.request, time
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=os.path.join(HERE,"..","data","raw")
src=open(os.path.join(HERE,"analysis_datasets.py"),encoding="utf-8").read()
SEARCHED=eval(re.search(r"SEARCHED=(\[.*?\])",src,re.S).group(1))
out={}
for q in SEARCHED:
    url=f"https://huggingface.co/api/datasets?search={q}&limit=1000&sort=downloads&direction=-1"
    pages=0
    while url and pages<20:
        req=urllib.request.Request(url,headers={"User-Agent":"research-metadata-study"})
        with urllib.request.urlopen(req,timeout=60) as r:
            data=json.load(r); link=r.headers.get("Link","")
        for d in data:
            out[d["id"]]=[t for t in d.get("tags",[]) if t.startswith("source_datasets:")]
        m=re.search(r'<([^>]+)>;\s*rel="next"',link); url=m.group(1) if m else None; pages+=1
        time.sleep(0.3)
json.dump({"collected":time.strftime("%Y-%m-%dT%H:%M:%S"),"n":len(out),"source_datasets":out},open(os.path.join(RAW,"datasets_source_tags_r1.json"),"w",encoding="utf-8"))
print("repos",len(out),"with tag",sum(bool(v) for v in out.values()))
