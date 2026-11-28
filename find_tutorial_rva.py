import dnfile, struct

UNITYSCRIPT = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll"
FIRSTPASS = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed\Assembly-CSharp-firstpass.dll"

def bounds_at_rva(pe, rva):
    fo = pe.get_offset_from_rva(rva)
    print(f"  rva {rva} -> file offset {fo}")
    for delta in [-8,-16,-24,-32,-40,-48,-56,-64]:
        o = fo + delta
        if o < 0: continue
        chunk = pe.get_data(o, 12)
        sz = struct.unpack_from('<I', chunk, 4)[0] if len(chunk)>=8 else 0
        if 0 < sz <= 2048:
            print(f"    cand hdr@{o} sz={sz} first_bytes={pe.get_data(o+8, min(sz,16)).hex()}")

pe = dnfile.dnPE(UNITYSCRIPT)
print('Tutorial.startTutorial')
bounds_at_rva(pe, 80984)
print('Tutorial.endTutorial')
bounds_at_rva(pe, 80804)
print('Tutorial.OnFirstLoad')
bounds_at_rva(pe, 80736)

# firstpass tutorial methods
pe2 = dnfile.dnPE(FIRSTPASS)
for trow in pe2.net.mdtables.TypeDef:
    tn = str(trow.TypeName)
    if 'tutorial' not in tn.lower() and tn not in ('ShopMain','MenuUnlockUnit'): continue
    print(f'\nType {tn}')
    for idx in trow.MethodList:
        m = idx.row
        n = str(m.Name)
        if 'tutorial' in n.lower() or 'lock' in n.lower():
            fo = pe2.get_offset_from_rva(m.Rva)
            print(f'  {n} rva={m.Rva} fo={fo}')

# search showTutorialLock get/set in firstpass
for trow in pe2.net.mdtables.TypeDef:
    tn = str(trow.TypeName)
    for idx in trow.MethodList:
        m = idx.row
        n = str(m.Name)
        if 'showTutorial' in n or 'TutorialLock' in n or 'MenuTutorial' in n:
            fo = pe2.get_offset_from_rva(m.Rva)
            o = fo - 8
            sz = struct.unpack_from('<I', pe2.get_data(o,8), 4)[0] if o>=0 else 0
            il = pe2.get_data(o+8, min(sz,32)).hex() if 0<sz<500 else ''
            print(f'{tn}.{n}: code={o+8} sz={sz} il={il}')
