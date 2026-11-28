import dnfile, struct

UNITYSCRIPT = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll"

def method_code_bounds(pe, rva):
    if not rva: return None, None, None
    base = pe.get_offset_from_rva(rva)
    o = base - 8
    if o >= 0:
        chunk = pe.get_data(o, 8)
        code_size = struct.unpack_from("<I", chunk, 4)[0]
        if 0 < code_size <= 2048:
            return o, o+8, code_size
    for back in range(0, 64):
        o = base - back
        if o < 0: break
        chunk = pe.get_data(o, 8)
        if len(chunk) < 8: continue
        code_size = struct.unpack_from("<I", chunk, 4)[0]
        if code_size <= 0 or code_size > 2048: continue
        code_off = o + 8
        if code_off <= base < code_off + code_size:
            return o, code_off, code_size
    return None, None, None

pe = dnfile.dnPE(UNITYSCRIPT)

def dump_method(tn, mn):
    for trow in pe.net.mdtables.TypeDef:
        if str(trow.TypeName) != tn: continue
        for idx in trow.MethodList:
            m = idx.row
            if str(m.Name) != mn: continue
            hdr, code_off, sz = method_code_bounds(pe, m.Rva)
            il = pe.get_data(code_off, sz).hex() if code_off and sz else None
            print(f"{tn}.{mn} rva={m.Rva} hdr={hdr} code={code_off} sz={sz}")
            print(f"  full_il={il}")

for m in ['isLevelOpen','loadLevel','loadMenu','loadIntro','afterInit','setLoadPrefs','continueLoadingAfterRegister']:
    dump_method('Loader', m)
    dump_method('MainLoader', m)

for m in ['startTutorial','endTutorial','OnFirstLoad','OnLoadBegin','_onLoadBegin']:
    dump_method('Tutorial', m)

dump_method('EventSendMessage', 'InitMenuTutorial')
dump_method('MenuPoints', 'updatePoints')
dump_method('MenuPoints', 'setPointDisabled')
dump_method('MenuPoints', 'isNextLevel')
dump_method('MenuPoints', 'lastCompletedLevel')

# list all Loader methods
print('\n== Loader all ==')
for trow in pe.net.mdtables.TypeDef:
    if str(trow.TypeName) != 'Loader': continue
    for idx in trow.MethodList:
        m = idx.row
        n = str(m.Name)
        hdr, code_off, sz = method_code_bounds(pe, m.Rva)
        if not code_off: continue
        if any(k in n.lower() for k in ['level','open','lock','tutorial','intro','menu','load','zone','point','map']):
            il = pe.get_data(code_off, min(sz,80)).hex()
            print(f"  {n}: code={code_off} sz={sz} il={il}")
