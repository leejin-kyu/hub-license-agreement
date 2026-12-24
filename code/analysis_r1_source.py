import json, os, re, collections
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
st=json.load(open(B+os.sep+os.path.join("data","raw","datasets_source_tags_r1.json"),encoding="utf-8"))["source_datasets"]
D=json.load(open(B+os.sep+os.path.join("results","datasets_coded.json"),encoding="utf-8"))
reg=json.load(open(B+os.sep+os.path.join("data","raw","upstream_datasets.json"),encoding="utf-8"))
REST={"non-commercial","share-alike","no-derivatives","other-custom"}
al={d["canonical_name"]:[a.lower().replace("_","-") for a in d["aliases"]] for d in reg}
res={}
for name,sel in [("all_matched",D),("restrictive",[r for r in D if r["up_fam"] in REST])]:
    known=[st[r["id"]] for r in sel if r["id"] in st]
    has=[t for t in known if t]
    vals=collections.Counter(v.split(":",1)[1] for t in has for v in t)
    spec=[t for t in has if any(v.split(":",1)[1]!="original" for v in t)]
    ok=0
    for r in sel:
        vv=" ".join(v.split(":",1)[1].lower().replace("_","-") for v in (st.get(r["id"]) or []))
        if vv and any(re.search(r"(^|[^a-z0-9])"+re.escape(a)+r"($|[^a-z0-9])", vv) for a in al[r["dataset"]]): ok+=1
    res[name]={"n":len(sel),"n_found_in_requery":len(known),"with_source_datasets":len(has),"share":round(len(has)/len(sel),4),"names_a_source_other_than_original":len(spec),"resolves_to_matched_upstream":ok,"top_values":vals.most_common(8)}
r1=json.load(open(os.path.join(B,"results","r1_robustness.json"),encoding="utf-8")); r1["source_datasets"]=res
json.dump(r1,open(os.path.join(B,"results","r1_robustness.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1))
