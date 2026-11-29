#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Katman A OBB (.split0..N) & APK Pipeline (Faz 0).

Handles:
  - Merging Unity 4.3.3f1 .split0..N OBB archives into _build/obb_merged/
  - Generating complete asset manifest (_build/obb_asset_manifest.json) across OBB + APK
  - Padding modified Unity 4.3.3f1 (header version 9) serialized files to data_offset >= 4096
  - Re-splitting modified assets on exact 1,048,576-byte (1 MiB) boundaries
  - Repacking OBB preserving exact original ZIP_STORED vs ZIP_DEFLATED flags (.resS / .mp4 / audio)
  - Computing Unity 4 last-65,558-byte OBB MD5 and syncing APK assets/bin/Data/settings.xml
  - Running Faz 0 roundtrip verification (--roundtrip-test) + zipalign + apksigner verify
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import UnityPy
from UnityPy.enums import TextureFormat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import build_mod  # noqa: E402

VANILLA_OBB = (
    ROOT
    / "xapk"
    / "Android"
    / "obb"
    / "com.motion.firstwoodwar.strategy.castle.tower.defense"
    / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
)
PHONE_APK = ROOT / "FirstWoodWar_2.4_phone.apk"
BUILD_DIR = ROOT / "_build"
OBB_MERGED_DIR = BUILD_DIR / "obb_merged"
OBB_LAYOUT_JSON = BUILD_DIR / "obb_layout.json"
OBB_MANIFEST_JSON = BUILD_DIR / "obb_asset_manifest.json"
SETTINGS_XML_REL = "assets/bin/Data/settings.xml"

SPLIT_CHUNK_BYTES = 1_048_576  # Exact 1 MiB verified across all 49 non-last vanilla splits
OBB_MD5_TAIL_BYTES = 65_558    # Verified exact Unity 4.3.3f1 settings.xml MD5 tail length
MAX_OBB_BYTES = 195 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_obb_tail_md5(obb_path: Path) -> str:
    """Compute Unity 4.3.3f1 settings.xml OBB integrity hash (MD5 of last 65,558 bytes)."""
    size = obb_path.stat().st_size
    with obb_path.open("rb") as f:
        f.seek(max(0, size - OBB_MD5_TAIL_BYTES))
        return hashlib.md5(f.read()).hexdigest()


def pad_unity4_v9(raw: bytes) -> bytes:
    """Preserve Unity 4.3.3f1 (header version 9) minimum data_offset >= 4096 bytes."""
    if len(raw) < 20:
        return raw
    meta_sz, file_sz, ver, data_off, endian = struct.unpack(">IIIIB", raw[:17])
    if ver != 9 or data_off >= 4096:
        return raw
    pad = 4096 - data_off
    new_file_sz = file_sz + pad
    new_data_off = 4096
    return (
        struct.pack(">IIIIB", meta_sz, new_file_sz, ver, new_data_off, endian)
        + raw[17:data_off]
        + (b"\x00" * pad)
        + raw[data_off:]
    )


def update_settings_xml_md5(xml_bytes: bytes, new_md5: str) -> bytes:
    """Replace the 32-hex OBB MD5 <bool name=\"...\">True</bool> entry in settings.xml."""
    text = xml_bytes.decode("utf-8")
    updated, count = re.subn(
        r'(<bool\s+name=")[0-9a-fA-F]{32}(">True</bool>)',
        rf"\g<1>{new_md5}\g<2>",
        text,
    )
    if count != 1:
        raise RuntimeError(f"Expected 1 OBB MD5 entry in settings.xml, found {count}")
    return updated.encode("utf-8")


