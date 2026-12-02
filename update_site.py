"""Reads catalog.xlsx, compresses photos, builds data.json.
Usage:  python update_site.py          (build only)
        python update_site.py --push   (build, then git add/commit/push)"""

import json, os, subprocess, sys
import pandas as pd
from PIL import Image, ImageOps

RAW, OUT, MAX_W = "raw_images", "assets/images", 900
EXTS = (".jpg", ".jpeg", ".png", ".webp")

def compress():
    os.makedirs(OUT, exist_ok=True)
    done = 0
    for f in os.listdir(RAW):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in EXTS: continue
        dest = os.path.join(OUT, stem + ".jpg")
        src = os.path.join(RAW, f)
        if os.path.exists(dest) and os.path.getmtime(dest) >= os.path.getmtime(src): continue
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        if im.width > MAX_W: im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
        im.save(dest, "JPEG", quality=78, optimize=True, progressive=True)
        done += 1
    print(f"Images: {done} new/updated.")

def clean(v):
    return "" if pd.isna(v) else str(v).strip()

def build():
    if not os.path.exists("catalog.xlsx"): sys.exit("catalog.xlsx not found. Run setup_excel.py first.")
    x = pd.read_excel("catalog.xlsx", sheet_name=None, dtype=str)
    biz = {clean(r["key"]): clean(r["value"]) for _, r in x["Business_Info"].iterrows() if clean(r["key"])}
    for k in ("open_hour", "close_hour"): biz[k] = float(biz.get(k, 10 if k == "open_hour" else 19))

    products = []
    for _, r in x["Products"].iterrows():
        if not clean(r["name"]): continue
        img = clean(r.get("image")); br = clean(r.get("brochure"))
        img_path = f"{OUT}/{img}.jpg" if img and os.path.exists(f"{OUT}/{img}.jpg") else ""
        if img and not img_path: print(f"  ! Photo '{img}' not found for {r['name']} (put it in raw_images/)")
        products.append({
            "id": clean(r["id"]), "name": clean(r["name"]), "category": clean(r["category"]) or "Commercial",
            "brand": clean(r["brand"]), "image": img_path,
            "specs": [clean(r[f"spec{i}"]) for i in range(1, 5) if clean(r.get(f"spec{i}"))],
            "brochure": br if br.startswith("http") or not br else f"brochures/{br}",
            "in_stock": clean(r.get("in_stock")).lower() != "no",
        })
    brands = [{"name": clean(r["name"]), "logo": clean(r.get("logo"))} for _, r in x["Brands"].iterrows() if clean(r["name"])]

    # pillars, testimonials and chat live in data.json itself; keep whatever is already there
    old = json.load(open("data.json", encoding="utf-8")) if os.path.exists("data.json") else {}
    data = {"business": biz, "brands": brands, "products": products,
            "pillars": old.get("pillars", []), "testimonials": old.get("testimonials", []), "chat": old.get("chat", {})}
    with open("data.json", "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"data.json written: {len(brands)} brands, {len(data['pillars'])} pillars, {len(data['chat'].get('faqs', []))} chat answers.")

def push():
    for cmd in (["git", "add", "-A"], ["git", "commit", "-m", "Update catalog"], ["git", "push"]):
        subprocess.run(cmd)

if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    compress(); build()
    if "--push" in sys.argv: push()

