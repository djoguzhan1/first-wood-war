import zipfile, re
obb = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\xapk\Android\obb\com.motion.firstwoodwar.strategy.castle.tower.defense\main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
target = "assets/bin/Data/sharedassets4.assets.split10"
meshe = "meşe".encode("utf-8")
pal = "palamut".encode("utf-8")
with zipfile.ZipFile(obb) as z:
    data = z.read(target)
    print("File size:", len(data))
    for term in ["Meşe", "meşe", "Palamut", "palamut", "Acorn", "acorn", "Oak", "Wood"]:
        t = term.encode("utf-8")
        idx = 0
        while True:
            i = data.find(t, idx)
            if i == -1:
                break
            ctx = data[max(0,i-80):i+len(t)+120]
            print("---", term, "at", i)
            print(ctx.decode("utf-8", errors="replace"))
            idx = i + 1

# scan all OBB for Meşe and palamut utf-8
terms = ["Meşe", "meşe", "Palamut", "palamut", "Acorn", "acorn"]
with zipfile.ZipFile(obb) as z:
    for term in terms:
        t = term.encode("utf-8")
        files = []
        for n in z.namelist():
            d = z.read(n)
            if t in d:
                files.append((n, d.count(t)))
        print(term, "files:", len(files))
        for n,c in files[:20]:
            print(" ", c, n)
