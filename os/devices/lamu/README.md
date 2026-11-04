# Motorola moto g15 (lamu): hardware investigation

Status: **identified, not installable**. This is a source/evidence inventory,
not a validated Linux board port. Collected 2026-11-04. No partition was written,
bootloader unlocked, device rebooted, or physical enclosure opened.

## Observed on the current phone

The installed launcher's `android.device` and `android.system` APIs returned:

| Field | Observed value |
|---|---|
| Manufacturer / model | Motorola / moto g15 |
| Device codename | lamu |
| SoC / hardware platform | MT6769V/CB / mt6768 |
| ABI | arm64-v8a |
| Android | 15, SDK 35 |
| Kernel | 6.6.102-android15-8-g6f627656aa0a-ab14809369-4k |
| Installed build | VVTAS35.51-158-2 |
| Security patch | 2026-10-05 |
| Display | 1080 × 2400 |
| OS-visible physical memory | 3,868,413,952 bytes |
| Android data filesystem total | 240,135,405,568 bytes; not raw flash capacity |

Raw API evidence is stored locally in
`~/.cache/omalauncher-hardware/device.json`; unique identifiers were not requested.
The helper widget `25-hardware-discovery.owl` compiled and its live preview was
visually inspected. Its only command dependency is the declared/installed Arch
`python` package. `/proc/cpuinfo` exposes eight CPUs but is not sufficient to
identify a board alone.

This Linux environment uses proot's simulated root, a substitute `/sys`, and
Android app permissions. See the upstream `linux/Proot.kt`. The missing sysfs
devices do not mean the phone lacks those devices. Access to `/proc/cmdline`,
`bootconfig`, `modules`, `partitions`, `config.gz` and `/dev` was denied.
ADB reported no authorized attached device. Bootloader state, exact XT SKU,
live partition map, fitted panel/touch variants and loaded drivers remain unknown.

## Public source evidence