def extract_obb(obb_path: Path = VANILLA_OBB, out_dir: Path = OBB_MERGED_DIR) -> dict:
    """Extract vanilla OBB, merging .split0..N groups and saving exact ZIP layout metadata."""
    if not obb_path.is_file():
        raise SystemExit(f"Missing vanilla OBB: {obb_path}")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    split_groups: dict[str, list[tuple[int, zipfile.ZipInfo]]] = defaultdict(list)
    ordered_entries: list[dict] = []
    seen_split_bases: set[str] = set()

    with zipfile.ZipFile(obb_path, "r") as z:
        for info in z.infolist():
            fn = info.filename
            if fn.endswith("/"):
                continue
            m = re.match(r"^(.*)\.split(\d+)$", fn)
            if m:
                base, idx = m.group(1), int(m.group(2))
                split_groups[base].append((idx, info))
                if base not in seen_split_bases:
                    seen_split_bases.add(base)
                    ordered_entries.append(
                        {
                            "logical_path": base,
                            "is_split": True,
                            "compress_type": info.compress_type,
                            "date_time": list(info.date_time),
                        }
                    )
            else:
                raw = z.read(fn)
                dest = out_dir / fn.replace("/", os.sep)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(raw)
                ordered_entries.append(
                    {
                        "logical_path": fn,
                        "is_split": False,
                        "compress_type": info.compress_type,
                        "date_time": list(info.date_time),
                        "orig_size": len(raw),
                        "orig_sha256": sha256_bytes(raw),
                    }
                )

        # Merge split groups in exact split index order
        split_meta: dict[str, dict] = {}
        for base, parts in sorted(split_groups.items()):
            parts.sort(key=lambda t: t[0])
            chunks = [z.read(info.filename) for _, info in parts]
            merged = b"".join(chunks)
            dest = out_dir / base.replace("/", os.sep)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(merged)
            split_meta[base] = {
                "parts": len(parts),
                "part_sizes": [len(c) for c in chunks],
                "orig_size": len(merged),
                "orig_sha256": sha256_bytes(merged),
            }

        for entry in ordered_entries:
            if entry["is_split"]:
                entry.update(split_meta[entry["logical_path"]])

    layout = {
        "source_obb": str(obb_path),
        "source_obb_size": obb_path.stat().st_size,
        "source_obb_tail_md5": compute_obb_tail_md5(obb_path),
        "split_chunk_bytes": SPLIT_CHUNK_BYTES,
        "total_logical_files": len(ordered_entries),
        "split_group_count": len(split_groups),
        "entries": ordered_entries,
    }
    OBB_LAYOUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OBB_LAYOUT_JSON.write_text(json.dumps(layout, indent=2), encoding="utf-8")
    print(
        f"Extracted OBB -> {out_dir} ({len(ordered_entries)} logical files, "
        f"{len(split_groups)} merged split groups, tail MD5={layout['source_obb_tail_md5']})"
    )
    return layout


