# RedmiBook 14 增强版 2019 · OpenCore EFI

[![版本](https://img.shields.io/badge/EFI-v1.1-166534)](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/tree/v1.1)
[![macOS](https://img.shields.io/badge/macOS-Tahoe%2026.7.2-2563eb)](docs/01-机器与系统.md)
[![OpenCore](https://img.shields.io/badge/OpenCore-1.0.8%20DEBUG-374151)](https://github.com/acidanthera/OpenCorePkg)

适配 **小米 RedmiBook 14 增强版 2019（XMA1901）**，i7-10510U、UHD 620、ALC256、ELAN2304、Intel Wireless-AC 9462。实测系统为 macOS Tahoe 26.7.2（25G332），SIP 开启。仅在这台机器上验证过，其他年份和硬件组合请先核对[机型与硬件](docs/01-机器与系统.md)。

**[下载 v1.1 ZIP](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/archive/refs/tags/v1.1.zip)** · [安装和重装](docs/04-重装与恢复.md) · [故障排查](docs/03-修复记录与根因.md) · [对比 v1.0](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/compare/v1.0...v1.1)

> **内置双麦已经实测收音。** 进入「系统设置 → 声音 → 输入」，这台机器要选 **内建线路输入**（双声道，48 kHz）。拔掉 USB 麦克风后，左右声道都能收到两声测试音。

## 从 v1.0 到 v1.1

| 项目 | 最早公开版 v1.0 | v1.1 · 2026-12-30 |
|---|---|---|
| 触摸板 | 已启用原生 TPD0、SSDT-TPDX 和轮询 | 沿用相同驱动和 ACPI，实机确认手势可用 |
| 内置麦克风 | 曾把开麦瞬间的峰值当作收音成功 | IntelSSTDMIC 1.0.9，双麦布局 5，左右声道实测通过 |
| 扬声器 | SimpleHDA 1.0.1 + 独立 AppleALC | SimpleHDA 1.0.3 内置 ALC，保留声卡布局 21 |
| 蓝牙 | IntelBTPatcher、BlueToolFixup 2.7.1 | Tahoe 使用 BTLEAdvFixup 0.9.15 和 BlueToolFixup 2.7.2，保留 IntelBluetoothFirmware 2.5.3 |
| Wi-Fi | AirportItlwm 2.4.0 | 同版本加入睡眠诊断，已联网，附[补丁和构建方法](wifi/) |
| 引导 | 选择菜单超时 5000 秒 | 5 秒，启用 Disable RTC wake scheduling 补丁 |
| 重装 | 只下载 SimpleHDA，版本随上游变化 | 固定三个上游包并校验 SHA-256，检查引导文件、身份占位符与驱动顺序 |

## 快速开始

在 macOS 上安装命令行开发工具。下载并解压 ZIP，终端进入含有本文件的目录，运行以下命令。

```bash
bash scripts/fetch-kexts.sh
```

1. 脚本在 `build/EFI/` 生成本机可编辑的引导目录，自动补齐并启用三个驱动。**请勿直接用仓库根目录的 EFI 引导**，它是含占位符的模板。脚本不会挂载或写入磁盘引导分区。
2. 打开 `build/EFI/OC/config.plist` → `PlatformInfo → Generic`。首次安装请自行生成 MacBookPro16,2 的序列号、MLB 和 UUID。脚本已生成本地 ROM，并同步到 SSDT-RMNE。重装时请沿用自己的四项身份数据，详见[重装说明](docs/04-重装与恢复.md)。
3. 执行 `bash scripts/fetch-kexts.sh --check`，再用 OpenCore 1.0.8 的 `ocvalidate` 检查配置。先备份原引导，再从可恢复的外部介质试启动。双系统请保留原有 `EFI/Microsoft`。

## 实机状态

| 功能 | 结果 |
|---|---|
| 核显、亮度、电池 | Metal 3，亮度调节与电量显示可用。MX250 在 macOS 下屏蔽 |
| 键盘与触摸板 | 键盘、手势可用。ELAN2304 使用轮询 |
| Wi-Fi 和蓝牙 | Wi-Fi 连接正常，蓝牙控制器开启。未逐个测试外设兼容性 |
| 扬声器和内置双麦 | 已通过播放与双声道收音测试。长时间会议、多应用并发和睡眠后的连续收音待测 |
| 睡眠和唤醒 | 已记录手动睡眠、电源键唤醒及恢复联网。未验证长期待机 |
| 无线远程唤醒 | 未实现 Magic Packet 唤醒。驱动中的诊断标记只记录状态 |
| 隔空投送、接力、读卡器 | 本配置未实现 |
| 摄像头 | 本机没有内置摄像头 |

## 文档与来源

- [系统与硬件](docs/01-机器与系统.md) · [EFI 配置](docs/02-EFI配置说明.md) · [实测与排查](docs/03-修复记录与根因.md) · [重装与回退](docs/04-重装与恢复.md)
- [模型专用 ACPI 源码](acpi-src/) · [Wi-Fi 构建说明](wifi/) · [下载及校验脚本](scripts/prepare.py)
- [OpenCore](https://github.com/acidanthera/OpenCorePkg) · [Lilu](https://github.com/acidanthera/Lilu) · [VirtualSMC](https://github.com/acidanthera/VirtualSMC) · [WhateverGreen](https://github.com/acidanthera/WhateverGreen) · [AppleALC](https://github.com/acidanthera/AppleALC)
- [SimpleHDA](https://github.com/laobamac/SimpleHDA) · [IntelSSTDMIC](https://github.com/qqaoshi888/IntelSSTDMIC) · [AirportItlwm](https://github.com/laobamac/itlwm) · [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BlueToolFixup](https://github.com/acidanthera/BrcmPatchRAM) · [BTLEAdvFixup](https://github.com/retropineaple/ForbiddenItlwm) · [VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) · [VoodooPS2](https://github.com/acidanthera/VoodooPS2)
- 同系列参考 [lolisaikou](https://github.com/lolisaikou/Redmibook14-hackintosh) 与 [michitta](https://github.com/michitta/Redmibook14-EE-hackintosh)。

本项目自有文档、配置、脚本和自建 SSDT 源码沿用 [MIT](LICENSE)。第三方驱动、固件及其衍生代码适用各自许可证。不要公开个人配置、SysReport 或完整磁盘镜像。
