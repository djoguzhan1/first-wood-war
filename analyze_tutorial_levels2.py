import dnfile, struct, os

UNITYSCRIPT = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll"

def method_code_bounds(pe, rva):
    if not rva: return None, None, None
    base = pe.get_offset_from_rva(rva)
    for back in range(0, 64):
        o = base - back
        if o < 0: break
        chunk = pe.get_data(o, 8)
        if len(chunk) < 8: continue
        code_size = struct.unpack_from("<I", chunk, 4)[0]
        if code_size <= 0 or code_size > 2048: continue
        code_off = o + 8
        if code_off > base: continue
        if code_off + code_size < base: continue
        if base < code_off or base >= code_off + code_size: continue
        return o, code_off, code_size
    # fallback: header immediately before rva
    o = base - 8
    if o >= 0:
        chunk = pe.get_data(o, 8)
        code_size = struct.unpack_from("<I", chunk, 4)[0]
        if 0 < code_size <= 2048:
            return o, o+8, code_size
    return None, None, None

pe = dnfile.dnPE(UNITYSCRIPT)

def list_type(tn):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != tn: continue
        print(f"\n== {tn} ==")
        for idx in trow.MethodList:
            m = idx.row
            n = str(m.Name)
            hdr, code_off, sz = method_code_bounds(pe, m.Rva)
            il = ''
            if code_off and sz:
                il = pe.get_data(code_off, min(sz, 48)).hex()
            print(f"  {n}: rva={m.Rva} hdr={hdr} code={code_off} sz={sz}")
            if il: print(f"    il={il}")

for tn in ['Tutorial','MainLoader','MenuPoints','Maps','MapsConfig','LoadMenu','MenuTutorial','MenuTutorialTrigger','LevelInfo','StartLevel','MapItem','MapItemConfig']:
    list_type(tn)

print('\n== Methods matching keywords ==')
kws = ('tutorial','starttutorial','endtutorial','islevel','openzone','locked','unlock','lastcompleted','onfirstload','startloading','afterinit','inittutorial','tutorialkey','showtutorial','needpermissions')
for trow in pe.net.mdtables.TypeDef:
    tn = str(trow.TypeName)
    for idx in trow.MethodList:
        m = idx.row
        n = str(m.Name)
        key = (tn + '.' + n).lower()
        if not any(k in key for k in kws): continue
        hdr, code_off, sz = method_code_bounds(pe, m.Rva)
        if not code_off: continue
        il = pe.get_data(code_off, min(sz or 0, 64)).hex()
        print(f"{tn}.{n}: hdr={hdr} code={code_off} sz={sz} il={il}")
