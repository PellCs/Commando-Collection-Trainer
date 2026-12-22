#!/usr/bin/env python3
"""Commando Collection offline gameplay patcher v3 (Python 3.8+, standard library).

Supports the exact SWF revisions inspected from the supplied archive.
Close the game before modifying or restoring it. Never edits saves, Steam DLLs,
Steam achievement records, or the menu's actual cheat settings.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import threading
import zlib

MANIFEST = json.loads(r"""{"C2":{"file_sha256":"950b93a7a65f839ef3afc2c5d0197938bc7c7184224dcabede7807ed2d9f4351","body_sha256":"a79ce08066cc6586310b7a1434147ab3997cdfc084cea73f7c35642478df4078","patches":{"god":[[3121093,"960300092c011c","96020005004c17","adjust_life2: bypass damage clamp on fatal hazard path"],[3121148,"960300092c011c","96020005004c17","adjust_life2: bypass damage clamp on fatal hazard path"],[3122363,"960300092c011c","96020005014c17","adjust_life2_inwater"],[3179919,"960300092c011c","96020005014c17","player_die"],[3186771,"960300092c011c","96020005014c17","gameControl"],[3120000,"960a0004010701000000097e013d17","9902000a0099020000009902000000","adjust_life: skip negative health event"],[3179184,"960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e03f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","9605000403097c0349960500040309780349119d02001900960f00050007ffffffff07020000000948013d179902001c00960d000719fcffff0701000000097e013d1799020005009902000000","player_die: preserve fall/acid death, block other damage"],[3179287,"960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e83f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","9605000403097c0349960500040309780349119d02001900960f00050007ffffffff07020000000948013d179902001c00960d000719fcffff0701000000097e013d1799020005009902000000","player_die: preserve fall/acid death, block other damage"]],"fire":[[3245036,"960300092d011c","96020005014c17","attackAction"],[3246159,"960300092d011c","96020005014c17","shootAction"],[3251943,"960300092d011c","96020005014c17","throwAction"],[3254888,"960300092d011c","96020005014c17","tracerAction"],[3262947,"960300092d011c","96020005014c17","@0x31c84a"],[3261862,"960300092d011c","96020005014c17","smasherAction"]],"ammo":[[3162286,"960300092e011c","96020005014c17","@0x303e55"],[3161076,"960300092e011c","96020005014c17","add_weapon"],[3192770,"960300092e011c","96020005014c17","@0x30b770"],[3193185,"960300092e011c","96020005014c17","@0x30b770"]]},"god_regions":[[3120000,"960a0004010701000000097e013d17","960a0004010701000000097e013d17","9902000a0099020000009902000000","9902000a0099020000009902000000"],[3121093,"960300092c011c","96020005014c17","96020005014c17","96020005004c17"],[3121148,"960300092c011c","96020005014c17","96020005014c17","96020005004c17"],[3122363,"960300092c011c","96020005014c17","96020005014c17","96020005014c17"],[3179184,"960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e03f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e03f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e03f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","9605000403097c0349960500040309780349119d02001900960f00050007ffffffff07020000000948013d179902001c00960d000719fcffff0701000000097e013d1799020005009902000000"],[3179287,"960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e83f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e83f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","960f000500060000000000000000040408da1c960900060000d03f000000000c960900060000e83f00000000470c960700070100000008441c9602000845520b96080007020000000948013d17","9605000403097c0349960500040309780349119d02001900960f00050007ffffffff07020000000948013d179902001c00960d000719fcffff0701000000097e013d1799020005009902000000"],[3179919,"960300092c011c","96020005014c17","96020005014c17","96020005014c17"],[3186771,"960300092c011c","96020005014c17","96020005014c17","96020005014c17"]]},"C2e":{"file_sha256":"3678d761adf088831b367f5e1c9667f9bac5d8dc726dfeb4d34d798bd156d159","body_sha256":"53270d3e428e3f322fb761fe0a91f780d3558787e703e5c9a5a581949030e514","patches":{"god":[[12150532,"960300094d011c","96020005004c17","adjust_life2: bypass damage clamp on fatal hazard path"],[12150587,"960300094d011c","96020005004c17","adjust_life2: bypass damage clamp on fatal hazard path"],[12151803,"960300094d011c","96020005014c17","adjust_life2_inwater"],[12210495,"960300094d011c","96020005014c17","player_die"],[12218187,"960300094d011c","96020005014c17","gameControl"],[12149459,"960a000401070100000009b9013d17","9902000a0099020000009902000000","adjust_life: skip negative health event"],[12209755,"96100005000600000000000000000404096b011c960900060000d03f000000000c960900060000d03f00000000470c9607000701000000084e1c9602000855520b96080007020000000974013d17","960500040309bf0349960500040309bb0349119d02001900960f00050007ffffffff07020000000974013d179902001d00960d000719fcffff070100000009b9013d179902000600990200000017","player_die: preserve fall/acid death, block other damage"],[12209859,"96100005000600000000000000000404096b011c960900060000d03f000000000c960900066666d63f66666666470c9607000701000000084e1c9602000855520b96080007020000000974013d17","960500040309bf0349960500040309bb0349119d02001900960f00050007ffffffff07020000000974013d179902001d00960d000719fcffff070100000009b9013d179902000600990200000017","player_die: preserve fall/acid death, block other damage"]],"fire":[[12277827,"960300094e011c","96020005014c17","attackAction"],[12278973,"960300094e011c","96020005014c17","shootAction"],[12284847,"960300094e011c","96020005014c17","throwAction"],[12287857,"960300094e011c","96020005014c17","tracerAction"],[12296115,"960300094e011c","96020005014c17","@0xbb9e1a"],[12295015,"960300094e011c","96020005014c17","smasherAction"]],"ammo":[[12192650,"960300094f011c","96020005014c17","@0xba0931"],[12191440,"960300094f011c","96020005014c17","add_weapon"],[12224692,"960300094f011c","96020005014c17","@0xba8862"],[12225154,"960300094f011c","96020005014c17","@0xba8862"]]},"god_regions":[[12149459,"960a000401070100000009b9013d17","960a000401070100000009b9013d17","9902000a0099020000009902000000","9902000a0099020000009902000000"],[12150532,"960300094d011c","96020005014c17","96020005014c17","96020005004c17"],[12150587,"960300094d011c","96020005014c17","96020005014c17","96020005004c17"],[12151803,"960300094d011c","96020005014c17","96020005014c17","96020005014c17"],[12209755,"96100005000600000000000000000404096b011c960900060000d03f000000000c960900060000d03f00000000470c9607000701000000084e1c9602000855520b96080007020000000974013d17","96100005000600000000000000000404096b011c960900060000d03f000000000c960900060000d03f00000000470c9607000701000000084e1c9602000855520b96080007020000000974013d17","96100005000600000000000000000404096b011c960900060000d03f000000000c960900060000d03f00000000470c9607000701000000084e1c9602000855520b96080007020000000974013d17","960500040309bf0349960500040309bb0349119d02001900960f00050007ffffffff07020000000974013d179902001d00960d000719fcffff070100000009b9013d179902000600990200000017"],[12209859,"96100005000600000000000000000404096b011c960900060000d03f000000000c960900066666d63f66666666470c9607000701000000084e1c9602000855520b96080007020000000974013d17","96100005000600000000000000000404096b011c960900060000d03f000000000c960900066666d63f66666666470c9607000701000000084e1c9602000855520b96080007020000000974013d17","96100005000600000000000000000404096b011c960900060000d03f000000000c960900066666d63f66666666470c9607000701000000084e1c9602000855520b96080007020000000974013d17","960500040309bf0349960500040309bb0349119d02001900960f00050007ffffffff07020000000974013d179902001d00960d000719fcffff070100000009b9013d179902000600990200000017"],[12210495,"960300094d011c","96020005014c17","96020005014c17","96020005014c17"],[12218187,"960300094d011c","96020005014c17","96020005014c17","96020005014c17"]]},"C2w":{"file_sha256":"d0e3e5203be964dcaccbf19bcaf0ca639a99d3f05caf06965806ec5eea1fde5d","body_sha256":"27496bc2e49d16c72168ff81b680267a0ea66d1c070d941d1ef2a7ca8fa0c3f9","patches":{"god":[[21476842,"9603000988021c","96020005004c17","adjust_life2: bypass damage clamp on fatal hazard path"],[21476897,"9603000988021c","96020005004c17","adjust_life2: bypass damage clamp on fatal hazard path"],[21478178,"9603000988021c","96020005014c17","adjust_life2_inwater"],[21539129,"9603000988021c","96020005014c17","player_die"],[21546167,"9603000988021c","96020005014c17","gameControl"],[21475702,"960a000401070100000009de023d17","9902000a0099020000009902000000","adjust_life: skip negative health event"],[21538368,"96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e03f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","960500040309de0449960500040309da0449119d02001900960f00050007ffffffff070200000009ac023d179902001d00960d000719fcffff070100000009de023d179902000600990200000017","player_die: preserve fall/acid death, block other damage"],[21538472,"96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e83f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","960500040309de0449960500040309da0449119d02001900960f00050007ffffffff070200000009ac023d179902001d00960d000719fcffff070100000009de023d179902000600990200000017","player_die: preserve fall/acid death, block other damage"]],"fire":[[21605123,"9603000989021c","96020005014c17","attackAction"],[21606244,"9603000989021c","96020005014c17","shootAction"],[21612886,"9603000989021c","96020005014c17","throwAction"],[21615891,"9603000989021c","96020005014c17","tracerAction"],[21624119,"9603000989021c","96020005014c17","@0x149f399"],[21623009,"9603000989021c","96020005014c17","smasherAction"]],"ammo":[[21520524,"960300098a021c","96020005014c17","@0x1485e18"],[21519275,"960300098a021c","96020005014c17","add_weapon"],[21552402,"960300098a021c","96020005014c17","@0x148dcc0"],[21552881,"960300098a021c","96020005014c17","@0x148dcc0"]]},"god_regions":[[21475702,"960a000401070100000009de023d17","960a000401070100000009de023d17","9902000a0099020000009902000000","9902000a0099020000009902000000"],[21476842,"9603000988021c","96020005014c17","96020005014c17","96020005004c17"],[21476897,"9603000988021c","96020005014c17","96020005014c17","96020005004c17"],[21478178,"9603000988021c","96020005014c17","96020005014c17","96020005014c17"],[21538368,"96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e03f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e03f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e03f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","960500040309de0449960500040309da0449119d02001900960f00050007ffffffff070200000009ac023d179902001d00960d000719fcffff070100000009de023d179902000600990200000017"],[21538472,"96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e83f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e83f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","96100005000600000000000000000404097b011c960900060000d03f000000000c960900060000e83f00000000470c9607000701000000087d1c960200087e520b960800070200000009ac023d17","960500040309de0449960500040309da0449119d02001900960f00050007ffffffff070200000009ac023d179902001d00960d000719fcffff070100000009de023d179902000600990200000017"],[21539129,"9603000988021c","96020005014c17","96020005014c17","96020005014c17"],[21546167,"9603000988021c","96020005014c17","96020005014c17","96020005014c17"]]},"C2x":{"file_sha256":"a35df6405788522c56c9d66bf04c92e4010a7e4f4cf1f5448068533b4c3c324e","body_sha256":"b9a50553f190f9bc5e7eb68391a9fef9a1c472181396f2cd18ddfe7043fd168a","patches":{"god":[[41930364,"606c66e80c","2602020202","LiveObjBaseController/hited"],[41930381,"240275d5d0668d0124020d040000240075d5","d1600566de101301000047d0240068960102","Hero-only hit: permit killFloor sentinel and reset hit cooldown"]],"fire":[[41998703,"606c66e90c","2602020202","Bullet/data"]],"ammo":[[41935511,"606c66ea0c","2602020202","HeroController/startAttack"],[41935557,"606c66ea0c","2602020202","HeroController/startAttack"]]},"god_regions":[[41930364,"606c66e80c","2602020202","2602020202","2602020202"],[41930381,"240275d5d0668d0124020d040000240075d5","240275d5d0668d0124020d040000240075d5","103d0100d0668d0124020d040000240075d5","d1600566de101301000047d0240068960102"]]},"C3":{"file_sha256":"61b1e8a402ea77023fdf7b6996d7f3a76dda9902f18209642873781bf349bdc4","body_sha256":"7212fe92de4bc3dc043f23b01bf33801a92d2d845257ca48e991a2de354655b3","patches":{"god":[[3234025,"608f0166a525","260202020202","ControlSelf/beBeatn"],[3205231,"608f0166a52512250000","d166cb0c2f0213250000","Player: preserve lethal Infinity damage"],[3233644,"60ed11762a120500002960f01a961201000047","d166cb0c2f0213090000470202020202020202","ControlSelf: allow only Infinity hazard hit through"]],"fire":[[3187005,"608f0166a625","260202020202","Bullet/selfAttack"]],"ammo":[[2738043,"608f0166a725","260202020202","$WeaponControl/fireScript"],[2738139,"608f0166a725","260202020202","$WeaponControl/fireScript"],[2740130,"608f0166a725","260202020202","$WeaponControl/setFire"]]},"god_regions":[[3205231,"608f0166a52512250000","26020202020212250000","26020202020212250000","d166cb0c2f0213250000"],[3233637,"27d6208031","27d6208031","10ff020002","27d6208031"],[3233644,"60ed11762a120500002960f01a961201000047","60ed11762a120500002960f01a961201000047","60ed11762a120500002960f01a961201000047","d166cb0c2f0213090000470202020202020202"],[3234025,"608f0166a525","260202020202","260202020202","260202020202"]]}}""")
VERSIONS = tuple(MANIFEST)
LABELS = {"god": "God Mode (Fall-Safe)", "fire": "Fire Boost", "ammo": "Infinite Ammo"}
BACKUP_SUFFIX = ".commando-original"

class TrainerError(Exception):
    pass

def digest(data):
    return hashlib.sha256(data).hexdigest()

def unpack_swf(raw, path):
    if len(raw) < 8 or raw[:3] != b"CWS" or raw[3] != 15:
        raise TrainerError(f"{path.name}: not the supported compressed SWF revision.")
    size = struct.unpack_from("<I", raw, 4)[0]
    if size > 300_000_000 or size < 8:
        raise TrainerError(f"{path.name}: unexpected SWF size.")
    try:
        body = bytearray(zlib.decompress(raw[8:]))
    except zlib.error as exc:
        raise TrainerError(f"{path.name}: invalid compressed data.") from exc
    if size != len(body) + 8:
        raise TrainerError(f"{path.name}: SWF length mismatch.")
    return body

def inspect_file(raw, version, path):
    """Return the normalized original body and the currently active feature set.

    Every patch site must match exactly either its original or its modified
    instruction sequence; after normalization, the entire body must match the
    inspected original. Reject mixed or unknown edits instead of guessing.
    """
    record = MANIFEST[version]
    body = unpack_swf(raw, path)
    enabled = set()
    # God Mode has three supported generations. Validate every region
    # against the same complete version; refuse mixed or unknown patches.
    states = []
    for variant in range(4):
        if all(body[offset:offset + len(bytes.fromhex(original))] == bytes.fromhex(region[variant])
               for offset, original, *rest in record["god_regions"]
               for region in [[original, *rest]]):
            states.append(variant)
    if len(states) != 1:
        raise TrainerError(f"{version}: unrecognized or partial God Mode modifications.")
    state = states[0]
    for offset, original, *_ in record["god_regions"]:
        body[offset:offset + len(bytes.fromhex(original))] = bytes.fromhex(original)
    if state == 3:
        enabled.add("god")
    elif state in (1, 2):
        enabled.add(f"legacy_god_{state}")
    for feature, sites in record["patches"].items():
        if feature == "god":
            continue
        flags = []
        for offset, original_hex, modified_hex, _ in sites:
            original, modified = bytes.fromhex(original_hex), bytes.fromhex(modified_hex)
            actual = body[offset:offset + len(original)]
            if actual == original:
                flags.append(False)
            elif actual == modified:
                flags.append(True)
                body[offset:offset + len(original)] = original
            else:
                raise TrainerError(f"{version}: unfamiliar bytes at a gameplay patch site.")
        if all(flags):
            enabled.add(feature)
        elif any(flags):
            raise TrainerError(f"{version}: inconsistent partial modifications.")
    if digest(body) != record["body_sha256"]:
        raise TrainerError(f"{version}: unrecognized game revision. "
                           "This trainer does not support the installed update.")
    return body, enabled

def checked_backup(path, version):
    backup = path.with_name(path.name + BACKUP_SUFFIX)
    if not backup.exists():
        return backup, None
    raw = backup.read_bytes()
    _, active = inspect_file(raw, version, backup)
    if active:
        raise TrainerError(f"{version}: the backup itself is modified.")
    return backup, raw

def normalize_root(location):
    root = Path(location).expanduser().resolve()
    # Accept the Steam game directory or its Data directory.
    if (root / "Data").is_dir():
        root = root / "Data"
    if not any((root / v / (v + ".swf")).is_file() for v in VERSIONS):
        raise TrainerError("Choose the Commando Collection installation folder or its Data folder.")
    return root

def steam_libraries():
    """Every Steam library folder we can find, including ones on other drives."""
    steam_dirs = []
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
                steam_dirs.append(Path(winreg.QueryValueEx(key, "SteamPath")[0]))
        except OSError:
            pass
        for env in ("ProgramFiles(x86)", "ProgramFiles"):
            if os.environ.get(env):
                steam_dirs.append(Path(os.environ[env]) / "Steam")
    else:
        steam_dirs.append(Path.home() / ".steam" / "steam")
    libraries = list(steam_dirs)
    for steam in steam_dirs:
        try:
            text = (steam / "steamapps" / "libraryfolders.vdf").read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        libraries += [Path(p.replace("\\\\", "\\")) for p in re.findall(r'"path"\s+"([^"]+)"', text)]
    return libraries

def find_default_root():
    for library in steam_libraries():
        path = library / "steamapps" / "common" / "Commando Collection" / "Data"
        if path.is_dir():
            return str(path)
    return ""

def ensure_not_running():
    if os.name != "nt":
        return
    try:
        proc = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Game.exe", "/FO", "CSV", "/NH"],
                              capture_output=True, text=True, errors="replace",
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=10)
    except (OSError, subprocess.SubprocessError):
        # The operator is still required to close the game manually.
        return
    if any(line.lstrip().lower().startswith('"game.exe"') for line in proc.stdout.splitlines()):
        raise TrainerError("Game.exe appears to be running. Close Commando Collection first.")

def write_temp(path, content):
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.trainer-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        Path(tmp).unlink(missing_ok=True)
        raise
    return Path(tmp)

def view_status(location, versions, log=print):
    root = normalize_root(location)
    for version in versions:
        file = root / version / (version + ".swf")
        if not file.is_file():
            log(f"{version}: not installed.")
            continue
        try:
            _, active = inspect_file(file.read_bytes(), version, file)
            backup, original = checked_backup(file, version)
            state = ", ".join([LABELS[k] for k in LABELS if k in active] + ([f"Legacy God Mode (v{v}; upgrade available)" for v in (1, 2) if f"legacy_god_{v}" in active])) or "Original / unmodified"
            log(f"{version}: {state} | Backup: {'available' if original is not None else 'none'}")
        except (OSError, TrainerError) as exc:
            log(f"{version}: {exc}")

def change(location, versions, features, log=print):
    if not versions:
        raise TrainerError("Select at least one playable edition.")
    if not features <= LABELS.keys():
        raise TrainerError("Unknown feature.")
    root = normalize_root(location)
    ensure_not_running()
    staged = []
    committed = []
    # Prepare and validate everything before replacing any SWF.
    try:
        for version in versions:
            path = root / version / (version + ".swf")
            if not path.is_file():
                raise TrainerError(f"{version}: missing {path}.")
            raw = path.read_bytes()
            log(f"{version}: checking installed file...")
            body, active = inspect_file(raw, version, path)
            backup, backup_raw = checked_backup(path, version)
            if backup_raw is None:
                if active:
                    raise TrainerError(f"{version}: modified file without a verified backup. "
                                       "Use Steam's Verify integrity of game files to restore the original.")
                backup_raw = raw
            if active == features:
                log(f"{version}: already in the requested state.")
                continue
            if features:
                for feature in features:
                    for offset, original_hex, modified_hex, _ in MANIFEST[version]["patches"][feature]:
                        original, modified = bytes.fromhex(original_hex), bytes.fromhex(modified_hex)
                        if len(original) != len(modified) or body[offset:offset + len(original)] != original:
                            raise TrainerError(f"{version}: patch validation failed.")
                        body[offset:offset + len(original)] = modified
                output = backup_raw[:8] + zlib.compress(body, 6)
            else:
                output = backup_raw
            # Re-decode the exact output and validate all sites and the whole normalized body.
            _, result_active = inspect_file(output, version, path)
            if result_active != features:
                raise TrainerError(f"{version}: output verification failed.")
            staged.append({"version": version, "path": path, "backup": backup,
                           "old": raw, "backup_raw": backup_raw, "tmp": write_temp(path, output)})
        ensure_not_running()
        for item in staged:
            path, backup = item["path"], item["backup"]
            if digest(path.read_bytes()) != digest(item["old"]):
                raise TrainerError(f"{item['version']}: file changed while preparing the patch.")
            # Never overwrite an existing backup.
            if not backup.exists():
                try:
                    with backup.open("xb") as stream:
                        stream.write(item["backup_raw"])
                        stream.flush()
                        os.fsync(stream.fileno())
                except FileExistsError:
                    pass
                except Exception:
                    backup.unlink(missing_ok=True)
                    raise
            if backup.read_bytes() != item["backup_raw"]:
                raise TrainerError(f"{item['version']}: backup changed during operation.")
        for item in staged:
            os.replace(item["tmp"], item["path"])
            committed.append(item)
            log(f"{item['version']}: {'modified' if features else 'original restored'}.")
    except Exception:
        for item in reversed(committed):
            try:
                restore_tmp = write_temp(item["path"], item["old"])
                os.replace(restore_tmp, item["path"])
                log(f"{item['version']}: rolled back after an error.")
            except OSError as exc:
                log(f"{item['version']}: automatic rollback failed: {exc}. Original backup: {item['backup']}")
        raise
    finally:
        for item in staged:
            item["tmp"].unlink(missing_ok=True)
    log("Done. You may start the game.")

ICON_PNG = (
    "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"
)

def launch_gui():
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
    except ImportError:
        raise TrainerError("Tkinter is unavailable. Run this script with --help for the command-line interface.")
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CommandoTrainer")
        except Exception:
            pass

    BG, PANEL, LINE = "#1d241d", "#283127", "#465244"
    INK, MUTED, AMBER, RED, GREEN = "#ece8d8", "#a3ac99", "#e8a92b", "#e8775a", "#9cc17a"

    win = tk.Tk()
    win.title("Commando Collection Trainer")
    icon = tk.PhotoImage(data=ICON_PNG)
    win.iconphoto(True, icon)
    win.configure(bg=BG)
    scale = max(1.0, win.winfo_fpixels("1i") / 96)
    def px(n):
        return int(n * scale)
    height = min(px(730), win.winfo_screenheight() - px(80))
    win.geometry(f"{px(680)}x{height}")
    win.minsize(px(640), min(px(660), height))
    head = "Bahnschrift" if os.name == "nt" else "DejaVu Sans"
    body = "Segoe UI" if os.name == "nt" else "DejaVu Sans"
    busy = tk.BooleanVar(value=False)
    states = {}
    controls = []

    def label(parent, text, size=10, color=INK, font=body, bold=False):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                        font=(font, size, "bold" if bold else "normal"), anchor="w", justify="left")

    def button(parent, text, command, primary=False):
        bg, fg = (AMBER, "#1a1a12") if primary else (PANEL, INK)
        b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg, relief="flat", bd=0,
                      activebackground="#f5bd4c" if primary else LINE, activeforeground=fg,
                      disabledforeground="#6f7569", cursor="hand2", padx=px(16), pady=px(7),
                      font=(body, 10, "bold" if primary else "normal"),
                      highlightthickness=2, highlightbackground=BG, highlightcolor=INK)
        controls.append(b)
        return b

    outer = tk.Frame(win, bg=BG, padx=px(24), pady=px(18))
    outer.pack(fill="both", expand=True)

    # Header with a hazard stripe
    label(outer, "COMMANDO COLLECTION", 22, INK, head, True).pack(fill="x")
    label(outer, "Offline gameplay trainer v3. Close the game before you apply or restore.",
          10, MUTED).pack(fill="x")
    stripe = tk.Canvas(outer, height=px(8), bg=AMBER, highlightthickness=0)
    stripe.pack(fill="x", pady=(px(10), px(14)))
    def draw_stripe(event):
        stripe.delete("all")
        for x in range(0, event.width + px(20), px(20)):
            stripe.create_polygon(x, 0, x + px(10), 0, x + px(2), px(8), x - px(8), px(8), fill=BG)
    stripe.bind("<Configure>", draw_stripe)

    # Folder
    label(outer, "Game folder", 11, INK, head).pack(fill="x")
    folder = tk.Frame(outer, bg=BG)
    folder.pack(fill="x", pady=(px(5), px(14)))
    location = tk.StringVar(value=find_default_root())
    entry = tk.Entry(folder, textvariable=location, bg=PANEL, fg=INK, insertbackground=INK,
                     disabledbackground=PANEL, relief="flat", font=(body, 10),
                     highlightthickness=1, highlightbackground=LINE, highlightcolor=AMBER)
    entry.pack(side="left", fill="x", expand=True, ipady=px(6))
    controls.append(entry)
    def browse():
        selected = filedialog.askdirectory(title="Select Commando Collection or its Data folder")
        if selected:
            location.set(selected)
            scan()
    button(folder, "Browse", browse).pack(side="left", padx=(px(8), 0))
    entry.bind("<Return>", lambda e: scan())

    # Editions
    label(outer, "Editions (click to include or exclude)", 11, INK, head).pack(fill="x")
    tiles = tk.Frame(outer, bg=BG)
    tiles.pack(fill="x", pady=(px(5), px(14)))
    chosen = {v: tk.BooleanVar(value=False) for v in VERSIONS}
    tile_widgets = {}
    def paint_tile(v):
        tile, name, info = tile_widgets[v]
        text, color = states.get(v, ("Checking", MUTED))
        on = chosen[v].get()
        tile.configure(highlightbackground=AMBER if on else LINE,
                       state="disabled" if text == "Not found" or busy.get() else "normal")
        name.set(f"{v}\n{text}")
        tile.configure(fg=color, selectcolor=PANEL)
    for i, v in enumerate(VERSIONS):
        name = tk.StringVar()
        tile = tk.Checkbutton(tiles, textvariable=name, variable=chosen[v], indicatoron=False,
                              bg=PANEL, activebackground=LINE, activeforeground=INK, relief="flat",
                              offrelief="flat", bd=0, highlightthickness=2, highlightcolor=INK,
                              font=(body, 10, "bold"), height=3, cursor="hand2",
                              command=lambda v=v: paint_tile(v))
        tile.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else px(6), 0))
        tiles.columnconfigure(i, weight=1, uniform="tile")
        tile_widgets[v] = (tile, name, None)

    # Modifications as switches
    label(outer, "Modifications (Apply sets selected editions to exactly these switches)", 11, INK, head).pack(fill="x")
    panel = tk.Frame(outer, bg=PANEL)
    panel.pack(fill="x", pady=(px(5), px(14)))
    hints = {"god": "Blocks combat damage. Fatal hazards like falls still apply.",
             "fire": "Turns on the Fire Boost gameplay behavior.",
             "ammo": "Turns on the Infinite Ammo gameplay behavior."}
    features = {f: tk.BooleanVar(value=False) for f in LABELS}
    switches = []
    def draw_switch(canvas, var):
        canvas.delete("all")
        on = var.get()
        canvas.create_line(px(13), px(13), px(39), px(13), width=px(22), capstyle="round",
                           fill=AMBER if on else LINE)
        x = px(39) if on else px(13)
        canvas.create_oval(x - px(8), px(5), x + px(8), px(21), fill=BG if on else MUTED, outline="")
    for f, title in LABELS.items():
        row = tk.Frame(panel, bg=PANEL, padx=px(14), pady=px(7), cursor="hand2")
        row.pack(fill="x")
        sw = tk.Canvas(row, width=px(52), height=px(26), bg=PANEL, takefocus=1,
                       highlightthickness=1, highlightbackground=PANEL, highlightcolor=INK)
        sw.pack(side="right")
        text = tk.Frame(row, bg=PANEL)
        text.pack(side="left", fill="x", expand=True)
        parts = [row, sw, text, label(text, title, 11, bold=True), label(text, hints[f], 9, MUTED)]
        parts[3].pack(fill="x")
        parts[4].pack(fill="x")
        def flip(event=None, var=features[f], canvas=sw):
            if not busy.get():
                var.set(not var.get())
                draw_switch(canvas, var)
        for w in parts:
            w.bind("<Button-1>", flip)
        sw.bind("<space>", flip)
        sw.bind("<Return>", flip)
        draw_switch(sw, features[f])
        switches.append((sw, features[f]))

    actions = tk.Frame(outer, bg=BG)
    actions.pack(fill="x", pady=(0, px(10)))

    note = label(outer, "Achievements are not modified or guaranteed. Not recommended for online or leaderboard play.", 9, MUTED)
    note.pack(side="bottom", fill="x", pady=(px(8), 0))
    output = tk.Text(outer, height=5, wrap="word", bg="#151a15", fg=INK, relief="flat",
                     padx=px(10), pady=px(8), font=(body, 9), state="disabled")
    output.configure(highlightthickness=0)
    output.pack(fill="both", expand=True)
    output.tag_configure("error", foreground=RED)

    def append(line):
        output.configure(state="normal")
        output.insert("end", line + "\n", "error" if "ERROR" in line or "failed" in line else "")
        output.see("end")
        output.configure(state="disabled")
    def log(line):
        win.after(0, append, line)

    def set_busy(value):
        busy.set(value)
        for c in controls:
            c.configure(state="disabled" if value else "normal")
        for v in VERSIONS:
            paint_tile(v)

    def read_states(root_text):
        result = {}
        try:
            root = normalize_root(root_text) if root_text else None
        except (OSError, TrainerError):
            root = None
        for v in VERSIONS:
            path = root / v / (v + ".swf") if root else None
            if path is None or not path.is_file():
                result[v] = ("Not found", MUTED)
                continue
            try:
                _, active = inspect_file(path.read_bytes(), v, path)
                result[v] = ("Modified", AMBER) if active else ("Original", GREEN)
            except (OSError, TrainerError) as exc:
                result[v] = ("Unsupported", RED)
                log(f"ERROR: {exc}")
        return root, result

    def finish(root, result, select_all):
        states.update(result)
        for v in VERSIONS:
            usable = result[v][0] in ("Original", "Modified")
            if not usable:
                chosen[v].set(False)
            elif select_all:
                chosen[v].set(True)
        set_busy(False)
        if root is None:
            append("Game folder not found. Use Browse to select your Commando Collection folder.")

    def start(job, select_all=False):
        root_text = location.get().strip()
        set_busy(True)
        def worker():
            try:
                job(root_text)
            except Exception as exc:
                log(f"ERROR: {exc}")
            try:
                root, result = read_states(root_text)
            except Exception as exc:
                log(f"ERROR: {exc}")
                root, result = None, {v: ("Not found", MUTED) for v in VERSIONS}
            win.after(0, finish, root, result, select_all)
        threading.Thread(target=worker, daemon=False).start()

    def scan():
        if not busy.get():
            states.clear()
            start(lambda root: None, select_all=True)

    def run(mode):
        versions = [v for v in VERSIONS if chosen[v].get()]
        wanted = {f for f, var in features.items() if var.get()} if mode == "apply" else set()
        if not versions:
            messagebox.showerror("No editions selected", "Select at least one installed edition.")
        elif mode == "apply" and not wanted:
            messagebox.showinfo("No modifications selected",
                                "Switch on at least one modification, or use Restore originals.")
        else:
            start(lambda root: change(root, versions, wanted, log))

    button(actions, "Apply modifications", lambda: run("apply"), primary=True).pack(side="left")
    button(actions, "Restore originals", lambda: run("restore")).pack(side="left", padx=(px(8), 0))
    button(actions, "Rescan", scan).pack(side="right")

    def close():
        if busy.get():
            messagebox.showinfo("Still working", "Wait until the file operation is finished before closing.")
        else:
            win.destroy()
    win.protocol("WM_DELETE_WINDOW", close)

    if os.name == "nt":  # dark title bar where Windows supports it
        try:
            import ctypes
            win.update_idletasks()
            on = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                ctypes.windll.user32.GetParent(win.winfo_id()), 20, ctypes.byref(on), ctypes.sizeof(on))
        except Exception:
            pass
    scan()
    win.mainloop()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", help="Commando Collection installation folder or Data folder")
    parser.add_argument("--edition", nargs="+", choices=VERSIONS, default=list(VERSIONS),
                        help="Playable editions; defaults to all five")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Apply exactly the selected options")
    mode.add_argument("--restore", action="store_true", help="Restore verified original SWFs")
    mode.add_argument("--status", action="store_true", help="Check current patch status")
    parser.add_argument("--god", action="store_true", help="Enable combat protection with fatal hazard handling preserved")
    parser.add_argument("--fire", action="store_true", help="Enable Fire Boost gameplay behavior")
    parser.add_argument("--ammo", action="store_true", help="Enable Infinite Ammo gameplay behavior")
    args = parser.parse_args()
    if not (args.apply or args.restore or args.status):
        launch_gui()
        return
    if not args.path:
        parser.error("--path is required for command-line operations.")
    if args.status:
        view_status(args.path, args.edition)
        return
    features = {k for k in LABELS if getattr(args, k)} if args.apply else set()
    if args.apply and not features:
        parser.error("Select --god, --fire, and/or --ammo, or use --restore.")
    change(args.path, args.edition, features)

if __name__ == "__main__":
    # Windowed builds (.pyw / --noconsole) have no console streams.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    try:
        main()
    except (OSError, TrainerError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
