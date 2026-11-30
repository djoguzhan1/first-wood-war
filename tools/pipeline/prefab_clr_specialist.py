#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — UZM-B (`sharedassets9`, Prefab & CLR/IL Specialist).

Responsibilities:
  1. BLOKER #4 (`19-2` İskeletron & `19-5` İskelet Tazı `UnitMain.setupMaterialsAuto = 1`):
     - Targets:
       * `prefabs/units/branch6/unit0` (`2c8132e529e96b94dbfb0e71635684d3`, `UnitMain` `PID=129`,
         `MaterialChanger` `PID=154`, `13` `MaterialChange` parts)
       * `prefabs/units/branch6/unit3` (`435cd86d485ce0b4ebd9d16ccfd6803e`, `UnitMain` `PID=125`,
         `MaterialChanger` `PID=139`, `12` `MaterialChange` parts)
     - Binary & TypeTree proof (`Unity 4.3.3f1`):
       * `MonoBehaviour` header is `24` bytes (`m_GameObject` 8B, `m_Enabled` 4B aligned,
         `m_Script` 8B, `m_Name` empty string 4B).
       * Script payload (`UnitCommon` -> `UnitMain`) places `public bool setupMaterialsAuto`
         at payload `+40` -> exact raw byte offset `64` (`rb[64]`, 4-byte aligned `rb[64:68]`).
       * Verified against both `branch0/unit0` (`8ce4e54ef31a5446d982b749be9672ad:135`, `rb[64]==1`)
         and `TypeTreeGenerator("4.3.3f1")` (`Assembly-UnityScript` `UnitMain` + `MaterialChanger`),
         confirming `setupMaterialsAuto = True` mutates exclusively `rb[64]: 0 -> 1`.
  2. BLOKER #2 (`sharedassets9.assets:31` `atlas0` Eclipse Preservation Validator):
     - `verify_sa9_atlas0_eclipse(sf_sa9_or_bytes) -> dict`:
       Verifies `PathID = 31` (`atlas0`) has `m_TextureFormat == 4` (`RGBA32`),
       `m_IsReadable == False`, and `0.000%` (`0` pixels) of vanilla neon green
       (`G > 170 and R < 140 and B < 45`) across all opaque pixels (`A > 128`).
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import UnityPy
from UnityPy.enums import TextureFormat
from UnityPy.helpers import TypeTreeHelper
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator, TypeTreeNode
from UnityPy.streams.EndianBinaryReader import EndianBinaryReader

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pipeline.obb_pipeline import resolve_default_obb

DEFAULT_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
UNITY_VERSION = "4.3.3f1"

# Exact Unity 4.3.3f1 UnitMain MonoBehaviour raw byte offset of `public bool setupMaterialsAuto`:
#   0..8   : PPtr<GameObject> m_GameObject (8 B)
#   8..12  : UInt8 m_Enabled + 3 B align   (4 B)
#   12..20 : PPtr<MonoScript> m_Script     (8 B)
#   20..24 : string m_Name (len=0)         (4 B)
#   --- 24 B MonoBehaviour header ---
#   24..28 : int lastHitOwnerId            (4 B, UnitCommon)
#   28..32 : bool worker + 3 B align       (4 B)
#   32..40 : PPtr<Object> workerVillage    (8 B)
#   40..48 : PPtr<Object> workerWeapon     (8 B)
#   48..56 : PPtr<Object> workerLog        (8 B)
#   56..60 : float auraSpeed               (4 B)
#   60..64 : float auraDamage              (4 B)
#   64..68 : bool setupMaterialsAuto       (4 B aligned -> rb[64])
UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET = 64

BRANCH0_UNIT0_REFERENCE = {
    "label": "branch0/unit0",
    "rm_key": "prefabs/units/branch0/unit0",
    "guid": "8ce4e54ef31a5446d982b749be9672ad",
    "unit_main_pid": 135,
    "material_changer_pid": 151,
    "expected_raw_len": 488,
}

SKELETON_PREFAB_SPECS: tuple[dict[str, Any], ...] = (
    {
        "id": "19-2_Skeletron",
        "rm_key": "prefabs/units/branch6/unit0",
        "guid": "2c8132e529e96b94dbfb0e71635684d3",
        "unit_main_pid": 129,
        "material_changer_pid": 154,
        "expected_mc_items": 13,
        "expected_raw_len": 496,
    },
    {
        "id": "19-5_SkeletonHound",
        "rm_key": "prefabs/units/branch6/unit3",
        "guid": "435cd86d485ce0b4ebd9d16ccfd6803e",
        "unit_main_pid": 125,
        "material_changer_pid": 139,
        "expected_mc_items": 12,
        "expected_raw_len": 488,
    },
)

