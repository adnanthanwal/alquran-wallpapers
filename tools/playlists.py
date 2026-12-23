import json, yt_dlp
P=["PLBCb68AyduIwYUNJ4xkullgCM9PFt-KZ-","PLBCb68AyduIzSlkxnWZXK1TQ0Xi4r6uGx","PLdEGYUc1gO5TlSxatI1y3lTcFSbd-2t_u","PLC5sBCT12m0GjsouweAmgrdjKNm3lIb1Z","PLMw2OwVc-Fw1HYKTi1n6dGTAn1xixOgrj","PLb2LSkOQFqxCUDebG4mSl_LQUvrW8LskA"]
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
