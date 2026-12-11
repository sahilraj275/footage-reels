"""Search-demand research for captions: public YouTube + Google autocomplete (India, English/Hinglish) for each reel's
seed phrases. Only song names / lyric lines are sent. Output: reports/seo/suggest_<date>.json
usage: python engine/seo_suggest.py [ReelKey ...]   (keys = only those reels, merged into today's file)"""
import json, time, urllib.parse, urllib.request, datetime, os, sys
SEEDS = {
 "BaarishMeinPhir": ["thehro na palkon pe boondon si tum", "boondon ki aadat hai behko na tum", "thehri jo palkon pe khwahish ho tum", "keh do na tum aankhon se tum", "saansein ye kyun chale na chale na", "baarish mein phir vocals"],
 "WohBaharein": ["woh baharein woh chandni raatein", "wo baharein wo chandni ratein", "humne ki thi jo pyar ki baatein", "un nazaron ki yaad aayegi", "jab khayalon mein mujhko paoge", "jab khayalon mein mujhko laoge", "tum mujhe yun bhula na paoge", "woh chandni raatein cover"],
 "TereBadleMainRoLeta": ["tere badle main ro leta", "tere badle mein ro leta", "mere badle tu hans leti", "khushi se apni aankhon ko", "main ashkon mein bhigo leta", "main ashkon se bhigo leta", "mujhe ae kaash tera dard saara mil gaya hota", "mujhe teri mohabbat ka sahara"],
 "NewPunjabi": ["baagan vichon main tode", "baagan vichon tode tere layi gulab", "tere layi gulab ve", "main te bas kehnda rehnda aap janab ve", "aap janab ve", "aap janaab ve song", "taareyan ton vi sohna", "tariyan ton vi sohna", "tere warga koi na hona", "jinna dassi mainu pyar karna", "main te chum lawan rahvan nu", "jithon ikk vaari langhe tusi", "gulab ve song"],
 "AashiqDil": ["mujh mein woh aise jaise jaan", "mujhme wo aise jaise jaan", "gire barsaat mein pani jaise", "gire barsat me pani jaise koi kahani jaise", "koi kahani jaise", "dil se ho dil tak jo bayan", "aashiq dil tera purana hai ye", "ashiq dil tera purana hai", "deewana deewana samjhe na", "diwana diwana samjhe na song"],
 "IshqMohabbat": ["ishq mohabbat tumse hui", "ishq mohabbat tumse hui lyrics", "kis tarah ishq mohabbat tumse hui", "dil ka khasara mera hua", "ek tarfa tha pyar mera", "maine kabhi socha na tha", "tootega dil har dafa", "toota hai dil har dafa", "ishq muhabbat tum se hui song"],
}
def sug(q, ds):
    u = ("https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=in&q=" + urllib.parse.quote(q)
         + (f"&ds={ds}" if ds else ""))
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=10) as r:
            return json.loads(r.read().decode("utf-8", "replace"))[1]
    except Exception as e:
        return [f"ERR {e}"]
ONLY = sys.argv[1:]
p = os.path.join(os.path.dirname(__file__), "..", "reports", "seo", f"suggest_{datetime.date.today()}.json")
out = json.load(open(p, encoding="utf-8")) if ONLY and os.path.exists(p) else {}
for k, qs in SEEDS.items():
    if ONLY and k not in ONLY:
        continue
    out[k] = {q: {"youtube": sug(q, "yt"), "google": sug(q, "")} for q in qs}
    time.sleep(0.3)
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items():
    if ONLY and k not in ONLY:
        continue
    print("##", k)
    for q, r in v.items():
        print(f"  [{q}] YT:", " | ".join(r["youtube"][:8]))
        print(f"  {'':{len(q)+2}} G :", " | ".join(r["google"][:6]))
