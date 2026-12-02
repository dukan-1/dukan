# One-off: look up each barcode in the free open product databases (Open Beauty / Food / Products Facts)
# and keep the front photo where one exists, with its licence.
import json, urllib.request, os, time
H = {"User-Agent": "fcs-store-photo-lookup/1.0 (one-off; github.com/dukan-1/dukan)"}
os.makedirs("media-export/obf", exist_ok=True)
found = {}
for bc in json.load(open(".github/barcodes.json")):
    for host in ("world.openbeautyfacts.org", "world.openfoodfacts.org", "world.openproductsfacts.org"):
        try:
            req = urllib.request.Request("https://%s/api/v2/product/%s.json?fields=product_name,brands,image_front_url,image_url" % (host, bc), headers=H)
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.load(r)
        except Exception as ex:
            time.sleep(0.4); continue
        p = d.get("product") or {}
        url = p.get("image_front_url") or p.get("image_url")
        if d.get("status") == 1 and url:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
                    open("media-export/obf/%s.jpg" % bc, "wb").write(r.read())
                found[bc] = {"host": host, "name": p.get("product_name", ""), "brands": p.get("brands", ""), "url": url}
            except Exception:
                pass
            break
        time.sleep(0.35)
json.dump(found, open("media-export/obf.json", "w"), ensure_ascii=False, indent=0)
print("barcodes", len(json.load(open(".github/barcodes.json"))), "found", len(found))
