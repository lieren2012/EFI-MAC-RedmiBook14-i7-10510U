# AirportItlwm 2.4.0 · Tahoe 睡眠诊断

本机为 AC 9462。上游基于 [laobamac/itlwm](https://github.com/laobamac/itlwm/tree/7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e)，修改日期 2026-12-24。沿用上游 [GPL-2.0](LICENSE) 及 [Intel 固件许可](iwlwifi-firmware-license)。补丁中的 Wow9560 是早期调试名称。

此构建在电源回调记录 Wow9560Build 和 Wow9560LastSleep，仍走原有睡眠路径，未启用无线唤醒。2026-12-24 实测电源键恢复后 Wi-Fi 可重新联网。单凭网络唤醒事件无法证明 Magic Packet 可用。

## 从上游构建

在 macOS 的全新副本中从仓库根目录执行。需要 Git、Python 3、Apple 命令行开发工具。产物写入 wifi/diagnostic，不会替换 EFI。

```bash
set -e
cd wifi
git clone https://github.com/laobamac/itlwm.git tahoe
cd tahoe
git checkout 7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e
git clone https://github.com/acidanthera/MacKernelSDK.git MacKernelSDK
git -C MacKernelSDK checkout 3f750085caa17ec3a7880f11c11bf4f48cd6a164
git apply ../diagnostics.patch
plutil -convert json -o ../project.json itlwm.xcodeproj/project.pbxproj
PROJECT_DIR="$PWD" bash scripts/fw_gen.sh -P "$PWD/itlwm/firmware/"
python3 ../build.py
bash ../link.sh diagnostic
shasum -a 256 ../diagnostic/AirportItlwm-Tahoe.kext/Contents/MacOS/AirportItlwm
```

本机从干净源码重建的可执行文件与 EFI 中的文件一致。不同编译器、链接器或 SDK 版本可能产生不同结果。

```text
561790db7664e0d21ac42846a418190f175be9c25bfc2013db29b6f78ceec221
```