The [Motorola specifications](https://motorola-global-en-uk--tst3.custhelp.com/app/answers/detail/a_id/183973)
describe Helio G81 Extreme, Mali-G52 MC2, LCD, USB-C USB 2.0, headphone jack,
microSD and a 5200 mAh battery. Regional configurations vary.

| Source | Pinned revision / purpose |
|---|---|
| [Lineage device tree](https://github.com/LineageOS/android_device_motorola_lamu/tree/10b4a8610452f72d5706672e80d0a5e7767c288e) | Device build configuration, firmware lists, dependencies |
| [Common platform](https://github.com/LineageOS/android_device_motorola_mt6768-common/tree/81aeb5f4a688388910f11ce45fa1187baa1c3a17) | Boot image and partition configuration |
| [Kernel manifest](https://github.com/LineageOS/android_kernel_motorola_lamu_manifest/blob/64d9d1f9b3cb88a91a7c7afad3739c859c8c6b74/default.xml) | AOSP android15-6.6-2026-07 + platform modules; Bazel/Kleaf |
| [Platform modules and DTS](https://github.com/LineageOS/android_kernel_motorola_lamu-modules/tree/035eb75ae49f8147be1653ac75350d20fae47e0c) | Board descriptions and kernel drivers |
| [MediaTek modules](https://github.com/LineageOS/android_kernel_motorola_lamu-mediatek_modules/tree/635ca317b538541c6c33c1abee9aa56b01aeb407) | Additional platform drivers |
| [Motorola source manifest](https://github.com/MotorolaMobilityLLC/readme/blob/master/MMI-VVTA35.51-28-24.txt) | Manufacturer repositories for android-15-release-vvta35 |

These sources are not established as an exact match for installed build
`VVTAS35.51-158-2`. [Motorola issue 259](https://github.com/MotorolaMobilityLLC/kernel-mtk/issues/259)
records a later published source release; [issue 283](https://github.com/MotorolaMobilityLLC/kernel-mtk/issues/283)
discusses remaining source/blob differences. Stock module ABI, firmware and DTBO
compatibility must be checked against actual device artifacts before booting.
The Lineage manifest names moving branches: its commit alone does not freeze
all transitive dependencies for a reproducible device build.

## Board connections described in source

The following comes from `arch/arm64/boot/dts/mediatek/lamu/` at the pinned
platform-modules revision above. These are **SoC logical GPIO numbers and bus
addresses, not connector pins, test-point locations or confirmed fitted chips**.
Nodes include alternative components for multiple board/SKU revisions. I²C
addresses below are hexadecimal.

| Subsystem | Source-declared connections / alternatives |
|---|---|
| Touch | SPI2 CS GPIO25, MOSI26, CLK27, MISO28; reset36, IRQ0; Chipone, Omnivision, Novatek, Ilitek candidates |
| Fingerprint | SPI0 CS33, CLK35, MISO32, MOSI34; reset112, IRQ8; FPC / Goodix candidates |
| NFC | I²C3 `0x29`, IRQ5, enable/reset1; `nxp,sn-nci` |
| Charger | I²C7 SGM41543D `0x0b` / CX25890H `0x6a`; IRQ3, enable150 |
| Type-C controller | I²C7 HUSB320 `0x21` / AW35616 `0x60`; IRQ4 |
| Charge negotiation | I²C6 WT6670F `0x36` / Z350 `0x35`; reset92, IRQ94 |
| microSD | `mmc1`, card-detect GPIO18 |
| Audio amplifiers | I²C7 FS1815 `0x34`/`0x35` or AW87xxx `0x58`/`0x5b`; reset169/107 |

Direct evidence: [touch DTS](https://github.com/LineageOS/android_kernel_motorola_lamu-modules/blob/035eb75ae49f8147be1653ac75350d20fae47e0c/arch/arm64/boot/dts/mediatek/lamu/lamu-overlay-touch.dtsi),
[fingerprint DTS](https://github.com/LineageOS/android_kernel_motorola_lamu-modules/blob/035eb75ae49f8147be1653ac75350d20fae47e0c/arch/arm64/boot/dts/mediatek/lamu/lamu-overlay-fingerprint.dtsi),
[charger DTS](https://github.com/LineageOS/android_kernel_motorola_lamu-modules/blob/035eb75ae49f8147be1653ac75350d20fae47e0c/arch/arm64/boot/dts/mediatek/lamu/lamu-overlay-charger.dtsi).

Kernel module load lists expose candidate display drivers
`dsi_panel_boe_icnl9922c_672_1080x2400_vdo_60hz`,
`dsi_panel_tm_td4376_672_1080x2400_vdo_60hz`, and
`dsi_panel_djn_nt36672s_672_1080x2400_vdo_60hz`.
They also include Ilitek/Chipone touch drivers, Mali kbase r49, MT6358 power/audio,
MT6370, camera ISP, CCCI modem and MediaTek connectivity support. Presence in a
load list does not prove hardware detection or operation.

The [GC50F6 camera addition](https://github.com/LineageOS/android_kernel_motorola_lamu-modules/commit/70e7426a69b8ba42667722f57bf4c709faf7ad3b)
is explicitly a partial reverse-engineered implementation and indexing fix;
it is not evidence that this phone contains that sensor.

## Boot packaging from public build configuration

`BoardConfigCommon.mk` declares Android boot header v4, 4096-byte pages,
`Image.gz`, GKI, A/B updates, AVB and recovery in `vendor_boot`.
Declared partition capacities are boot/vendor_boot 64 MiB each,
dtbo/init_boot 8 MiB each and super 8 GiB (lamu override).
These are build-time declarations, not a live GPT dump or permission to write
partitions. Android kernel modules cannot simply be loaded into the unrelated
Buildroot/QEMU kernel; ABI, config, symbol versions and firmware must match.

## Remaining acquisition and validation

1. Obtain an authorized Android shell; `python3 os/tools/collect-android.py`
   gathers selected properties and read-only sysfs/proc metadata. Host dependency:
   Python 3 and Android platform-tools (`pacman -S --needed python android-tools`
   on Arch, or the official Android SDK). Output remains local and records denials.
2. Establish actual SKU, lock state, active slot and partition layout; preserve
   matching stock restore material. No serial, IMEI, account data or raw user
   partition is needed for this inventory.
3. Acquire matching boot/vendor_boot/DTBO artifacts through an available,
   authorized read-only route or the manufacturer's matching firmware. Record
   hashes and source build. Decode the active DTB/overlays and module metadata.
4. Correlate runtime-bound drivers and enabled DT nodes with the source candidates.
   A board schematic/BOM or physical inspection is needed for connector/test-point
   pinouts and electrical confirmation; source code cannot establish those alone.
5. Build a matching device kernel/modules and test an independent initramfs on
   this board before developing a persistent installation path. Preserve working
   recovery; validate power, storage and input before graphics/modem integration.

No native Linux port for `motorola-lamu` was established by the bounded primary
source search. LineageOS support is Android-based and is not evidence of a
postmarketOS/mainline port. The existing Actions target remains QEMU only.

REA provider diagnostics found no connected native-analysis engine; no binary
decompilation was performed. Findings here are Android API observations and
public source inspection. The repair-manual PDF found during research was not
accessible (HTTP403), so no physical-board claims are attributed to it.