SA9_ATLAS0_PATH_ID = 31
SA9_ATLAS0_NAME = "atlas0"

_TYPETREE_CACHE: dict[tuple[str, str], TypeTreeNode] = {}


def _read_obb_entry_from_zip(obb_path: Path, fname: str) -> bytes:
    rel = f"assets/bin/Data/{fname}"
    with zipfile.ZipFile(obb_path, "r") as zf:
        names = set(zf.namelist())
        if rel in names:
            return zf.read(rel)
        parts: list[bytes] = []
        idx = 0
        while f"{rel}.split{idx}" in names:
            parts.append(zf.read(f"{rel}.split{idx}"))
            idx += 1
        if parts:
            return b"".join(parts)
    raise KeyError(f"OBB asset not found: {fname} in {obb_path}")


def _resolve_source_asset_bytes(guid: str, obb_data_dir: Path | None, vanilla_reader: Any = None) -> bytes:
    if vanilla_reader is not None:
        if hasattr(vanilla_reader, "read_asset_bytes"):
            return vanilla_reader.read_asset_bytes("OBB", guid)
        if hasattr(vanilla_reader, "get_obb_file"):
            return vanilla_reader.get_obb_file(guid)
        if callable(vanilla_reader):
            return vanilla_reader(guid)
    if obb_data_dir is not None:
        cand = Path(obb_data_dir) / guid
        if cand.is_file():
            return cand.read_bytes()
    return _read_obb_entry_from_zip(resolve_default_obb(), guid)


def _normalize_assetripper_nodes_for_unity4(raw_nodes: list[Any]) -> TypeTreeNode:
    """Normalize AssetRipper MonoBehaviour nodes to Unity 4.3.3f1 4-byte alignment & vector/Array layout."""
    fixed: list[TypeTreeNode] = []
    i = 0
    n_total = len(raw_nodes)
    while i < n_total:
        n = raw_nodes[i]
        if n.m_Level == 1 and n.m_Name == "m_Enabled":
            fixed.append(TypeTreeNode(1, "UInt8", "m_Enabled", 0, 0, m_MetaFlag=0x4000))
            i += 1
            continue
        if n.m_Type == "Array" and n.m_Name != "Array":
            lvl = n.m_Level
            fixed.append(TypeTreeNode(lvl, "vector", n.m_Name, 0, 0, m_MetaFlag=0x0))
            fixed.append(TypeTreeNode(lvl + 1, "Array", "Array", 0, 0, m_MetaFlag=n.m_MetaFlag | 0x4000))
            i += 1
            while i < n_total and raw_nodes[i].m_Level > lvl:
                c = raw_nodes[i]
                fixed.append(TypeTreeNode(c.m_Level + 1, c.m_Type, c.m_Name, 0, 0, m_MetaFlag=c.m_MetaFlag))
                i += 1
            continue
        if n.m_Type == "string" and i + 1 < n_total and raw_nodes[i + 1].m_Type == "Array":
            fixed.append(TypeTreeNode(n.m_Level, "string", n.m_Name, 0, 0, m_MetaFlag=n.m_MetaFlag))
            arr_n = raw_nodes[i + 1]
            fixed.append(TypeTreeNode(arr_n.m_Level, "Array", "Array", 0, 0, m_MetaFlag=arr_n.m_MetaFlag | 0x4000))
            i += 2
            continue
        fixed.append(TypeTreeNode(n.m_Level, n.m_Type, n.m_Name, 0, 0, m_MetaFlag=n.m_MetaFlag))
        i += 1
    return TypeTreeNode.from_list(fixed)


