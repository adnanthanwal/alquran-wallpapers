import json, yt_dlp
P=["PLHCXqCZ-xLaLSxxUr82XvWmqDlwXISj2_","PLXelo2Q-ODDaJULnY-LdFdiqO54V0d-LK","PLmiOOBvBX5zYGyot1fneoiytq7BJktuKz","PLL_BjJeBt9lXd3woRMNL8v_iRSyeaaA6N","PL2NaFeMcw9nu-_cvkeAIMVoNk1JXtjTir","PLO15TZ9Sb_1Xzxy7H_3mD1GatHh7uSNEK","PLm43Og-DW4nEc72YX7BPGDi5mrd-EVgSQ","PLAeqtdAEYGOQdY2UtWle15W5vtFoI1wtA","PL_UaBDPgTHJp-NjSE9TzQruH3iZfiObA9"]
SINGLE=[]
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
import urllib.request, urllib.parse
for v in SINGLE:
    try:
        u="https://www.youtube.com/oembed?format=json&url="+urllib.parse.quote("https://www.youtube.com/watch?v="+v,safe="")
        e=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20))
        out.append({"id":v,"title_full":e.get("title",""),"channel":e.get("author_name",""),"views":0,"playlist":0,"playlist_title":"single"}); info_pl.append((v,"single video",1))
    except Exception as ex:
        info_pl.append((v,"single FAILED "+str(ex),0))
json.dump(out,open("raw_naats_all.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for x in info_pl: print(x)
print("total rows",len(out),"skipped",skipped,"unique ids",len({o['id'] for o in out}))
