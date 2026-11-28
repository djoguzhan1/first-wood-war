"""First Wood War v2.4 - Nut (fındık) currency analysis and patch offset finder."""
import dnfile, struct, os, zipfile, re

ROOT = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war"
APK_MANAGED = os.path.join(ROOT, "apk_extracted", "assets", "bin", "Data", "Managed")
UNITYSCRIPT = os.path.join(APK_MANAGED, "Assembly-UnityScript.dll")
FIRSTPASS = os.path.join(APK_MANAGED, "Assembly-CSharp-firstpass.dll")
OBB = os.path.join(
    ROOT, "xapk", "Android", "obb",
    "com.motion.firstwoodwar.strategy.castle.tower.defense",
    "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb",
)

def method_code_bounds(pe, rva):
    """Unity Mono / UnityScript often uses 8-byte method header before IL."""
    base = pe.get_offset_from_rva(rva)
    for back in range(0, 48):
        o = base - back
        if o < 0:
            break
        chunk = pe.get_data(o, 8)
        if len(chunk) < 8:
            continue
        code_size = struct.unpack_from("<I", chunk, 4)[0]
        if code_size <= 0 or code_size > 8192:
            continue
        code_off = o + 8
        code = pe.get_data(code_off, min(code_size, 8))
        if not code:
            continue
        if code[0] in (0x00, 0x02, 0x03, 0x04, 0x06, 0x07, 0x16, 0x17, 0x18, 0x11, 0x12, 0x0a, 0x0b):
            return o, code_off, code_size
    return None, None, None

def list_type_methods(pe, type_name, name_filter=None):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != type_name:
            continue
        for idx in trow.MethodList:
            m = idx.row
            n = str(m.Name)
            if name_filter and not name_filter(n):
                continue
            hdr, code_off, sz = method_code_bounds(pe, m.Rva)
            print(f"  {n}: rva={m.Rva} hdr_off={hdr} code_off={code_off} size={sz}")
            if code_off:
                sample = pe.get_data(code_off, min(sz, 32))
                print(f"    il_hex={sample.hex()}")

def main():
    print("=== Assembly-UnityScript.dll ===")
    pe = dnfile.dnPE(UNITYSCRIPT)
    for tn in ("PlayerResources", "Shop", "MainLoader", "ShopMain", "ResourceType"):
        print(f"-- {tn} --")
        if tn == "ResourceType":
            for trow in pe.net.mdtables.TypeDef:
                if str(trow.TypeName) != tn:
                    continue
                for idx in trow.FieldList:
                    print(f"  enum {idx.row.Name}")
        else:
            list_type_methods(
                pe, tn,
                lambda n: any(k in n.lower() for k in (
                    "nut", "wood", "gold", "gem", "spent", "resource", "money", "jail", "save", "buy", "earn", "free"
                )),
            )

    print("\n=== Patch candidates (PlayerResources) ===")
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != "PlayerResources":
            continue
        for idx in trow.MethodList:
            m = idx.row
            n = str(m.Name)
            if n not in ("canSpent", "spent", "get_wood", "set_wood"):
                continue
            hdr, code_off, sz = method_code_bounds(pe, m.Rva)
            print(f"{n}: header_file_offset={hdr}, code_file_offset={code_off}, il_bytes={sz}")
            if code_off and sz:
                print(f"  current={pe.get_data(code_off, sz).hex()}")

    print("\n=== PlayerPrefsExt (firstpass) ===")
    pe2 = dnfile.dnPE(FIRSTPASS)
    list_type_methods(
        pe2, "PlayerPrefsExt",
        lambda n: any(k in n.lower() for k in ("hack", "secure", "int", "save")),
    )

    print("\n=== OBB string hits (nuts) ===")
    if os.path.isfile(OBB):
        with zipfile.ZipFile(OBB) as z:
            for n in z.namelist():
                if z.getinfo(n).file_size > 5_000_000:
                    continue
                data = z.read(n)
                if b"Get10nuts" in data or b"BuyNuts" in data or b"HeroFreeNuts" in data:
                    print(n, z.getinfo(n).file_size)

if __name__ == "__main__":
    main()