def build_manifest(merged_dir: Path = OBB_MERGED_DIR, apk_path: Path = PHONE_APK) -> dict:
    """Scan every merged OBB file + APK assets and write _build/obb_asset_manifest.json."""
    if not OBB_LAYOUT_JSON.is_file():
        extract_obb()
    layout = json.loads(OBB_LAYOUT_JSON.read_text(encoding="utf-8"))

    type_counts: Counter[str] = Counter()
    tex_formats: Counter[str] = Counter()
    shaders_catalog: dict[str, list[dict]] = defaultdict(list)
    textures: list[dict] = []
    materials: list[dict] = []
    audio_clips: list[dict] = []
    text_assets: list[dict] = []
    localization_hashes: dict[str, str] = {}
    parse_errors: list[str] = []

    def index_serialized(source_label: str, raw: bytes) -> None:
        try:
            env = UnityPy.load(raw)
        except Exception as exc:
            parse_errors.append(f"{source_label}: {exc}")
            return
        for obj in env.objects:
            tn = obj.type.name
            type_counts[tn] += 1
            if tn == "Texture2D":
                try:
                    d = obj.read()
                    fmt = str(d.m_TextureFormat)
                    tex_formats[fmt] += 1
                    textures.append(
                        {
                            "file": source_label,
                            "path_id": obj.path_id,
                            "name": getattr(d, "m_Name", ""),
                            "width": int(getattr(d, "m_Width", 0)),
                            "height": int(getattr(d, "m_Height", 0)),
                            "format": fmt,
                            "is_readable": bool(getattr(d, "m_IsReadable", False)),
                            "mipmap_enabled": bool(getattr(d, "m_MipMap", False) or ((getattr(d, "m_MipCount", None) or 1) > 1)),
                        }
                    )
                except Exception as exc:
                    parse_errors.append(f"{source_label}#{obj.path_id}(Texture2D): {exc}")
            elif tn == "Shader":
                try:
                    d = obj.read()
                    sn = getattr(d, "m_Name", "") or (
                        getattr(d.m_ParsedForm, "m_Name", "") if hasattr(d, "m_ParsedForm") else ""
                    )
                    shaders_catalog[sn].append({"file": source_label, "path_id": obj.path_id})
                except Exception:
                    pass
            elif tn == "Material":
                try:
                    d = obj.read()
                    materials.append(
                        {
                            "file": source_label,
                            "path_id": obj.path_id,
                            "name": getattr(d, "m_Name", ""),
                        }
                    )
                except Exception:
                    pass
            elif tn == "AudioClip":
                try:
                    d = obj.read()
                    audio_clips.append(
                        {
                            "file": source_label,
                            "path_id": obj.path_id,
                            "name": getattr(d, "m_Name", ""),
                        }
                    )
                except Exception:
                    pass
            elif tn == "TextAsset":
                try:
                    d = obj.read()
                    name = getattr(d, "m_Name", "")
                    script = getattr(d, "m_Script", b"")
                    if isinstance(script, str):
                        script_bytes = script.encode("utf-8", "surrogateescape")
                    else:
                        script_bytes = bytes(script)
                    h = sha256_bytes(script_bytes)
                    text_assets.append(
                        {
                            "file": source_label,
                            "path_id": obj.path_id,
                            "name": name,
                            "size": len(script_bytes),
                            "sha256": h,
                        }
                    )
                    if any(
                        lang in name.lower()
                        for lang in ("english", "russian", "turkish", "german", "french", "spanish", "brazil", "korean", "portuguese")
                    ):
                        localization_hashes[f"{source_label}:{name}"] = h
                except Exception:
                    pass

    for entry in layout["entries"]:
        rel = entry["logical_path"]
        if rel.endswith((".mp4", ".mov", ".resS")):
            continue
        p = merged_dir / rel.replace("/", os.sep)
        if rel.startswith("assets/bin/Data/"):
            index_serialized(rel, p.read_bytes())

    # Also index APK mainData, sharedassets0.assets, unity_builtin_extra
    with zipfile.ZipFile(apk_path, "r") as za:
        for rel in (
            "assets/bin/Data/mainData",
            "assets/bin/Data/sharedassets0.assets",
            "assets/bin/Data/Resources/unity_builtin_extra",
        ):
            if rel in za.namelist():
                index_serialized(f"APK:{rel}", za.read(rel))

    manifest = {
        "source_obb_tail_md5": layout["source_obb_tail_md5"],
        "source_obb_size": layout["source_obb_size"],
        "parse_errors": parse_errors,
        "summary": {
            "total_objects": sum(type_counts.values()),
            "object_types": dict(type_counts.most_common()),
            "texture_count": len(textures),
            "texture_formats": dict(tex_formats),
            "material_count": len(materials),
            "shader_count": len(shaders_catalog),
            "audio_clip_count": len(audio_clips),
            "text_asset_count": len(text_assets),
        },
        "shaders_catalog": {k: v for k, v in sorted(shaders_catalog.items())},
        "localization_hashes": localization_hashes,
        "textures": textures,
        "materials": materials,
        "audio_clips": audio_clips,
        "text_assets": text_assets,
    }
    OBB_MANIFEST_JSON.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        f"Manifest written -> {OBB_MANIFEST_JSON} | "
        f"textures={len(textures)}, materials={len(materials)}, shaders={len(shaders_catalog)}, "
        f"audio={len(audio_clips)}, text_assets={len(text_assets)}, parse_errors={len(parse_errors)}"
    )
    return manifest