def get_unityscript_typetree_nodes(
    apk_path: Path = DEFAULT_APK,
    class_names: tuple[str, ...] = ("UnitMain", "MaterialChanger"),
) -> dict[str, TypeTreeNode]:
    """Build Unity 4.3.3f1 TypeTreeNode definitions for `Assembly-UnityScript` classes from APK Managed/*.dll.

    Note: UnityScript compiles `Assembly-UnityScript.dll` with internal PE `Module.Name = 'Assembly-UnityScript'`
    (without `.dll`). The default `AssetsTools` backend keys by `Module.Name` and looks up `'Assembly-UnityScript.dll'`,
    whereas `TypeTreeGenerator("4.3.3f1", generator="AssetRipper")` resolves `'Assembly-UnityScript'` directly and
    produces a 100% bit-identical roundtrip once `m_Enabled` and `vector/Array` nodes are normalized for Unity 4.
    """
    apk_key = str(Path(apk_path).resolve())
    missing = [c for c in class_names if (apk_key, c) not in _TYPETREE_CACHE]
    if missing:
        gen = TypeTreeGenerator(UNITY_VERSION, generator="AssetRipper")
        with zipfile.ZipFile(apk_path, "r") as za:
            names = sorted(za.namelist())
            names_set = set(names)
            for nm in names:
                if nm.startswith("assets/bin/Data/Managed/") and nm.endswith(".dll"):
                    if nm.endswith("FwwEnhanced.dll"):
                        continue
                    bak = nm + ".bak"
                    dll_bytes = za.read(bak) if bak in names_set else za.read(nm)
                    gen.load_dll(dll_bytes)
        for cls_name in missing:
            raw_nodes = gen.get_nodes("Assembly-UnityScript", cls_name)
            _TYPETREE_CACHE[(apk_key, cls_name)] = _normalize_assetripper_nodes_for_unity4(raw_nodes)
    return {c: _TYPETREE_CACHE[(apk_key, c)] for c in class_names}


def _read_object_current_raw_bytes(obj: Any) -> bytes:
    pending = getattr(obj, "data", None)
    if pending is not None:
        return bytes(pending)
    return bytes(obj.get_raw_data())


def _read_object_current_typetree(obj: Any, nodes: TypeTreeNode | None = None) -> dict[str, Any]:
    """Read TypeTree from either saved ObjectReader stream or unsaved in-memory `obj.data` buffer."""
    pending = getattr(obj, "data", None)
    if pending is not None:
        node = obj._get_typetree_node(nodes)
        reader = EndianBinaryReader(bytes(pending), endian=obj.reader.endian)
        return TypeTreeHelper.read_typetree(
            node,
            reader,
            as_dict=True,
            assetsfile=obj.assets_file,
            byte_size=len(pending),
            check_read=False,
        )
    if nodes is not None:
        return obj.read_typetree(nodes)
    return obj.read_typetree()


def _validate_unitmain_header(rb: bytes, expected_len: int, label: str) -> dict[str, int]:
    if len(rb) != expected_len:
        raise AssertionError(f"{label}: unexpected UnitMain byte length {len(rb)} != {expected_len}")
    gfid, gpid, enabled, sfid, spid, name_len = struct.unpack_from("<iiiiii", rb, 0)
    if enabled != 1:
        raise AssertionError(f"{label}: UnitMain m_Enabled={enabled} != 1")
    if name_len != 0:
        raise AssertionError(f"{label}: UnitMain m_Name length={name_len} != 0 (shifts payload offsets!)")
    if rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET + 1 : UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET + 4] != b"\x00\x00\x00":
        raise AssertionError(
            f"{label}: non-zero alignment padding at rb[65:68]="
            f"{list(rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET + 1 : UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET + 4])}"
        )
    return {
        "m_GameObject_fileID": gfid,
        "m_GameObject_pathID": gpid,
        "m_Enabled": enabled,
        "m_Script_fileID": sfid,
        "m_Script_pathID": spid,
        "m_Name_len": name_len,
    }


