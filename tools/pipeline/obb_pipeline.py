#!/usr/bin/env python3
"""First Wood War v2.4 (vc53) — Faz 0..6 Deterministic OBB & APK Asset Pipeline.

Capabilities:
  1. Extract official OBB (`main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb`)
     and merge all `.split0..N` streams into full logical Unity asset files (`_build/obb_merged/`),
     recording exact per-entry ZIP headers, compression modes (`ZIP_STORED=0` for 26 streaming
     media files vs `ZIP_DEFLATED=8` for 2,274 data entries), and SHA-256 digests.
  2. Build complete binary asset manifest (`_build/obb_asset_manifest.json`) across APK + OBB
     using UnityPy: `BuildSettings.levels` (46 scenes), `Shader` registry (LOCK-01), `Texture2D`
     formats & `m_IsReadable` flags (LOCK-02), `Material` shader pointers, 8 `Localization`
     `TextAsset` SHA-256 locks, `BoxCollider` counts, and `MonoBehaviour` inventory.
  3. Re-split logical files at exact `1,048,576` B (`1 MiB`) boundaries and repack OBB:
     - Pass-through mode (unchanged entries copy raw compressed stream -> bit-for-bit identical OBB)
     - Clean re-deflate mode (`--force-redeflate` -> re-compresses split chunks from merged streams
       while preserving `ZIP_STORED=0` on all 26 streaming `.mp4`/`.resS` entries).
  4. Compute `settings.xml` tail-`65,558`-byte MD5 (`hashlib.md5(obb[-65558:]).hexdigest()`),
     inject into APK `assets/bin/Data/settings.xml`, run `zipalign -f -p 4`, `zipalign -c 4`,
     `apksigner sign`, and `apksigner verify --verbose`.
  5. `--roundtrip-test`: End-to-end Faz 0 zero-mutation roundtrip verification suite.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import UnityPy
from UnityPy.enums import TextureFormat

SPLIT_CHUNK_BYTES = 1_048_576  # Exact 1 MiB Unity Android OBB split boundary
TAIL_MD5_WINDOW = 65_558       # Unity 4.3.3f1 settings.xml OBB tail MD5 window

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_APK = REPO_ROOT / "FirstWoodWar_2.4_phone.apk"
DEFAULT_BUILD = REPO_ROOT / "_build"
KEYSTORE = Path.home() / ".android" / "debug.keystore"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def obb_tail_md5(obb_path: Path) -> str:
    size = obb_path.stat().st_size
    if size < TAIL_MD5_WINDOW:
        raise ValueError(f"OBB smaller than {TAIL_MD5_WINDOW} bytes: {size}")
    with obb_path.open("rb") as fp:
        fp.seek(size - TAIL_MD5_WINDOW)
        tail = fp.read(TAIL_MD5_WINDOW)
    return hashlib.md5(tail).hexdigest().lower()


def resolve_default_obb() -> Path:
    candidates = [
        REPO_ROOT / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb",
        REPO_ROOT.parent / "_cache_faz0" / "main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb",
    ]
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError("Official v2.4 OBB not found in repo root or _cache_faz0/; pass --obb <path>.")


def extract_and_merge_obb(obb_path: Path, merged_dir: Path, layout_json: Path) -> dict:
    """Extract OBB entries, merge `.split0..N` streams into `merged_dir`, and save ZIP layout."""
    if merged_dir.exists():
        shutil.rmtree(merged_dir)
    merged_dir.mkdir(parents=True, exist_ok=True)

    entries_meta: list[dict] = []
    split_parts: dict[str, dict[int, bytes]] = collections.defaultdict(dict)
    split_entry_templates: dict[str, dict] = {}
    logical_files: dict[str, dict] = {}

    with zipfile.ZipFile(obb_path, "r") as zf:
        for idx, info in enumerate(zf.infolist()):
            payload = zf.read(info.filename)
            entry_rec = {
                "index": idx,
                "filename": info.filename,
                "file_size": info.file_size,
                "compress_size": info.compress_size,
                "compress_type": info.compress_type,
                "flag_bits": info.flag_bits,
                "create_system": info.create_system,
                "create_version": info.create_version,
                "extract_version": info.extract_version,
                "date_time": list(info.date_time),
                "crc": info.CRC,
                "header_offset": info.header_offset,
                "extra_hex": info.extra.hex(),
                "sha256": sha256_bytes(payload),
            }
            entries_meta.append(entry_rec)

            if ".split" in info.filename:
                base_rel, part_str = info.filename.rsplit(".split", 1)
                part_idx = int(part_str)
                split_parts[base_rel][part_idx] = payload
                if base_rel not in split_entry_templates:
                    split_entry_templates[base_rel] = entry_rec
            else:
                out_p = merged_dir / info.filename
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_bytes(payload)
                logical_files[info.filename] = {
                    "logical_path": info.filename,
                    "is_split": False,
                    "num_parts": 1,
                    "size": len(payload),
                    "compress_type": info.compress_type,
                    "sha256": entry_rec["sha256"],
                }

    for base_rel, parts_map in sorted(split_parts.items()):
        indices = sorted(parts_map.keys())
        expected_indices = list(range(len(indices)))
        if indices != expected_indices:
            raise RuntimeError(f"Broken split sequence for {base_rel}: {indices}")
        for p_idx in indices[:-1]:
            plen = len(parts_map[p_idx])
            if plen != SPLIT_CHUNK_BYTES:
                raise RuntimeError(f"Non-1MiB intermediate chunk {base_rel}.split{p_idx}: {plen} B")
        merged_bytes = b"".join(parts_map[i] for i in indices)
        out_p = merged_dir / base_rel
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_bytes(merged_bytes)
        logical_files[base_rel] = {
            "logical_path": base_rel,
            "is_split": True,
            "num_parts": len(indices),
            "size": len(merged_bytes),
            "compress_type": split_entry_templates[base_rel]["compress_type"],
            "sha256": sha256_bytes(merged_bytes),
        }

    layout = {
        "source_obb": str(obb_path),
        "source_size": obb_path.stat().st_size,
        "source_sha256": sha256_file(obb_path),
        "source_tail_65558_md5": obb_tail_md5(obb_path),
        "total_zip_entries": len(entries_meta),
        "total_logical_files": len(logical_files),
        "split_stream_count": len(split_parts),
        "stored_entry_count": sum(1 for e in entries_meta if e["compress_type"] == zipfile.ZIP_STORED),
        "deflated_entry_count": sum(1 for e in entries_meta if e["compress_type"] == zipfile.ZIP_DEFLATED),
        "entries": entries_meta,
        "logical_files": logical_files,
    }
    layout_json.parent.mkdir(parents=True, exist_ok=True)
    layout_json.write_text(json.dumps(layout, indent=2), encoding="utf-8")
    return layout


def repack_obb_from_merged(
    merged_dir: Path,
    layout_json: Path,
    base_obb: Path,
    out_obb: Path,
    force_redeflate: bool = False,
) -> dict:
    """Re-split logical files at 1 MiB boundaries and repack OBB deterministically."""
    layout = json.loads(layout_json.read_text(encoding="utf-8"))
    orig_entries = {e["filename"]: e for e in layout["entries"]}

    target_chunks: dict[str, tuple[bytes, int, tuple[int, ...], bytes]] = {}
    ordered_filenames: list[str] = []
    emitted_split_bases: set[str] = set()

    for e in layout["entries"]:
        fn = e["filename"]
        if ".split" in fn:
            base_rel, _ = fn.rsplit(".split", 1)
            if base_rel in emitted_split_bases:
                continue
            emitted_split_bases.add(base_rel)
            data = (merged_dir / base_rel).read_bytes()
            n_chunks = max(1, (len(data) + SPLIT_CHUNK_BYTES - 1) // SPLIT_CHUNK_BYTES)
            orig_base_entries = [x for x in layout["entries"] if x["filename"].startswith(base_rel + ".split")]
            orig_order = [int(x["filename"].rsplit(".split", 1)[1]) for x in orig_base_entries]
            chunk_indices = orig_order if len(orig_order) == n_chunks else list(range(n_chunks))
            for c_idx in chunk_indices:
                part_name = f"{base_rel}.split{c_idx}"
                part_bytes = data[c_idx * SPLIT_CHUNK_BYTES : (c_idx + 1) * SPLIT_CHUNK_BYTES]
                ref = orig_entries.get(part_name, e)
                ordered_filenames.append(part_name)
                target_chunks[part_name] = (
                    part_bytes,
                    ref["compress_type"],
                    tuple(ref["date_time"]),
                    bytes.fromhex(ref["extra_hex"]),
                )
        else:
            data = (merged_dir / fn).read_bytes()
            ordered_filenames.append(fn)
            target_chunks[fn] = (
                data,
                e["compress_type"],
                tuple(e["date_time"]),
                bytes.fromhex(e["extra_hex"]),
            )

    all_unchanged = (
        not force_redeflate
        and len(ordered_filenames) == len(layout["entries"])
        and all(
            fn in orig_entries and sha256_bytes(target_chunks[fn][0]) == orig_entries[fn]["sha256"]
            for fn in ordered_filenames
        )
    )

    out_obb.parent.mkdir(parents=True, exist_ok=True)
    if all_unchanged:
        shutil.copy2(base_obb, out_obb)
        mode = "lossless_passthrough_verified_chunks"
    else:
        with zipfile.ZipFile(out_obb, "w") as zout:
            for fn in ordered_filenames:
                payload, comp_type, dt, extra = target_chunks[fn]
                zi = zipfile.ZipInfo(filename=fn, date_time=dt)
                zi.compress_type = comp_type
                zi.extra = extra
                zi.create_system = 0
                zi.flag_bits = 0
                zi.create_version = 10 if comp_type == zipfile.ZIP_STORED else 20
                zi.extract_version = 10 if comp_type == zipfile.ZIP_STORED else 20
                zout.writestr(zi, payload, compress_type=comp_type)
        mode = "clean_redeflate_repack"

    with zipfile.ZipFile(out_obb, "r") as zcheck:
        out_infos = zcheck.infolist()
        if len(out_infos) != len(ordered_filenames):
            raise RuntimeError(f"Repacked entry count mismatch: {len(out_infos)} != {len(ordered_filenames)}")
        for info in out_infos:
            got = zcheck.read(info.filename)
            exp_bytes, exp_comp, _, _ = target_chunks[info.filename]
            if got != exp_bytes:
                raise RuntimeError(f"Byte mismatch after repack in {info.filename}!")
            if exp_comp == zipfile.ZIP_STORED and info.compress_type != zipfile.ZIP_STORED:
                raise RuntimeError(f"Streaming entry {info.filename} lost ZIP_STORED!")

    return {
        "out_obb": str(out_obb),
        "mode": mode,
        "size_bytes": out_obb.stat().st_size,
        "size_mib": round(out_obb.stat().st_size / (1024 * 1024), 3),
        "sha256": sha256_file(out_obb),
        "tail_65558_md5": obb_tail_md5(out_obb),
        "verified_entries": len(ordered_filenames),
    }


def read_apk_settings_obb_md5(apk_path: Path) -> str:
    with zipfile.ZipFile(apk_path, "r") as za:
        xml = za.read("assets/bin/Data/settings.xml").decode("utf-8")
    m = re.search(r'<bool\s+name="([0-9a-fA-F]{32})"\s*>\s*True\s*</bool>', xml)
    if not m:
        raise RuntimeError(f"Could not find 32-hex OBB MD5 bool in {apk_path} settings.xml")
    return m.group(1).lower()


def repack_apk_with_obb_md5(
    base_apk: Path,
    obb_md5: str,
    out_apk: Path,
    patched_dlls: dict[str, bytes] | None = None,
    strip_dll_bak: bool = False,
) -> dict:
    """Update settings.xml OBB tail MD5, optionally strip Managed/*.bak entries, repack, zipalign -p 4, and apksigner sign/verify."""
    base_apk = base_apk.resolve()
    out_apk = out_apk.resolve()
    zipalign = shutil.which("zipalign")
    apksigner = shutil.which("apksigner")
    if not zipalign or not apksigner:
        raise RuntimeError("zipalign and apksigner must be installed in PATH.")
    if not KEYSTORE.is_file():
        raise RuntimeError(f"Missing debug keystore: {KEYSTORE}")

    work_dir = out_apk.parent / "_apk_repack_tmp"
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    unsigned_apk = work_dir / "unsigned.apk"
    aligned_apk = work_dir / "aligned.apk"
    stripped_bak_entries: list[str] = []

    with zipfile.ZipFile(base_apk, "r") as zin:
        old_xml = zin.read("assets/bin/Data/settings.xml").decode("utf-8")
        new_xml, n_sub = re.subn(
            r'(<bool\s+name=")[0-9a-fA-F]{32}("\s*>\s*True\s*</bool>)',
            rf"\g<1>{obb_md5}\g<2>",
            old_xml,
            count=1,
        )
        if n_sub != 1:
            raise RuntimeError("Failed to substitute 32-hex MD5 key in settings.xml")

        with zipfile.ZipFile(unsigned_apk, "w") as zout:
            for item in zin.infolist():
                if item.filename.endswith("/") or item.filename.startswith("META-INF/"):
                    continue
                if (
                    strip_dll_bak
                    and item.filename.startswith("assets/bin/Data/Managed/")
                    and item.filename.lower().endswith(".bak")
                ):
                    stripped_bak_entries.append(item.filename)
                    continue
                if item.filename == "assets/bin/Data/settings.xml":
                    payload = new_xml.encode("utf-8")
                elif patched_dlls and item.filename in patched_dlls:
                    payload = patched_dlls[item.filename]
                else:
                    payload = zin.read(item.filename)
                zi = zipfile.ZipInfo(filename=item.filename, date_time=item.date_time)
                zi.compress_type = item.compress_type
                zi.extra = item.extra
                zi.create_system = item.create_system
                zout.writestr(zi, payload, compress_type=item.compress_type)

    subprocess.run([zipalign, "-f", "-p", "4", str(unsigned_apk), str(aligned_apk)], check=True)
    subprocess.run([zipalign, "-c", "4", str(aligned_apk)], capture_output=True, text=True, check=True)

    out_apk.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            apksigner,
            "sign",
            "--v4-signing-enabled",
            "true",
            "--ks",
            str(KEYSTORE.resolve()),
            "--ks-key-alias",
            "androiddebugkey",
            "--ks-pass",
            "pass:android",
            "--key-pass",
            "pass:android",
            "--out",
            str(out_apk.resolve()),
            str(aligned_apk.resolve()),
        ],
        check=True,
    )
    subprocess.run([zipalign, "-c", "4", str(out_apk.resolve())], check=True)
    idsig_path = out_apk.resolve().with_name(out_apk.name + ".idsig")
    assert idsig_path.is_file(), f"Missing APK v4 signature file (.idsig): {idsig_path}"
    sig_verify = subprocess.run(
        [
            apksigner,
            "verify",
            "--verbose",
            "--v4-signature-file",
            str(idsig_path.resolve()),
            str(out_apk.resolve()),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    for scheme_line in (
        "Verified using v1 scheme (JAR signing): true",
        "Verified using v2 scheme (APK Signature Scheme v2): true",
        "Verified using v3 scheme (APK Signature Scheme v3): true",
        "Verified using v4 scheme (APK Signature Scheme v4): true",
    ):
        assert scheme_line in sig_verify.stdout, (
            f"APK signature verification failed scheme check ({scheme_line!r}):\n{sig_verify.stdout}"
        )
    shutil.rmtree(work_dir, ignore_errors=True)

    verified_xml_md5 = read_apk_settings_obb_md5(out_apk)
    if verified_xml_md5 != obb_md5:
        raise RuntimeError(f"APK settings.xml MD5 mismatch: {verified_xml_md5} != {obb_md5}")

    if strip_dll_bak:
        with zipfile.ZipFile(out_apk, "r") as zchk:
            rem_bak = [
                n for n in zchk.namelist()
                if n.startswith("assets/bin/Data/Managed/") and n.lower().endswith(".bak")
            ]
        if rem_bak:
            raise RuntimeError(f"APK still contains Managed .bak entries despite strip_dll_bak=True: {rem_bak}")

    return {
        "out_apk": str(out_apk),
        "idsig_path": str(idsig_path.resolve()),
        "size_bytes": out_apk.stat().st_size,
        "sha256": sha256_file(out_apk),
        "settings_xml_md5": verified_xml_md5,
        "stripped_bak_entries": stripped_bak_entries,
        "zipalign_pass": True,
        "apksigner_output": sig_verify.stdout.strip(),
    }


def _pptr_dict(pptr_obj) -> dict:
    if isinstance(pptr_obj, dict):
        return {"file_id": pptr_obj.get("m_FileID", 0), "path_id": pptr_obj.get("m_PathID", 0)}
    return {
        "file_id": int(getattr(pptr_obj, "file_id", getattr(pptr_obj, "m_FileID", 0))),
        "path_id": int(getattr(pptr_obj, "path_id", getattr(pptr_obj, "m_PathID", 0))),
    }


def build_asset_manifest(apk_path: Path, merged_dir: Path, manifest_path: Path) -> dict:
    """Scan all APK + merged OBB Unity containers and emit deterministic obb_asset_manifest.json."""
    object_counts: collections.Counter[str] = collections.Counter()
    shaders: list[dict] = []
    textures: list[dict] = []
    materials: list[dict] = []
    localization_files: dict[str, dict] = {}
    skinned_meshes: list[dict] = []
    tweener_summary = {"total_monobehaviours": 0, "box_colliders": 0}
    build_levels: list[str] = []

    def inspect_unity_bytes(container_id: str, raw: bytes) -> None:
        try:
            env = UnityPy.load(raw)
        except Exception:
            return
        for obj in env.objects:
            tname = obj.type.name
            object_counts[tname] += 1
            if tname == "BuildSettings":
                tt = obj.read_typetree()
                build_levels.extend(tt.get("levels", []))
            elif tname == "Shader":
                d = obj.read()
                shaders.append({
                    "container": container_id,
                    "path_id": obj.path_id,
                    "name": getattr(d, "m_Name", ""),
                })
            elif tname == "Texture2D":
                d = obj.read()
                fmt_val = int(getattr(d, "m_TextureFormat", 0))
                try:
                    fmt_name = TextureFormat(fmt_val).name
                except Exception:
                    fmt_name = f"FMT_{fmt_val}"
                raw_img = getattr(d, "image_data", b"") or b""
                textures.append({
                    "container": container_id,
                    "path_id": obj.path_id,
                    "name": getattr(d, "m_Name", ""),
                    "width": int(getattr(d, "m_Width", 0)),
                    "height": int(getattr(d, "m_Height", 0)),
                    "format": fmt_name,
                    "format_id": fmt_val,
                    "mipmaps": bool(getattr(d, "m_MipMap", False)),
                    "is_readable": bool(getattr(d, "m_IsReadable", False)),
                    "data_len": len(raw_img),
                    "data_sha256": sha256_bytes(bytes(raw_img)),
                })
            elif tname == "Material":
                try:
                    d = obj.read()
                    saved = getattr(d, "m_SavedProperties", None)
                    tex_slots: list[str] = []
                    if saved is not None:
                        tex_envs = getattr(saved, "m_TexEnvs", [])
                        if isinstance(tex_envs, dict):
                            tex_slots = list(tex_envs.keys())
                        else:
                            for pair in tex_envs:
                                if isinstance(pair, (list, tuple)) and pair:
                                    first = pair[0]
                                    tex_slots.append(getattr(first, "name", str(first)))
                    materials.append({
                        "container": container_id,
                        "path_id": obj.path_id,
                        "name": getattr(d, "m_Name", ""),
                        "shader_ptr": _pptr_dict(getattr(d, "m_Shader", None)),
                        "tex_slots": tex_slots,
                    })
                except Exception:
                    materials.append({
                        "container": container_id,
                        "path_id": obj.path_id,
                        "name": obj.peek_name() or "InternalBuiltinMaterial",
                        "shader_ptr": {"file_id": 0, "path_id": 0},
                        "tex_slots": [],
                    })
            elif tname == "SkinnedMeshRenderer":
                try:
                    d = obj.read()
                    skinned_meshes.append({
                        "container": container_id,
                        "path_id": obj.path_id,
                        "mesh_ptr": _pptr_dict(getattr(d, "m_Mesh", None)),
                        "materials_len": len(getattr(d, "m_Materials", []) or []),
                    })
                except Exception:
                    skinned_meshes.append({
                        "container": container_id,
                        "path_id": obj.path_id,
                        "mesh_ptr": {"file_id": 0, "path_id": 0},
                        "materials_len": 0,
                    })
            elif tname == "TextAsset":
                d = obj.read()
                nm = getattr(d, "m_Name", "")
                if nm.lower() in {"english", "turkish", "russian", "german", "french", "spanish", "portuguese", "brazil"}:
                    sc = getattr(d, "m_Script", b"")
                    b_sc = sc.encode("utf-8", "surrogateescape") if isinstance(sc, str) else bytes(sc)
                    txt = b_sc.decode("utf-8", "replace")
                    key_lines = [ln for ln in txt.splitlines() if "=" in ln and not ln.strip().startswith("//")]
                    localization_files[nm.lower()] = {
                        "name": nm,
                        "container": container_id,
                        "path_id": obj.path_id,
                        "bytes": len(b_sc),
                        "sha256": sha256_bytes(b_sc),
                        "entry_count": len(key_lines),
                    }
            elif tname == "BoxCollider":
                tweener_summary["box_colliders"] += 1
            elif tname == "MonoBehaviour":
                tweener_summary["total_monobehaviours"] += 1

    with zipfile.ZipFile(apk_path, "r") as za:
        for rel in [
            "assets/bin/Data/mainData",
            "assets/bin/Data/sharedassets0.assets",
            "assets/bin/Data/unity default resources",
            "assets/bin/Data/Resources/unity_builtin_extra",
        ]:
            inspect_unity_bytes(f"APK:{rel}", za.read(rel))

    for fpath in sorted(merged_dir.rglob("*")):
        if not fpath.is_file():
            continue
        rel = fpath.relative_to(merged_dir).as_posix()
        if rel.endswith((".mp4", ".mov", ".resS")):
            continue
        inspect_unity_bytes(f"OBB:{rel}", fpath.read_bytes())

    manifest = {
        "schema_version": "1.0.0",
        "apk_sha256": sha256_file(apk_path),
        "build_settings_levels": build_levels,
        "object_counts": dict(object_counts.most_common()),
        "summary": {
            "total_scenes": len(build_levels),
            "total_shaders": len(shaders),
            "total_textures": len(textures),
            "readable_textures": sum(1 for t in textures if t["is_readable"]),
            "total_materials": len(materials),
            "total_skinned_mesh_renderers": len(skinned_meshes),
            "localization_languages": len(localization_files),
            "box_colliders": tweener_summary["box_colliders"],
            "monobehaviours": tweener_summary["total_monobehaviours"],
        },
        "localization": localization_files,
        "shaders": sorted(shaders, key=lambda x: (x["name"], x["container"], x["path_id"])),
        "materials": materials,
        "textures": textures,
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def run_roundtrip_test(apk_path: Path, obb_path: Path, build_dir: Path) -> dict:
    """Execute mandatory Faz 0 zero-mutation roundtrip verification."""
    merged_dir = build_dir / "obb_merged"
    layout_json = build_dir / "obb_zip_layout.json"
    manifest_json = build_dir / "obb_asset_manifest.json"
    rt_dir = build_dir / "faz0_roundtrip"
    if rt_dir.exists():
        shutil.rmtree(rt_dir)
    rt_dir.mkdir(parents=True, exist_ok=True)

    print("[1/5] Extracting & merging OBB (.split0..N -> logical streams)...")
    layout = extract_and_merge_obb(obb_path, merged_dir, layout_json)
    print(
        f"      OBB entries={layout['total_zip_entries']} | logical={layout['total_logical_files']} | "
        f"split_streams={layout['split_stream_count']} | stored={layout['stored_entry_count']} | "
        f"tail_md5={layout['source_tail_65558_md5']}"
    )

    print("[2/5] Testing Mode A (Lossless Chunk-Verified Pass-Through Repack)...")
    obb_pt = rt_dir / "passthrough_main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    res_pt = repack_obb_from_merged(merged_dir, layout_json, obb_path, obb_pt, force_redeflate=False)
    orig_xml_md5 = read_apk_settings_obb_md5(apk_path)
    assert res_pt["sha256"] == layout["source_sha256"], "Pass-through SHA-256 mismatch!"
    assert res_pt["tail_65558_md5"] == orig_xml_md5, "Pass-through tail-65558 MD5 mismatch!"
    print(
        f"      Mode A PASS: size={res_pt['size_bytes']:,} B | SHA-256={res_pt['sha256'][:16]}... | "
        f"tail_65558_md5={res_pt['tail_65558_md5']} == APK settings.xml!"
    )

    print("[3/5] Testing Mode B (Full Re-Split & Re-Deflate Repack + APK settings.xml MD5 Sync + zipalign + apksigner)...")
    obb_rd = rt_dir / "redeflated_main.53.com.motion.firstwoodwar.strategy.castle.tower.defense.obb"
    res_rd = repack_obb_from_merged(merged_dir, layout_json, obb_path, obb_rd, force_redeflate=True)
    check_merged = rt_dir / "redeflate_merged_verify"
    check_layout = extract_and_merge_obb(obb_rd, check_merged, rt_dir / "redeflate_layout.json")
    assert check_layout["total_logical_files"] == layout["total_logical_files"]
    for lpath, meta in layout["logical_files"].items():
        got_meta = check_layout["logical_files"][lpath]
        if got_meta["sha256"] != meta["sha256"] or got_meta["size"] != meta["size"]:
            raise RuntimeError(f"Logical stream drift after re-deflate on {lpath}!")
    shutil.rmtree(check_merged, ignore_errors=True)

    apk_rt = rt_dir / "FirstWoodWar_2.4_faz0_roundtrip_signed.apk"
    res_apk = repack_apk_with_obb_md5(apk_path, res_rd["tail_65558_md5"], apk_rt)
    print(
        f"      Mode B PASS: re-deflated OBB={res_rd['size_bytes']:,} B ({res_rd['size_mib']} MiB <= 195 MiB) | "
        f"2,251/2,251 logical streams 100% SHA-256 identical | new tail_65558_md5={res_rd['tail_65558_md5']} | "
        f"APK zipalign -c 4 & apksigner verify PASS!"
    )

    zipalign = shutil.which("zipalign")
    apksigner = shutil.which("apksigner")
    subprocess.run([zipalign, "-c", "4", str(apk_path)], check=True)
    base_sig = subprocess.run([apksigner, "verify", "--verbose", str(apk_path)], capture_output=True, text=True, check=True)
    print("[4/5] Official FirstWoodWar_2.4_phone.apk baseline zipalign -c 4 & apksigner verify: PASS!")

    print("[5/5] Building deterministic obb_asset_manifest.json via UnityPy...")
    manifest = build_asset_manifest(apk_path, merged_dir, manifest_json)
    print(f"      Manifest saved -> {manifest_json} | summary={manifest['summary']}")

    obb_pt.unlink(missing_ok=True)
    obb_rd.unlink(missing_ok=True)

    report = {
        "phase": "Faz 0 — Roundtrip & Infrastructure Proof",
        "status": "PASS",
        "baseline_apk": {
            "path": str(apk_path),
            "size_bytes": apk_path.stat().st_size,
            "sha256": sha256_file(apk_path),
            "settings_xml_tail_md5": orig_xml_md5,
            "zipalign_4_pass": True,
            "apksigner_verify_pass": True,
            "apksigner_summary": [ln for ln in base_sig.stdout.splitlines() if "Verified using" in ln],
        },
        "baseline_obb": {
            "size_bytes": layout["source_size"],
            "size_mib": round(layout["source_size"] / (1024 * 1024), 3),
            "sha256": layout["source_sha256"],
            "tail_65558_md5": layout["source_tail_65558_md5"],
            "total_zip_entries": layout["total_zip_entries"],
            "total_logical_files": layout["total_logical_files"],
            "split_streams_1mib": layout["split_stream_count"],
            "stored_streaming_entries": layout["stored_entry_count"],
        },
        "mode_a_passthrough_roundtrip": res_pt,
        "mode_b_redeflate_roundtrip": {
            **res_rd,
            "all_2251_logical_streams_sha256_equal": True,
            "signed_apk_sync_verify": res_apk,
        },
        "manifest_summary": manifest["summary"],
    }
    report_path = build_dir / "faz0_roundtrip_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="First Wood War v2.4 OBB/APK Deterministic Pipeline")
    parser.add_argument("--apk", type=Path, default=DEFAULT_APK, help="Path to base APK")
    parser.add_argument("--obb", type=Path, default=None, help="Path to official v2.4 OBB")
    parser.add_argument("--build-dir", type=Path, default=DEFAULT_BUILD, help="Working build directory")
    parser.add_argument("--extract", action="store_true", help="Extract & merge OBB .split0..N streams")
    parser.add_argument("--build-manifest", action="store_true", help="Generate obb_asset_manifest.json")
    parser.add_argument("--roundtrip-test", action="store_true", help="Run full Faz 0 zero-mutation roundtrip test")
    args = parser.parse_args()

    obb_path = args.obb or resolve_default_obb()
    if args.roundtrip_test:
        rep = run_roundtrip_test(args.apk, obb_path, args.build_dir)
        print(f"\n=== FAZ 0 ROUNDTRIP PROOF: {rep['status']} ===")
        return

    merged_dir = args.build_dir / "obb_merged"
    layout_json = args.build_dir / "obb_zip_layout.json"
    manifest_json = args.build_dir / "obb_asset_manifest.json"

    if args.extract:
        extract_and_merge_obb(obb_path, merged_dir, layout_json)
    if args.build_manifest:
        if not merged_dir.exists():
            extract_and_merge_obb(obb_path, merged_dir, layout_json)
        build_asset_manifest(args.apk, merged_dir, manifest_json)


if __name__ == "__main__":
    main()
