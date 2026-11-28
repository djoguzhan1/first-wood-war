"""Simulate spent/canSpent patch IL for human vs AI resource instances."""
from pathlib import Path

import dnfile

from patch_all_mod import (
    APP_PLAYER_MAIN_LDSFLD,
    CANSPENT_FAT_LANDING_OFF,
    CANSPENT_FAT_PREFIX,
    PLAYER_MAIN_RESOURCES_LDFLD,
    SPENT_BOT_LANDING_OFF,
    SPENT_PREFIX,
)

BAK = Path(
    r"c:\Users\salat\Downloads\sohbet\apk_analysis_temp\first-wood-war"
    r"\apk_extracted\assets\bin\Data\Managed\Assembly-UnityScript.dll.bak"
)


def simulate_spent(is_human: bool) -> str:
    """Return path taken through spent prefix."""
    if is_human:
        return "HUMAN: this==App.playerMain.resources -> ceq true -> ret (no spend)"
    return f"AI: ceq false -> brfalse.s +3 -> byte {SPENT_BOT_LANDING_OFF} vanilla spend IL"


def simulate_canspent(is_human: bool) -> str:
    if is_human:
        return "HUMAN: ceq true -> ret (stack=1, always affordable)"
    return (
        f"AI: ceq false -> brfalse.s +1 -> byte {CANSPENT_FAT_LANDING_OFF} "
        "vanilla canSpent (real wood check)"
    )


def main():
    print("=== Patch byte proof ===")
    print(f"SPENT_PREFIX ({len(SPENT_PREFIX)}b): {SPENT_PREFIX.hex()}")
    print(f"CANSPENT_FAT_PREFIX ({len(CANSPENT_FAT_PREFIX)}b): {CANSPENT_FAT_PREFIX.hex()}")
    assert SPENT_PREFIX[1:6] == APP_PLAYER_MAIN_LDSFLD
    assert SPENT_PREFIX[6:8] == bytes([0x2C, 0x0A])
    assert SPENT_PREFIX[8:13] == PLAYER_MAIN_RESOURCES_LDFLD
    assert SPENT_PREFIX[13:15] == bytes([0xFE, 0x01])
    assert CANSPENT_FAT_PREFIX[13:15] == bytes([0xFE, 0x01])
    assert CANSPENT_FAT_PREFIX[15:18] == bytes([0x2C, 0x01, 0x2A])
    assert len(CANSPENT_FAT_PREFIX) == 18

    data = BAK.read_bytes()
    pe = dnfile.dnPE(str(BAK))

    def bounds(rva):
        base = pe.get_offset_from_rva(rva)
        fmt = data[base] & 3
        if fmt == 2:
            return base + 1, data[base] >> 2
        return base + 12, int.from_bytes(data[base + 4 : base + 8], "little")

    for mn, landing in (("spent", SPENT_BOT_LANDING_OFF), ("canSpent", CANSPENT_FAT_LANDING_OFF)):
        for trow in pe.net.mdtables.TypeDef:
            if str(trow.TypeName) != "PlayerResources":
                continue
            for idx in trow.MethodList:
                if str(idx.row.Name) != mn:
                    continue
                m = idx.row
                if not m.Rva:
                    continue
                base = pe.get_offset_from_rva(m.Rva)
                if (data[base] & 3) == 2 and mn == "canSpent":
                    continue
                co, sz = bounds(m.Rva)
                land_byte = data[co + landing]
                print(f"vanilla {mn}@{co} byte@{landing}=0x{land_byte:02x} sz={sz}")

    print("\n=== Logical paths ===")
    for label, is_human in (("Human", True), ("AI", False)):
        print(f"\n{label}:")
        print(f"  spent: {simulate_spent(is_human)}")
        print(f"  canSpent: {simulate_canspent(is_human)}")

    print("\n=== Flowchart ===")
    print(
        """
spent/canSpent entry
  |
  v
ldarg.0 (this PlayerResources)
ldsfld App.playerMain
brfalse.s +10 -> byte 18 (null: vanilla, no ldfld NRE)
ldfld PlayerMain.resources
ceq
  |
  +-- TRUE (human HUD resources) --+-- spent: ret (free)
  |                                 +-- canSpent: ret (ceq=1 on stack)
  |
  +-- FALSE (AI resources) -- brfalse.s -> byte 18 vanilla IL
"""
    )


if __name__ == "__main__":
    main()