def prove_unitmain_setup_materials_auto_layout(
    apk_path: Path = DEFAULT_APK,
    vanilla_reader: Any = None,
) -> dict[str, Any]:
    """Cross-verify `rb[64]` (`setupMaterialsAuto`) via both `branch0/unit0:135` and `TypeTreeGenerator('4.3.3f1')`."""
    nodes = get_unityscript_typetree_nodes(apk_path, ("UnitMain", "MaterialChanger"))
    um_node = nodes["UnitMain"]
    mc_node = nodes["MaterialChanger"]

    # 1. Reference prefab `branch0/unit0` (`8ce4e54ef31a5446d982b749be9672ad:135`)
    b0_bytes = _resolve_source_asset_bytes(BRANCH0_UNIT0_REFERENCE["guid"], None, vanilla_reader)
    sf_b0 = list(UnityPy.load(b0_bytes).files.values())[0]
    um_b0 = sf_b0.objects[BRANCH0_UNIT0_REFERENCE["unit_main_pid"]]
    rb_b0 = bytes(um_b0.get_raw_data())
    _validate_unitmain_header(rb_b0, BRANCH0_UNIT0_REFERENCE["expected_raw_len"], "branch0/unit0:135")
    tt_b0 = um_b0.read_typetree(um_node)
    rt_b0 = bytes(um_b0.save_typetree(tt_b0, um_node))
    assert rb_b0[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET] == 1, "branch0/unit0:135 expected rb[64] == 1"
    assert tt_b0["setupMaterialsAuto"] is True, "branch0/unit0:135 expected TypeTree setupMaterialsAuto == True"
    assert rt_b0 == rb_b0, "branch0/unit0:135 TypeTree roundtrip drift!"

    # 2. Target skeleton prefabs (`branch6/unit0:129` & `branch6/unit3:125`)
    target_proofs: list[dict[str, Any]] = []
    for spec in SKELETON_PREFAB_SPECS:
        raw_asset = _resolve_source_asset_bytes(spec["guid"], None, vanilla_reader)
        sf = list(UnityPy.load(raw_asset).files.values())[0]
        um_obj = sf.objects[spec["unit_main_pid"]]
        mc_obj = sf.objects[spec["material_changer_pid"]]

        orig_rb = bytes(um_obj.get_raw_data())
        _validate_unitmain_header(orig_rb, spec["expected_raw_len"], f"{spec['rm_key']}:{spec['unit_main_pid']}")
        assert orig_rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET] == 0, (
            f"{spec['rm_key']} expected vanilla rb[64] == 0, got {orig_rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET]}"
        )

        tt_um = um_obj.read_typetree(um_node)
        assert tt_um["setupMaterialsAuto"] is False, f"{spec['rm_key']} expected vanilla TT setupMaterialsAuto == False"
        assert tt_um["materialChanger"] == {"m_FileID": 0, "m_PathID": spec["material_changer_pid"]}

        rt_rb = bytes(um_obj.save_typetree(tt_um, um_node))
        assert rt_rb == orig_rb, f"{spec['rm_key']} unmodified TypeTree roundtrip is not bit-identical!"

        tt_um["setupMaterialsAuto"] = True
        patched_rb = bytes(um_obj.save_typetree(tt_um, um_node))
        diffs = [
            (idx, orig_rb[idx], patched_rb[idx])
            for idx in range(len(orig_rb))
            if orig_rb[idx] != patched_rb[idx]
        ]
        assert len(patched_rb) == len(orig_rb) and diffs == [(UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET, 0, 1)], (
            f"{spec['rm_key']} TypeTree setupMaterialsAuto=True produced unexpected diffs: {diffs}"
        )

        tt_mc = mc_obj.read_typetree(mc_node)
        mc_items_count = len(tt_mc["items"])
        assert mc_items_count == spec["expected_mc_items"], (
            f"{spec['rm_key']} MaterialChanger items={mc_items_count} != {spec['expected_mc_items']}"
        )
        assert tt_mc["unitMains"] == [{"m_FileID": 0, "m_PathID": spec["unit_main_pid"]}], (
            f"{spec['rm_key']} MaterialChanger.unitMains mismatch: {tt_mc['unitMains']}"
        )

        target_proofs.append({
            "id": spec["id"],
            "rm_key": spec["rm_key"],
            "guid": spec["guid"],
            "unit_main_pid": spec["unit_main_pid"],
            "material_changer_pid": spec["material_changer_pid"],
            "raw_byte_len": len(orig_rb),
            "vanilla_rb64": orig_rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET],
            "typetree_roundtrip_bit_identical": True,
            "typetree_patch_byte_diffs": diffs,
            "material_changer_items_count": mc_items_count,
        })

    return {
        "unity_version": UNITY_VERSION,
        "offset_bytes": UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET,
        "header_bytes": 24,
        "payload_offset_bytes": 40,
        "reference_branch0_unit0": {
            "guid": BRANCH0_UNIT0_REFERENCE["guid"],
            "unit_main_pid": BRANCH0_UNIT0_REFERENCE["unit_main_pid"],
            "raw_byte_len": len(rb_b0),
            "rb64": rb_b0[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET],
            "typetree_setupMaterialsAuto": tt_b0["setupMaterialsAuto"],
        },
        "targets": target_proofs,
    }


