import json, yt_dlp
P=["PL1w5Qizk-osNzAT8X-HDxN34ETE4xXxza","PLrFj0yz6EIKZIWEVeoJygEpAy5hnkXuSz","PL_Qimh-a0fImd-9YWZ9BCjtp7n9k5P1Io","PLu6kvOcKyoj62REftZWNo2V0c3rzq5mqJ","PLmo2PtgqT-63r_JYOAt9BSTUn6xK2lj2T","PLraJ5awQRf1dFif6GPLvJnsNu19DHrVNf","PLrFj0yz6EIKadz_ioWqGfjlrEwOaS-yRL","PLq8VsUYkoCBFUTaF2hhQ6PVfWe6tvo2Qm","PLCKqgHgCPTId62t3u6ok4z2TLZezjPiT-","PLDEjJcXyi3iXUyoGF6EHhsbuNBjv9BNYg","PLqkbOSXe4utCr6p6E0VbZdz83V27nlFTU","PLw7pGSDZ7iGTjgAoEUaTHEF_9QuVUaWNW","PLwI81MNK71tzoL9upUtNiqocrusw0UGkf","PL1MBCyPNG9k-BVHMk6NgDgCQRkHhHzLHI","PLJkDIVE1EKx8"]
SINGLE=["plhKQ05cKno"]
out=[];skipped=0;info_pl=[]
with yt_dlp.YoutubeDL({"extract_flat":True,"quiet":True,"ignoreerrors":True}) as y:
    for i,p in enumerate(P):
        d=y.extract_info("https://www.youtube.com/playlist?list="+p,download=False)
        if not d or "entries" not in d: info_pl.append((p,"FAILED",0)); continue
        n=0
        for e in d["entries"]:
            if not e or not e.get("id"): skipped+=1; continue
            t=e.get("title") or ""
            if t in ("[Private video]","[Deleted video]","Private video","Deleted video"): skipped+=1; continue
            n+=1
            out.append({"id":e["id"],"title_full":t,"channel":e.get("channel") or e.get("uploader") or "","views":e.get("view_count") or 0,"playlist":i+1,"playlist_title":d.get("title","")})
        info_pl.append((p,d.get("title",""),n))
with yt_dlp.YoutubeDL({"quiet":True,"ignoreerrors":True}) as y:
    for v in SINGLE:
        e=y.extract_info("https://www.youtube.com/watch?v="+v,download=False,process=False)
        if e: out.append({"id":v,"title_full":e.get("title",""),"channel":e.get("channel") or e.get("uploader") or "","views":e.get("view_count") or 0,"playlist":0,"playlist_title":"single"}); info_pl.append((v,"single video",1))
json.dump(out,open("raw_naats_all.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for x in info_pl: print(x)
print("total rows",len(out),"skipped",skipped,"unique ids",len({o['id'] for o in out}))
