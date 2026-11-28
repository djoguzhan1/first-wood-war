import zipfile, os, re
obb = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\xapk\Android\obb\com.motion.firstwoodwar.strategy.castle.tower.defense\main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
apk_root = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted"
meshe = "meşe".encode("utf-8")

with zipfile.ZipFile(obb) as z:
    fn_hits = [n for n in z.namelist() if re.search(r"acorn|oak|palamut|mese|meşe", n, re.I)]
    print("OBB path matches:", len(fn_hits))
    for n in fn_hits[:40]:
        print(n)

word_re = re.compile(r"(?i)(acorn|oakwood|oak_tree|oaktree|palamut|meşe)")

def csharp_strings(path):
    data = open(path, "rb").read()
    tokens = re.findall(rb"[A-Za-z][A-Za-z0-9_]{2,50}", data)
    hits = []
    for st in tokens:
        try:
            s = st.decode("utf-8")
        except:
            continue
        if word_re.search(s):
            hits.append(s)
        low = s.lower()
        if "acorn" in low or "palamut" in low:
            hits.append(s)
        if low.startswith("oak") and "oakley" not in low:
            hits.append(s)
    return sorted(set(hits))

dlls = [
    "assets/bin/Data/Managed/Assembly-CSharp.dll",
    "assets/bin/Data/Managed/Assembly-CSharp-firstpass.dll",
    "assets/bin/Data/Managed/T4MScripts.dll",
]
for rel in dlls:
    fp = os.path.join(apk_root, rel.replace("/", os.sep))
    if os.path.isfile(fp):
        h = csharp_strings(fp)
        print("DLL", rel, "hits", len(h))
        for s in h[:60]:
            print(" ", s)

wood_re = re.compile(rb"[A-Za-z][A-Za-z0-9_]{2,50}")
cs = open(os.path.join(apk_root, "assets/bin/Data/Managed/Assembly-CSharp.dll"), "rb").read()
wood_strings = sorted(set(s.decode("utf-8", "replace") for s in wood_re.findall(cs) if any(k in s.lower() for k in [b"wood", b"tree", b"oak", b"acorn", b"palamut"])))
print("--- Assembly-CSharp wood/tree/oak/acorn/palamut tokens ---")
for s in wood_strings[:120]:
    print(s)

obb_content_hits = []
with zipfile.ZipFile(obb) as z:
    for n in z.namelist():
        info = z.getinfo(n)
        if info.file_size > 3_000_000:
            continue
        data = z.read(n)
        low = data.lower()
        keys = [b"acorn", b"palamut", b"oakwood", b"oak_tree", meshe]
        if not any(k in low for k in keys):
            if b"oak" in low and b"oakley" not in data:
                pass
            else:
                continue
        for m in re.finditer(rb"[A-Za-z0-9_\-]{2,40}", data):
            s = m.group(0).decode("ascii", "ignore")
            if re.search(r"(?i)acorn|palamut|oakwood|oak_tree|^oak$|meşe", s):
                obb_content_hits.append((n, s))

print("OBB content keyword tokens:", len(obb_content_hits))
for n,s in obb_content_hits[:80]:
    print(n, "->", s)

with zipfile.ZipFile(obb) as z:
    print("OBB total entries:", len(z.namelist()))
    top = {}
    for n in z.namelist():
        p = n.split("/")
        key = "/".join(p[:3]) if len(p)>=3 else n
        top[key] = top.get(key, 0) + 1
    print("OBB top prefixes:")
    for k,v in sorted(top.items(), key=lambda x:-x[1])[:25]:
        print(f"  {v:5} {k}")
    special = [n for n in z.namelist() if "assets/bin/Data/" in n and len(n.split("/")[-1]) < 40]
    print("Named Data files:", len(special))
    for n in sorted(special):
        print(f"  {z.getinfo(n).file_size:>10} {n}")