def patch_skeleton_units_setup_materials_auto(obb_data_dir: Path, vanilla_reader: Any = None) -> dict[str, Any]:
    """Patch `UnitMain.setupMaterialsAuto = 1` (`rb[64] = 1`) on `branch6/unit0` (`19-2`) and `branch6/unit3` (`19-5`)."""
    obb_data_dir = Path(obb_data_dir)
    obb_data_dir.mkdir(parents=True, exist_ok=True)
    patched_records: list[dict[str, Any]] = []

    for spec in SKELETON_PREFAB_SPECS:
        src_bytes = _resolve_source_asset_bytes(spec["guid"], obb_data_dir, vanilla_reader)
        env = UnityPy.load(src_bytes)
        sf = list(env.files.values())[0]

        um_obj = sf.objects[spec["unit_main_pid"]]
        rb = bytearray(um_obj.get_raw_data())
        _validate_unitmain_header(bytes(rb), spec["expected_raw_len"], f"{spec['rm_key']}:{spec['unit_main_pid']}")

        before_val = rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET]
        if before_val not in (0, 1):
            raise AssertionError(
                f"{spec['rm_key']}:{spec['unit_main_pid']} unexpected boolean byte rb[64]={before_val}"
            )
        rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET] = 1
        um_obj.set_raw_data(bytes(rb))

        out_path = obb_data_dir / spec["guid"]
        out_bytes = sf.save()
        out_path.write_bytes(out_bytes)

        patched_records.append({
            "id": spec["id"],
            "rm_key": spec["rm_key"],
            "guid": spec["guid"],
            "unit_main_pid": spec["unit_main_pid"],
            "material_changer_pid": spec["material_changer_pid"],
            "rb64_before": before_val,
            "rb64_after": 1,
            "out_size_bytes": len(out_bytes),
        })

    verification = verify_skeleton_units_setup_materials_auto(obb_data_dir)
    return {
        "status": "PASS",
        "patched_prefabs": patched_records,
        "verification": verification,
    }


def verify_skeleton_units_setup_materials_auto(
    obb_data_dir: Path,
    apk_path: Path = DEFAULT_APK,
) -> dict[str, Any]:
    """Verify `branch6/unit0` (`19-2`) and `branch6/unit3` (`19-5`) have `setupMaterialsAuto == 1` (`rb[64] == 1`)."""
    obb_data_dir = Path(obb_data_dir)
    nodes = get_unityscript_typetree_nodes(apk_path, ("UnitMain", "MaterialChanger"))
    um_node = nodes["UnitMain"]
    mc_node = nodes["MaterialChanger"]

    verified: list[dict[str, Any]] = []
    for spec in SKELETON_PREFAB_SPECS:
        fpath = obb_data_dir / spec["guid"]
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing skeleton unit prefab in {obb_data_dir}: {spec['guid']} ({spec['rm_key']})")

        env = UnityPy.load(fpath.read_bytes())
        sf = list(env.files.values())[0]
        if spec["unit_main_pid"] not in sf.objects:
            raise AssertionError(f"{spec['rm_key']}: missing UnitMain PID={spec['unit_main_pid']}")
        if spec["material_changer_pid"] not in sf.objects:
            raise AssertionError(f"{spec['rm_key']}: missing MaterialChanger PID={spec['material_changer_pid']}")

        um_obj = sf.objects[spec["unit_main_pid"]]
        mc_obj = sf.objects[spec["material_changer_pid"]]
        rb = _read_object_current_raw_bytes(um_obj)
        _validate_unitmain_header(rb, spec["expected_raw_len"], f"{spec['rm_key']}:{spec['unit_main_pid']}")

        if rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET] != 1:
            raise AssertionError(
                f"BLOKER #4 FAIL: {spec['rm_key']} ({spec['guid']}:{spec['unit_main_pid']}) "
                f"rb[64]={rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET]} != 1 (setupMaterialsAuto disabled!)"
            )

        tt_um = _read_object_current_typetree(um_obj, um_node)
        if tt_um.get("setupMaterialsAuto") is not True:
            raise AssertionError(
                f"BLOKER #4 FAIL: {spec['rm_key']} TypeTree setupMaterialsAuto={tt_um.get('setupMaterialsAuto')!r} != True"
            )
        if tt_um.get("materialChanger") != {"m_FileID": 0, "m_PathID": spec["material_changer_pid"]}:
            raise AssertionError(
                f"BLOKER #4 FAIL: {spec['rm_key']} UnitMain.materialChanger pointer broken: {tt_um.get('materialChanger')}"
            )

        tt_mc = _read_object_current_typetree(mc_obj, mc_node)
        if tt_mc.get("m_Enabled") != 1:
            raise AssertionError(f"BLOKER #4 FAIL: {spec['rm_key']} MaterialChanger m_Enabled != 1")
        mc_items_len = len(tt_mc.get("items", []))
        if mc_items_len != spec["expected_mc_items"]:
            raise AssertionError(
                f"BLOKER #4 FAIL: {spec['rm_key']} MaterialChanger items count {mc_items_len} != {spec['expected_mc_items']}"
            )

        verified.append({
            "id": spec["id"],
            "rm_key": spec["rm_key"],
            "guid": spec["guid"],
            "unit_main_pid": spec["unit_main_pid"],
            "material_changer_pid": spec["material_changer_pid"],
            "rb64": rb[UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET],
            "typetree_setupMaterialsAuto": tt_um["setupMaterialsAuto"],
            "material_changer_items": mc_items_len,
        })

    return {
        "gate": "BLOKER #4 (19-2 İskeletron & 19-5 İskelet Tazı setupMaterialsAuto = 1)",
        "status": "PASS",
        "verified_prefabs": verified,
    }


