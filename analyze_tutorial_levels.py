import dnfile, struct, os, re

ROOT = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war"
UNITYSCRIPT = os.path.join(ROOT, "apk_extracted", "assets", "bin", "Data", "Managed", "Assembly-UnityScript.dll")
FIRSTPASS = os.path.join(ROOT, "apk_extracted", "assets", "bin", "Data", "Managed", "Assembly-CSharp-firstpass.dll")

def method_code_bounds(pe, rva):
    base = pe.get_offset_from_rva(rva)
    for back in range(0, 48):
        o = base - back
        if o < 0: break
        chunk = pe.get_data(o, 8)
        if len(chunk) < 8: continue
        code_size = struct.unpack_from("<I", chunk, 4)[0]
        if code_size <= 0 or code_size > 8192: continue
        code_off = o + 8
        code = pe.get_data(code_off, min(code_size, 8))
        if not code: continue
        if code[0] in (0x00, 0x02, 0x03, 0x04, 0x06, 0x07, 0x16, 0x17, 0x18, 0x11, 0x12, 0x0a, 0x0b, 0x14, 0x15, 0x1f, 0x2a, 0x2b, 0x73, 0x28):
            return o, code_off, code_size
    return None, None, None

def dump_types(pe, path, type_filter=None, method_filter=None):
    print(f"\n######## {os.path.basename(path)} ########")
    for trow in pe.net.mdtables.TypeDef:
        tn = str(trow.TypeName)
        if type_filter and not type_filter(tn): continue
        methods = []
        for idx in trow.MethodList:
            m = idx.row
            n = str(m.Name)
            if method_filter and not method_filter(n, tn): continue
            hdr, code_off, sz = method_code_bounds(pe, m.Rva)
            methods.append((n, m.Rva, hdr, code_off, sz))
        if methods:
            print(f"\n== {tn} ==")
            for n, rva, hdr, code_off, sz in methods:
                il = ''
                if code_off and sz:
                    il = pe.get_data(code_off, min(sz, 24)).hex()
                print(f"  {n}: hdr={hdr} code={code_off} sz={sz} il={il}")

def type_name_match(tn):
    kws = ['tutorial','level','map','mission','chapter','campaign','world','unlock','lock','mainloader','menu','progress','stage','battle']
    t = tn.lower()
    return any(k in t for k in kws)

def method_name_match(n, tn):
    kws = ['tutorial','start','end','init','lock','unlock','open','available','passed','complete','level','map','mission','chapter','first','newplayer','show','skip','need']
    s = (n + tn).lower()
    return any(k in s for k in kws)

for path in [UNITYSCRIPT, FIRSTPASS]:
    pe = dnfile.dnPE(path)
    dump_types(pe, path, type_filter=type_name_match, method_filter=method_name_match)

# explicit types
print("\n######## EXPLICIT TYPES UnityScript ########")
pe = dnfile.dnPE(UNITYSCRIPT)
for want in ['Tutorial','MainLoader','MenuTutorial','TutorialTrigger','LevelManager','MapManager','Mission','Chapter','WorldMap','GameMap','LevelData','MapData','Campaign','Progress','PlayerProgress','LevelProgress','BattleMap','MenuMap']:
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) == want:
            print(f"\n== {want} ==")
            for idx in trow.MethodList:
                m = idx.row
                n = str(m.Name)
                hdr, code_off, sz = method_code_bounds(pe, m.Rva)
                il = pe.get_data(code_off, min(sz or 0, 32)).hex() if code_off and sz else ''
                print(f"  {n}: code={code_off} sz={sz} il={il}")
