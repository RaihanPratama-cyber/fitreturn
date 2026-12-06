"""FitReturn: size guidance + Clothsy try-on orchestration.

Core logic is pure and testable. The Clothsy client reads its key from
CLOTHSY_API_KEY (never hardcode, never ship to browser) and falls back to a
deterministic mock so judges can run the full flow without credits.
"""
import hashlib, json, os, urllib.request

SIZES = ["XS","S","M","L","XL","XXL"]
# garment chest cm ranges (typical mens/unisex tee), ease target 6-10cm
CHART = {"XS":(84,90),"S":(90,96),"M":(96,102),"L":(102,108),"XL":(108,116),"XXL":(116,124)}

def recommend_size(chest_cm, fit="regular"):
    if not 60 <= chest_cm <= 160: raise ValueError("chest_cm out of range")
    ease = {"slim":4,"regular":8,"relaxed":12}[fit]
    target = chest_cm + ease
    for s,(lo,hi) in CHART.items():
        if lo <= target < hi:
            conf = 1 - abs(target-(lo+hi)/2)/((hi-lo)/2)*0.3
            return {"size":s,"target_garment_cm":target,"confidence":round(conf,3),
                    "between": target-lo < 1.5 or hi-target < 1.5}
    return {"size":"XXL" if target>=124 else "XS","target_garment_cm":target,
            "confidence":0.55,"between":True}

def return_risk(chest_cm, chosen_size, fit="regular", tried_on=False):
    rec = recommend_size(chest_cm, fit)
    dist = abs(SIZES.index(chosen_size)-SIZES.index(rec["size"]))
    risk = 0.08 + dist*0.22 + (0.10 if rec["between"] else 0)
    if tried_on: risk *= 0.45   # visual try-on cuts bracketing/returns
    return {"risk":round(min(risk,0.95),3),"recommended":rec["size"],
            "verdict":"LOW" if risk<0.2 else "MEDIUM" if risk<0.45 else "HIGH"}

def outfit_score(items):
    """items: list of dicts color_family, formality 0-5, worn_count."""
    if not items: return {"score":0,"notes":["empty outfit"]}
    fams = {i["color_family"] for i in items}
    form = [i["formality"] for i in items]
    spread = max(form)-min(form)
    score = 100 - max(0,len(fams)-3)*12 - spread*9
    notes=[]
    if len(fams)>3: notes.append("more than 3 colour families")
    if spread>2: notes.append("formality clash")
    if any(i.get("worn_count",0)==0 for i in items): notes.append("includes never-worn piece: try it on first")
    return {"score":max(0,score),"notes":notes or ["coherent outfit"]}

class ClothsyClient:
    """Real API when CLOTHSY_API_KEY set; deterministic mock otherwise.
    Consent gate: caller must assert consent=True and adult=True."""
    BASE = "https://clothsyai.fabricvton.com/docs/api/"
    def __init__(self, api_key=None):
        self.key = api_key or os.environ.get("CLOTHSY_API_KEY")
    def try_on(self, person_photo_ref, garment_ref, consent, adult):
        if not consent: raise PermissionError("consent required for person image")
        if not adult: raise PermissionError("minors not allowed")
        if not self.key:
            h = hashlib.sha256(f"{person_photo_ref}|{garment_ref}".encode()).hexdigest()[:12]
            return {"mode":"mock","result_ref":f"mock://tryon/{h}",
                    "note":"set CLOTHSY_API_KEY for live Clothsy generation"}
        req = urllib.request.Request(self.BASE, method="POST",
            data=json.dumps({"person":person_photo_ref,"garment":garment_ref}).encode(),
            headers={"Authorization":f"Bearer {self.key}","Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return {"mode":"live","response":json.loads(r.read())}

def demo():
    print("FitReturn demo (Try-On Commerce track)")
    rec = recommend_size(98,"regular"); print(" chest 98cm regular ->",rec)
    print(" risk choosing L, no try-on:",return_risk(98,"L"))
    print(" risk choosing M, after try-on:",return_risk(98,"M",tried_on=True))
    print(" outfit:",outfit_score([
        {"color_family":"navy","formality":3,"worn_count":5},
        {"color_family":"white","formality":3,"worn_count":2},
        {"color_family":"brown","formality":2,"worn_count":0}]))
    c=ClothsyClient(api_key=None)
    print(" try-on:",c.try_on("consented-adult-photo","garment-tee-01",consent=True,adult=True))

if __name__=="__main__": demo()
