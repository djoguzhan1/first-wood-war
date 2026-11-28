import zipfile, re
obb = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\xapk\Android\obb\com.motion.firstwoodwar.strategy.castle.tower.defense\main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
with zipfile.ZipFile(obb) as z:
    data = z.read("assets/bin/Data/sharedassets4.assets.split10")
# lines with nut/Nut/meşe/oak in localization keys
for pat in [r"nut", r"Nut", r"meşe", r"Meşe", r"Oak", r"wood", r"resource"]:
    pass
text = data.decode("utf-8", errors="ignore")
for line in text.split("\n"):
    if any(k in line.lower() for k in ["nut", "meşe", "oakbark", "meşekabuğu", "acorn", "palamut", "wood spent", "nuts spent"]):
        if "=" in line or "." in line:
            print(line.strip()[:200])
