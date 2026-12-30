# RedmiBook 14 增强版 2019 · OpenCore EFI

[![版本](https://img.shields.io/badge/EFI-v1.1-166534)](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/tree/v1.1)
[![macOS](https://img.shields.io/badge/macOS-Tahoe%2026.7.2-2563eb)](docs/01-机器与系统.md)
[![OpenCore](https://img.shields.io/badge/OpenCore-1.0.8%20DEBUG-374151)](https://github.com/acidanthera/OpenCorePkg)

**XMA1901 · i7-10510U · UHD 620 · Intel AC 9462**

本机实测 macOS Tahoe 26.7.2（25G332），SIP 开启。

[**下载 v1.1 ZIP**](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/archive/refs/tags/v1.1.zip) · [重装指南](docs/04-重装与恢复.md) · [硬件核对](docs/01-机器与系统.md) · [最新发布](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/releases/latest)

## 功能状态

| 功能 | 状态 | 说明 |
|---|:---:|---|
| 核显加速 | ✅ | UHD 620 · Metal 3 |
| 亮度调节 | ✅ | 系统滑块和快捷键 |
| 电池 | ✅ | 电量和充电状态 |
| 键盘 | ✅ | VoodooPS2 |
| 触摸板与多指手势 | ✅ | ELAN2304 · SSDT-TPDX |
| Wi-Fi | ✅ | Intel AC 9462 |
| 蓝牙 | ✅ | 控制器正常开启 |
| USB 接口 | ✅ | USB 外设可用，本机无内置 SD 读卡器 |
| 内置扬声器 | ✅ | ALC256 · 布局 21 |
| **内置双麦克风** | ✅ | **选择「内建线路输入」**，左右声道实测通过 |
| 睡眠与唤醒 | ✅ | 手动睡眠、电源键唤醒、恢复联网 |
| Wi-Fi 远程唤醒 | ❌ | 当前 AC 9462 与 macOS 驱动组合不支持 |
| 隔空投送与接力 | ❌ | 本机与 iPhone 互通测试未成功 |
| MX250 独显 | ❌ | Tahoe 下已屏蔽，使用 UHD 620 核显 |

本机没有内置摄像头。长时间待机、多应用同时录音及睡眠后的持续收音尚未充分测试。

## 快速开始

解压后在 macOS 终端进入项目根目录，运行以下命令。

```bash
bash scripts/fetch-kexts.sh
```

脚本会下载并校验三个驱动。**请使用生成的 `build/EFI`，仓库根目录的 `EFI` 是模板。**

1. 编辑 `build/EFI/OC/config.plist`，填写自己的 MacBookPro16,2 身份信息。同机重装请[沿用原机身份](docs/04-重装与恢复.md)。
2. 运行 `bash scripts/fetch-kexts.sh --check`，再用 OpenCore 1.0.8 的 `ocvalidate` 校验。
3. 备份原引导，先从外部介质试启动。双系统请保留 `EFI/Microsoft`。

[配置说明](docs/02-EFI配置说明.md) · [故障排查与麦克风测试](docs/03-修复记录与根因.md) · [ACPI 源码](acpi-src/) · [Wi-Fi 补丁](wifi/)

## 更新记录

**[v1.1](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/releases/tag/v1.1) · 2026-12-30**　内置双麦实测通过，更新蓝牙和 Wi-Fi，简化重装步骤。

**[v1.0](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/releases/tag/v1.0)**　首次公开，已支持触摸板手势。

<details>
<summary>展开查看 v1.0 与 v1.1 的详细对比</summary>

| 项目 | 最早公开版 v1.0 | v1.1 · 2026-12-30 |
|---|---|---|
| 触摸板 | 已启用原生 TPD0、SSDT-TPDX 和轮询 | 沿用相同驱动和 ACPI，实机确认手势可用 |
| 内置麦克风 | 曾把开麦瞬间的峰值当作收音成功 | IntelSSTDMIC 1.0.9，双麦布局 5，左右声道实测通过 |
| 扬声器 | SimpleHDA 1.0.1 + 独立 AppleALC | SimpleHDA 1.0.3 内置 ALC，保留声卡布局 21 |
| 蓝牙 | IntelBTPatcher、BlueToolFixup 2.7.1 | Tahoe 使用 BTLEAdvFixup 0.9.15 和 BlueToolFixup 2.7.2，保留 IntelBluetoothFirmware 2.5.3 |
| Wi-Fi | AirportItlwm 2.4.0 | 同版本加入睡眠诊断，已联网，附[补丁和构建方法](wifi/) |
| 引导 | 选择菜单超时 5000 秒 | 5 秒，启用 Disable RTC wake scheduling 补丁 |
| 重装 | 只下载 SimpleHDA，版本随上游变化 | 固定三个上游包并校验 SHA-256，检查引导文件、身份占位符与驱动顺序 |

[查看全部改动](https://github.com/lieren2012/EFI-MAC-RedmiBook14-i7-10510U/compare/v1.0...v1.1)

</details>

<details>
<summary>鸣谢与许可</summary>

- [OpenCore](https://github.com/acidanthera/OpenCorePkg) · [Lilu](https://github.com/acidanthera/Lilu) · [VirtualSMC](https://github.com/acidanthera/VirtualSMC) · [WhateverGreen](https://github.com/acidanthera/WhateverGreen) · [AppleALC](https://github.com/acidanthera/AppleALC)
- [SimpleHDA](https://github.com/laobamac/SimpleHDA) · [IntelSSTDMIC](https://github.com/qqaoshi888/IntelSSTDMIC) · [AirportItlwm](https://github.com/laobamac/itlwm) · [IntelBluetoothFirmware](https://github.com/OpenIntelWireless/IntelBluetoothFirmware) · [BlueToolFixup](https://github.com/acidanthera/BrcmPatchRAM) · [BTLEAdvFixup](https://github.com/retropineaple/ForbiddenItlwm) · [VoodooI2C](https://github.com/VoodooI2C/VoodooI2C) · [VoodooPS2](https://github.com/acidanthera/VoodooPS2)
- 同系列参考 [lolisaikou](https://github.com/lolisaikou/Redmibook14-hackintosh) 与 [michitta](https://github.com/michitta/Redmibook14-EE-hackintosh)。

本项目自有文档、配置、脚本和自建 SSDT 源码沿用 [MIT](LICENSE)。第三方驱动、固件及其衍生代码适用各自许可证。不要公开个人配置、SysReport 或完整磁盘镜像。

</details>