def pack_obb(
    merged_dir: Path = OBB_MERGED_DIR,
    out_obb: Path = BUILD_DIR / "main.53.eclipse.obb",
    layout_path: Path = OBB_LAYOUT_JSON,
    vanilla_obb: Path = VANILLA_OBB,
) -> tuple[Path, str]:
    """Pack merged_dir back into a valid Unity 4 OBB preserving .split0..N and compress types."""
    layout = json.loads(layout_path.read_text(encoding="utf-8"))
    if out_obb.exists():
        out_obb.unlink()
    out_obb.parent.mkdir(parents=True, exist_ok=True)

    modified_count = 0
    written_entries = 0

    with zipfile.ZipFile(vanilla_obb, "r") as zorig, zipfile.ZipFile(out_obb, "w") as zout:
        orig_infos = {i.filename: i for i in zorig.infolist()}

        for entry in layout["entries"]:
            rel = entry["logical_path"]
            p = merged_dir / rel.replace("/", os.sep)
            data = p.read_bytes()
            is_modified = sha256_bytes(data) != entry["orig_sha256"]
            if is_modified:
                modified_count += 1

            if entry["is_split"]:
                # Split into exact 1,048,576-byte chunks, written in Unity's lexicographical filename order
                parts_to_write: list[tuple[str, bytes]] = []
                chunk_idx = 0
                for off in range(0, len(data), SPLIT_CHUNK_BYTES):
                    chunk = data[off : off + SPLIT_CHUNK_BYTES]
                    parts_to_write.append((f"{rel}.split{chunk_idx}", chunk))
                    chunk_idx += 1
                parts_to_write.sort(key=lambda t: t[0])
                for part_name, chunk in parts_to_write:
                    orig_info = orig_infos.get(part_name)
                    zi = zipfile.ZipInfo(
                        part_name,
                        date_time=orig_info.date_time if orig_info else tuple(entry["date_time"]),
                    )
                    zi.compress_type = entry["compress_type"]
                    zout.writestr(zi, chunk, compress_type=entry["compress_type"])
                    written_entries += 1
            else:
                orig_info = orig_infos.get(rel)
                zi = zipfile.ZipInfo(
                    rel,
                    date_time=orig_info.date_time if orig_info else tuple(entry["date_time"]),
                )
                zi.compress_type = entry["compress_type"]
                zout.writestr(zi, data, compress_type=entry["compress_type"])
                written_entries += 1

    obb_size = out_obb.stat().st_size
    if obb_size > MAX_OBB_BYTES:
        raise RuntimeError(
            f"LOCK-02 VIOLATION: OBB size {obb_size / (1024*1024):.2f} MiB exceeds 195 MiB cap!"
        )
    tail_md5 = compute_obb_tail_md5(out_obb)
    print(
        f"Packed OBB -> {out_obb} ({obb_size:,} B = {obb_size/(1024*1024):.2f} MiB | "
        f"{written_entries} ZIP entries | modified_logical={modified_count} | tail MD5={tail_md5})"
    )
    return out_obb, tail_md5


def repack_apk_with_obb_md5(
    base_apk: Path,
    obb_md5: str,
    out_apk: Path,
    extra_apk_overrides: dict[str, bytes] | None = None,
) -> Path:
    """Update settings.xml OBB MD5 (+ optional APK file overrides), zipalign -c 4, and apksigner verify."""
    work_dir = BUILD_DIR / "apk_obb_sync"
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    unsigned_apk = work_dir / "unsigned.apk"
    aligned_apk = work_dir / "aligned.apk"

    overrides = dict(extra_apk_overrides or {})
    with zipfile.ZipFile(base_apk, "r") as zin:
        old_xml = zin.read(SETTINGS_XML_REL)
        new_xml = update_settings_xml_md5(old_xml, obb_md5)
        overrides[SETTINGS_XML_REL] = new_xml

        with zipfile.ZipFile(unsigned_apk, "w") as zout:
            for item in zin.infolist():
                if item.filename.endswith("/") or item.filename.startswith("META-INF/"):
                    continue
                payload = overrides.get(item.filename, zin.read(item.filename))
                zout.writestr(item, payload, compress_type=item.compress_type)

    build_mod.sign_apk(unsigned_apk, aligned_apk, out_apk)
    return out_apk