def _resolve_sa9_serialized_file(sf_sa9_or_bytes: Any):
    if hasattr(sf_sa9_or_bytes, "objects") and isinstance(sf_sa9_or_bytes.objects, dict):
        return sf_sa9_or_bytes
    if hasattr(sf_sa9_or_bytes, "files") and isinstance(sf_sa9_or_bytes.files, dict):
        return list(sf_sa9_or_bytes.files.values())[0]
    if isinstance(sf_sa9_or_bytes, (str, Path)):
        env = UnityPy.load(Path(sf_sa9_or_bytes).read_bytes())
        return list(env.files.values())[0]
    if isinstance(sf_sa9_or_bytes, (bytes, bytearray, memoryview)):
        env = UnityPy.load(bytes(sf_sa9_or_bytes))
        return list(env.files.values())[0]
    raise TypeError(f"Unsupported sf_sa9_or_bytes type: {type(sf_sa9_or_bytes)!r}")


def verify_sa9_atlas0_eclipse(sf_sa9_or_bytes: Any) -> dict[str, Any]:
    """Verify `sharedassets9.assets:31` (`atlas0`) is Eclipse `RGBA32`, unreadable, with `0.000%` vanilla neon green."""
    sf_sa9 = _resolve_sa9_serialized_file(sf_sa9_or_bytes)
    if SA9_ATLAS0_PATH_ID not in sf_sa9.objects:
        raise AssertionError(f"BLOKER #2 FAIL: PathID={SA9_ATLAS0_PATH_ID} (atlas0) missing in sharedassets9.assets!")

    obj = sf_sa9.objects[SA9_ATLAS0_PATH_ID]
    if obj.type.name != "Texture2D":
        raise AssertionError(f"BLOKER #2 FAIL: sharedassets9:{SA9_ATLAS0_PATH_ID} is {obj.type.name}, expected Texture2D!")

    tt = _read_object_current_typetree(obj)
    name = tt.get("m_Name", "")
    fmt_id = int(tt.get("m_TextureFormat", -1))
    is_readable = bool(tt.get("m_IsReadable", True))
    width = int(tt.get("m_Width", 0))
    height = int(tt.get("m_Height", 0))

    if name != SA9_ATLAS0_NAME:
        raise AssertionError(f"BLOKER #2 FAIL: sharedassets9:31 m_Name={name!r} != {SA9_ATLAS0_NAME!r}")
    if fmt_id != int(TextureFormat.RGBA32):
        raise AssertionError(
            f"BLOKER #2 FAIL: sharedassets9:31 ({name}) m_TextureFormat={fmt_id} != 4 (RGBA32)"
        )
    if is_readable is not False:
        raise AssertionError(
            f"BLOKER #2 FAIL: sharedassets9:31 ({name}) m_IsReadable={is_readable!r}, expected False (LOCK-02)"
        )

    raw_img = bytes(tt.get("image data", b""))
    expected_top_bytes = width * height * 4
    if width <= 0 or height <= 0 or len(raw_img) < expected_top_bytes:
        raise AssertionError(
            f"BLOKER #2 FAIL: sharedassets9:31 ({name}) invalid RGBA32 buffer len={len(raw_img)} for {width}x{height}"
        )

    # Unity Texture2D RGBA32 raw bytes are stored bottom-up, R,G,B,A per pixel
    arr_td = np.frombuffer(raw_img[:expected_top_bytes], dtype=np.uint8).reshape(height, width, 4)[::-1]
    r_ch = arr_td[..., 0]
    g_ch = arr_td[..., 1]
    b_ch = arr_td[..., 2]
    a_ch = arr_td[..., 3]

    opaque_mask = a_ch > 128
    opaque_count = int(opaque_mask.sum())
    if opaque_count == 0:
        raise AssertionError("BLOKER #2 FAIL: sharedassets9:31 (atlas0) has 0 opaque pixels (A > 128)!")

    neon_green_mask = opaque_mask & (g_ch > 170) & (r_ch < 140) & (b_ch < 45)
    neon_green_count = int(neon_green_mask.sum())
    neon_green_pct = round(100.0 * float(neon_green_count) / float(opaque_count), 6)

    if neon_green_count != 0:
        raise AssertionError(
            f"BLOKER #2 FAIL: sharedassets9:31 (atlas0) still contains {neon_green_count}/{opaque_count} "
            f"({neon_green_pct:.3f}%) vanilla neon green pixels (G>170, R<140, B<45 on A>128)!"
        )

    return {
        "gate": "BLOKER #2 (sharedassets9.assets:31 atlas0 RGBA32 & %0.000 Neon Yeşil Korunumu)",
        "status": "PASS",
        "path_id": SA9_ATLAS0_PATH_ID,
        "name": name,
        "width": width,
        "height": height,
        "m_TextureFormat": fmt_id,
        "texture_format_name": "RGBA32",
        "m_IsReadable": is_readable,
        "opaque_pixels_a_gt_128": opaque_count,
        "vanilla_neon_green_pixels": neon_green_count,
        "vanilla_neon_green_pct": 0.0,
    }


