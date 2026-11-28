import zipfile, re, os
obb = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\xapk\Android\obb\com.motion.firstwoodwar.strategy.castle.tower.defense\main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
keywords = [b"acorn", b"Acorn", b"palamut", b"Palamut", b"oakwood", b"OakWood", "meşe".encode("utf-8"), "Meşe".encode("utf-8")]
exact_hits = []
with zipfile.ZipFile(obb) as z:
    for n in z.namelist():
        try:
            data = z.read(n)
        except:
            continue
        for kw in keywords:
            if kw in data:
                exact_hits.append((n, kw.decode("utf-8", "replace"), data.count(kw)))
print("Exact keyword hits in OBB:", len(exact_hits))
for h in exact_hits[:50]:
    print(h)

utf16_hits = []
with zipfile.ZipFile(obb) as z:
    for n in z.namelist():
        if z.getinfo(n).file_size > 20_000_000:
            continue
        data = z.read(n)
        for term in ["acorn", "palamut", "meşe", "oak"]:
            t16 = term.encode("utf-16-le")
            if t16 in data:
                utf16_hits.append((n, term, "utf16"))
        for term in ["acorn", "palamut", "meşe"]:
            t8 = term.encode("utf-8")
            if t8 in data:
                utf16_hits.append((n, term, "utf8"))
print("UTF hits:", len(utf16_hits))
for h in utf16_hits[:40]:
    print(h)

apk_root = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted"
managed = os.path.join(apk_root, "assets", "bin", "Data", "Managed")
for fn in os.listdir(managed):
    if not fn.endswith(".dll"):
        continue
    data = open(os.path.join(managed, fn), "rb").read()
    for kw in keywords:
        if kw in data:
            print("APK DLL hit:", fn, kw.decode("utf-8","replace"))