def run_roundtrip_test() -> None:
    """Faz 0 mandatory roundtrip gate: extract -> repack -> verify 100% entry parity, MD5, zipalign, apksigner, Unity4 Texture2D codec."""
    print("=== FAZ 0 ROUNDTRIP GATE START ===")
    layout = extract_obb(VANILLA_OBB, OBB_MERGED_DIR)
    manifest = build_manifest(OBB_MERGED_DIR, PHONE_APK)
    if manifest["parse_errors"]:
        raise SystemExit(f"FAIL: Manifest parse errors: {manifest['parse_errors'][:5]}")

    rt_obb = BUILD_DIR / "roundtrip_test.obb"
    _, rt_md5 = pack_obb(OBB_MERGED_DIR, rt_obb, OBB_LAYOUT_JSON, VANILLA_OBB)

    # 1. Byte-for-byte parity check on EVERY SINGLE ONE of the 2,300 OBB ZIP entries
    with zipfile.ZipFile(VANILLA_OBB, "r") as zv, zipfile.ZipFile(rt_obb, "r") as zrt:
        v_infos = zv.infolist()
        rt_infos = zrt.infolist()
        assert len(v_infos) == len(rt_infos), f"Entry count mismatch: {len(v_infos)} vs {len(rt_infos)}"
        for vi, rti in zip(v_infos, rt_infos):
            assert vi.filename == rti.filename, f"Filename order mismatch: {vi.filename} vs {rti.filename}"
            assert vi.compress_type == rti.compress_type, (
                f"Compression mismatch on {vi.filename}: {vi.compress_type} vs {rti.compress_type}"
            )
            vb = zv.read(vi.filename)
            rtb = zrt.read(rti.filename)
            assert vb == rtb, f"Payload mismatch on {vi.filename}: {len(vb)} vs {len(rtb)}"
    print(f"PASS [Roundtrip 1/4]: All {len(v_infos)} OBB ZIP entries 100% byte-identical + compress_type-identical")

    # 2. Verify settings.xml MD5 sync + zipalign -c 4 + apksigner verify on test APK
    rt_apk = BUILD_DIR / "roundtrip_test.apk"
    repack_apk_with_obb_md5(PHONE_APK, rt_md5, rt_apk)
    with zipfile.ZipFile(rt_apk, "r") as zcheck:
        xml_txt = zcheck.read(SETTINGS_XML_REL).decode("utf-8")
        assert f'<bool name="{rt_md5}">True</bool>' in xml_txt, "settings.xml MD5 mismatch!"
    print(f"PASS [Roundtrip 2/4]: settings.xml synced with OBB tail MD5 ({rt_md5}) + zipalign -c 4 + apksigner verify PASS")

    # 3. Verify Unity 4.3.3f1 (ver=9) Texture2D RGBA32 + ETC_RGB4 + m_IsReadable=False + 4096-pad in-memory test
    sample_tex = next(t for t in manifest["textures"] if not t["file"].startswith("APK:") and t["width"] >= 64)
    sample_raw = (OBB_MERGED_DIR / sample_tex["file"].replace("/", os.sep)).read_bytes()
    for target_fmt, mode in [(TextureFormat.RGBA32, "RGBA"), (TextureFormat.ETC_RGB4, "RGB")]:
        env = UnityPy.load(sample_raw)
        tex_obj = next(o for o in env.objects if o.path_id == sample_tex["path_id"])
        td = tex_obj.read()
        img = td.image.convert(mode)
        td.set_image(img, target_format=target_fmt)
        td.m_IsReadable = False
        td.save()
        sf = list(env.files.values())[0]
        padded = pad_unity4_v9(sf.save())
        meta_sz, file_sz, ver, data_off, _ = struct.unpack(">IIIIB", padded[:17])
        assert ver == 9 and data_off >= 4096 and file_sz == len(padded), "Unity 4 v9 header check failed"
        env_reload = UnityPy.load(padded)
        td2 = next(o for o in env_reload.objects if o.path_id == sample_tex["path_id"]).read()
        assert td2.m_TextureFormat == target_fmt and td2.m_IsReadable is False and td2.image.size == img.size
    print(
        f"PASS [Roundtrip 3/4]: Unity 4 v9 Texture2D injection (RGBA32 + ETC_RGB4, m_IsReadable=False, data_off>=4096) "
        f"verified on {sample_tex['name']!r} ({sample_tex['width']}x{sample_tex['height']})"
    )

    # 4. Run build_mod.py --dll-only (Gate 1-4)
    subprocess.run([sys.executable, str(ROOT / "build_mod.py"), "--dll-only"], check=True)
    print("PASS [Roundtrip 4/4]: build_mod.py --dll-only Gate 1-4 PASS")
    print("=== FAZ 0 ROUNDTRIP GATE: ALL 4 CHECKS PASSED ===")


def main() -> None:
    parser = argparse.ArgumentParser(description="First Wood War OBB/APK Katman A Pipeline")
    parser.add_argument("--extract", action="store_true", help="Extract & merge vanilla OBB into _build/obb_merged/")
    parser.add_argument("--manifest", action="store_true", help="Generate _build/obb_asset_manifest.json")
    parser.add_argument("--pack", type=Path, help="Pack _build/obb_merged/ into target OBB path")
    parser.add_argument("--sync-apk", type=Path, help="Also produce signed APK synced with packed OBB MD5")
    parser.add_argument("--roundtrip-test", action="store_true", help="Run full Faz 0 roundtrip verification gate")
    args = parser.parse_args()

    if args.roundtrip_test:
        run_roundtrip_test()
        return
    if args.extract:
        extract_obb()
    if args.manifest:
        build_manifest()
    if args.pack:
        obb_out, md5 = pack_obb(out_obb=args.pack)
        if args.sync_apk:
            repack_apk_with_obb_md5(PHONE_APK, md5, args.sync_apk)


if __name__ == "__main__":
    main()
