"""Build a Tahoe EFI from pinned releases, or validate a personalized copy."""
import argparse
from hashlib import sha256
from pathlib import Path
import os
import plistlib
import secrets
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "build" / "EFI"
ASSETS = {
    "SimpleHDA": (
        "laobamac/SimpleHDA/releases/download/v1.0.3/SimpleHDA-Tahoe-v1.0.3-RELEASE.zip",
        "b7876d9dc18da056d9dd9467fc4a2efc6bc8b64daeccf6a023770096c0a8dc3e"),
    "IntelSSTDMIC": (
        "qqaoshi888/IntelSSTDMIC/releases/download/1.0.9/IntelSSTDMIC.kext.zip",
        "e4b58a6bd7358990d6084f97564dddf62eede007f3518fdf97488ee311f65b13"),
    "BTLEAdvFixup": (
        "retropineaple/ForbiddenItlwm/releases/download/v0.8.0-alpha.2/BTLEAdvFixup-0.9.15-Tahoe.zip",
        "bc47004756fb289946c460a5d3ee9dfbc0f8b10a484fc10c3b041ed849e6268c"),
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def install(name, folder, work, offline):
    url, digest = ASSETS[name]
    archive = (offline or work) / Path(url).name
    print("校验并安装", name, flush=True)
    if not offline:
        subprocess.run(["curl", "-fsSL", "--proto", "=https", "--max-time", "180",
                        "--retry", "2", "-o", str(archive), "https://github.com/" + url], check=True)
    require(sha256(archive.read_bytes()).hexdigest() == digest, name + " 压缩包校验失败")
    bundle = name + ".kext"
    with ZipFile(archive) as z:
        for item in z.infolist():
            parts = Path(item.filename).parts
            if bundle not in parts or item.is_dir() or "__MACOSX" in parts:
                continue
            require(".." not in parts, "非法文件路径")
            out = folder.joinpath(*parts[parts.index(bundle):])
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("xb") as f:
                f.write(z.read(item))
            if out.parent.name == "MacOS":
                out.chmod(0o755)


def rmne(efi, address=None):
    path = efi / "OC/ACPI/SSDT-RMNE.aml"
    data = bytearray(path.read_bytes())
    marker = b"MAC_\x11\x09\x0a\x06"
    require(data[:4] == b"SSDT" and len(data) == int.from_bytes(data[4:8], "little")
            and sum(data) % 256 == 0 and data.count(marker) == 1, "SSDT-RMNE 校验失败")
    offset = data.index(marker) + len(marker)
    if address is not None:
        require(isinstance(address, bytes) and len(address) == 6 and any(address)
                and not address[0] & 1, "ROM 须为 6 字节单播地址")
        data[offset:offset+6] = address
        data[9] = (data[9] - sum(data)) % 256
        path.write_bytes(data)
    return bytes(data[offset:offset+6])


def check(efi, personal):
    cfg = plistlib.loads((efi / "OC/config.plist").read_bytes())
    items = cfg["Kernel"]["Add"]
    enabled = [i for i in items if i["Enabled"]]
    names = [i["BundlePath"] for i in enabled]
    paths = [efi / "BOOT/BOOTx64.efi", efi / "OC/OpenCore.efi"]
    for i in enabled:
        bundle = efi / "OC/Kexts" / i["BundlePath"]
        for field in ("PlistPath", "ExecutablePath"):
            if i[field]:
                paths.append(bundle / i[field])
    for key, group, directory in [("ACPI", "Add", "ACPI"), ("UEFI", "Drivers", "Drivers"),
                                  ("Misc", "Tools", "Tools")]:
        paths.extend(efi / "OC" / directory / i["Path"] for i in cfg[key][group] if i["Enabled"])
    for path in paths:
        require(path.is_file() and path.stat().st_size, "文件缺失或为空 " + str(path))
    for item in ASSETS:
        require(names.count(item + ".kext") == 1, "缺少或重复加载 " + item)
    for chain in (["Lilu", "SimpleHDA", "IntelSSTDMIC"],
                  ["IntelBluetoothFirmware", "BlueToolFixup", "BTLEAdvFixup"]):
        positions = [names.index(n + ".kext") for n in chain]
        require(positions == sorted(positions), "驱动顺序异常")
    for i in enabled:
        if i["BundlePath"] in ("AppleALC.kext", "IntelBTPatcher.kext"):
            require(i["MaxKernel"] == "24.99.99", "Tahoe 驱动冲突")
    args = next(v["boot-args"] for v in cfg["NVRAM"]["Add"].values() if "boot-args" in v)
    require({"-btleadv", "-sstdmiclayout=5", "-vi2c-force-polling"} <= set(args.split()),
            "启动参数不完整")
    require(rmne(efi) == cfg["PlatformInfo"]["Generic"]["ROM"], "ROM 与 SSDT-RMNE 不符，请确认后用 --sync-rom 同步")
    if personal:
        import uuid
        g = cfg["PlatformInfo"]["Generic"]
        for key, dummy in [("MLB", "XXXXXXXXXXXXXXXXX"), ("SystemSerialNumber", "C02XXXXXXXXX")]:
            require(g.get(key) and g[key] != dummy, "请填写自己的 " + key)
        try:
            require(uuid.UUID(g["SystemUUID"]).int, "请填写 SystemUUID")
        except (ValueError, KeyError):
            raise SystemExit("请检查 SystemUUID 格式")
        require(isinstance(g["ROM"], bytes) and len(g["ROM"]) == 6 and any(g["ROM"]), "请填写 ROM")
    print("已核对", len(paths), "个引导文件和驱动加载顺序。")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", type=Path, help="已下载的三个原版 ZIP 所在目录")
    parser.add_argument("--check", action="store_true", help="检查 build/EFI 及身份占位符")
    parser.add_argument("--sync-rom", action="store_true", help="将自己的 ROM 写入 build/EFI 的 SSDT-RMNE")
    args = parser.parse_args()
    if args.sync_rom:
        config = plistlib.loads((DEST / "OC/config.plist").read_bytes())
        rmne(DEST, config["PlatformInfo"]["Generic"]["ROM"])
        print("已同步本地 SSDT-RMNE")
        if not args.check:
            return
    if args.check:
        check(DEST, True)
        return
    require(not DEST.exists(), "build/EFI 已存在，请先备份并移走，或用 --check 检查。")
    DEST.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as temp:
        work = Path(temp)
        efi = work / "EFI"
        shutil.copytree(ROOT / "EFI", efi, ignore=shutil.ignore_patterns(".DS_Store", "._*"))
        path = efi / "OC/config.plist"
        config = plistlib.loads(path.read_bytes())
        for name in ASSETS:
            install(name, efi / "OC/Kexts", work, args.offline)
            entry, = [i for i in config["Kernel"]["Add"] if i["BundlePath"] == name + ".kext"]
            entry["Enabled"] = True
        # The address stays local to the generated EFI and is never sent upstream.
        address = bytes([2]) + secrets.token_bytes(5)
        config["PlatformInfo"]["Generic"]["ROM"] = address
        rmne(efi, address)
        path.write_bytes(plistlib.dumps(config, sort_keys=False))
        check(efi, False)
        efi.rename(DEST)
    print("生成完成。请在 build/EFI/OC/config.plist 填入自己的 SMBIOS，再运行 bash scripts/fetch-kexts.sh --check")


if __name__ == "__main__":
    os.umask(0o077)
    main()