def run_self_test(apk_path: Path = DEFAULT_APK) -> dict[str, Any]:
    """Run full non-destructive in-memory / temp-buffer self-test without touching `_build/obb_merged`."""
    obb_path = resolve_default_obb()

    # 1. Prove UnitMain layout & TypeTreeGenerator("4.3.3f1") exact 1-byte (`rb[64]`) equivalence
    layout_proof = prove_unitmain_setup_materials_auto_layout(apk_path=apk_path)

    # 2. Test BLOKER #4 patch + verify in an isolated temporary directory on pure vanilla bytes
    with tempfile.TemporaryDirectory(prefix="uzmb_selftest_") as tmp_str:
        tmp_dir = Path(tmp_str)
        for spec in SKELETON_PREFAB_SPECS:
            (tmp_dir / spec["guid"]).write_bytes(_read_obb_entry_from_zip(obb_path, spec["guid"]))

        # Must reject unpatched vanilla (`rb[64] == 0`)
        unpatched_rejected = False
        try:
            verify_skeleton_units_setup_materials_auto(tmp_dir, apk_path=apk_path)
        except AssertionError:
            unpatched_rejected = True
        assert unpatched_rejected, "Self-test FAIL: verify_skeleton_units_setup_materials_auto did not reject vanilla rb[64]==0!"

        patch_res = patch_skeleton_units_setup_materials_auto(tmp_dir)
        verify_res = verify_skeleton_units_setup_materials_auto(tmp_dir, apk_path=apk_path)

        # Confirm zero collateral drift on every other object inside both prefabs
        for spec in SKELETON_PREFAB_SPECS:
            sf_orig = list(UnityPy.load(_read_obb_entry_from_zip(obb_path, spec["guid"])).files.values())[0]
            sf_new = list(UnityPy.load((tmp_dir / spec["guid"]).read_bytes()).files.values())[0]
            assert set(sf_orig.objects.keys()) == set(sf_new.objects.keys()), "Object PathID set changed!"
            for pid in sf_orig.objects:
                b_old = bytes(sf_orig.objects[pid].get_raw_data())
                b_new = bytes(sf_new.objects[pid].get_raw_data())
                if pid == spec["unit_main_pid"]:
                    diffs = [(i, b_old[i], b_new[i]) for i in range(len(b_old)) if b_old[i] != b_new[i]]
                    assert diffs == [(UNITMAIN_SETUP_MATERIALS_AUTO_OFFSET, 0, 1)], f"Unexpected UnitMain diffs: {diffs}"
                else:
                    assert b_old == b_new, f"Collateral object mutation in {spec['rm_key']} PID={pid}!"

    # 3. Test BLOKER #2 (`verify_sa9_atlas0_eclipse`) entirely in memory on vanilla vs Eclipse RGBA32 mock
    sa9_vanilla_bytes = _read_obb_entry_from_zip(obb_path, "sharedassets9.assets")
    env_sa9 = UnityPy.load(sa9_vanilla_bytes)
    sf_sa9 = list(env_sa9.files.values())[0]

    vanilla_rejected = False
    try:
        verify_sa9_atlas0_eclipse(sf_sa9)
    except AssertionError:
        vanilla_rejected = True
    assert vanilla_rejected, "Self-test FAIL: verify_sa9_atlas0_eclipse did not reject vanilla fmt=36/neon-green atlas0!"

    # Construct an in-memory Eclipse RGBA32 `atlas0` preserving exact vanilla alpha channel (`22,009` opaque px)
    v_img = np.array(sf_sa9.objects[SA9_ATLAS0_PATH_ID].read().image.convert("RGBA"), dtype=np.uint8)
    v_lum = (0.299 * v_img[..., 0] + 0.587 * v_img[..., 1] + 0.114 * v_img[..., 2]) / 255.0
    eclipse_rgb = np.stack(
        [
            np.round(24.0 + 78.0 * v_lum).astype(np.uint8),
            np.round(26.0 + 82.0 * v_lum).astype(np.uint8),
            np.round(31.0 + 90.0 * v_lum).astype(np.uint8),
        ],
        axis=-1,
    )
    eclipse_rgba = np.dstack([eclipse_rgb, v_img[..., 3]])
    tt31 = sf_sa9.objects[SA9_ATLAS0_PATH_ID].read_typetree()
    tt31["m_TextureFormat"] = int(TextureFormat.RGBA32)
    tt31["m_MipMap"] = False
    tt31["m_IsReadable"] = False
    raw_rgba_bu = np.ascontiguousarray(eclipse_rgba[::-1, :, :]).tobytes()
    tt31["image data"] = raw_rgba_bu
    tt31["m_CompleteImageSize"] = len(raw_rgba_bu)
    sf_sa9.objects[SA9_ATLAS0_PATH_ID].save_typetree(tt31)

    # Verify unsaved in-memory `sf_sa9` handle directly
    atlas0_unsaved_check = verify_sa9_atlas0_eclipse(sf_sa9)

    # Also verify a lightweight single-object serialized Texture2D container reload from raw bytes
    env_mini = UnityPy.load(_read_obb_entry_from_zip(obb_path, "79ee47d0d7d8347459a63ae804788244"))
    sf_mini = list(env_mini.files.values())[0]
    orig_mini_obj = sf_mini.objects[1]
    sf_mini.objects[SA9_ATLAS0_PATH_ID] = orig_mini_obj
    orig_mini_obj.path_id = SA9_ATLAS0_PATH_ID
    tt_m = orig_mini_obj.read_typetree()
    tt_m["m_Name"] = SA9_ATLAS0_NAME
    tt_m["m_Width"] = eclipse_rgba.shape[1]
    tt_m["m_Height"] = eclipse_rgba.shape[0]
    tt_m["m_TextureFormat"] = int(TextureFormat.RGBA32)
    tt_m["m_MipMap"] = False
    tt_m["m_IsReadable"] = False
    tt_m["image data"] = raw_rgba_bu
    tt_m["m_CompleteImageSize"] = len(raw_rgba_bu)
    orig_mini_obj.save_typetree(tt_m)
    atlas0_bytes_check = verify_sa9_atlas0_eclipse(sf_mini.save())

    return {
        "specialist": "UZM-B (sharedassets9, Prefab & CLR/IL Specialist)",
        "self_test_status": "ALL PASS",
        "bloker4_layout_and_typetree_proof": layout_proof,
        "bloker4_temp_buffer_patch_test": {
            "vanilla_rb64_0_rejected": unpatched_rejected,
            "patch_result": patch_res["patched_prefabs"],
            "verify_result": verify_res,
            "collateral_object_drift_bytes": 0,
        },
        "bloker2_sa9_atlas0_validator_test": {
            "vanilla_fmt36_neon_green_rejected": vanilla_rejected,
            "in_memory_sf_sa9_verify": atlas0_unsaved_check,
            "serialized_bytes_verify": atlas0_bytes_check,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="UZM-B Prefab & sharedassets9 Specialist Module")
    parser.add_argument("--self-test", action="store_true", help="Run non-destructive in-memory/temp self-test")
    parser.add_argument("--apk", type=Path, default=DEFAULT_APK, help="Path to FirstWoodWar_2.4_phone.apk")
    args = parser.parse_args()

    if args.self_test:
        report = run_self_test(apk_path=args.apk)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
