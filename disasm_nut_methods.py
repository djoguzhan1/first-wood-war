import dnfile
path = r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll"
pe = dnfile.dnPE(path)
want = {"canSpent", "spent", "mining", "save", "get_wood", "set_wood", "earnNuts", "freeNuts"}
for trow in pe.net.mdtables.TypeDef:
    tn = str(trow.TypeName)
    for idx in trow.MethodList:
        m = idx.row
        if str(m.Name) not in want:
            continue
        print(f"=== {tn}.{m.Name} ===")
        try:
            body = m.body
        except Exception as e:
            print("body err", e)
            continue
        if body is None:
            print("no body")
            continue
        for ins in body.instructions:
            op = ins.opcode
            operand = ins.operand
            print(f"{ins.offset:04x} {op} {operand}")
