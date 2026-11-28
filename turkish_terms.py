import zipfile, re
obb = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\xapk\Android\obb\com.motion.firstwoodwar.strategy.castle.tower.defense\main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
terms = ["Meşekabuğu", "meşekabuğu", "kabuk", "Palamut", "palamut", "Acorn", "acorn", "Nut", "nuts", "Oakbark", "oakbark", "Meşe"]
with zipfile.ZipFile(obb) as z:
    for term in terms:
        t = term.encode("utf-8")
        hits = []
        for n in z.namelist():
            if t in z.read(n):
                hits.append(n)
        print(term, len(hits))
        for n in hits[:15]:
            print(" ", n)

# pull Turkish map strings block
target = "assets/bin/Data/sharedassets4.assets.split10"
data = open(obb.replace("main.53","main.53"), "rb") if False else None
with zipfile.ZipFile(obb) as z:
    data = z.read(target)
for m in re.finditer(r"config\.maps\.\d+\.title = .*".encode("utf-8"), data):
    print(m.group(0).decode("utf-8"))
