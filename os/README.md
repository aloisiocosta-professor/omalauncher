# Omalauncher OS

See [WORKFLOW.md](WORKFLOW.md) for the staged plan, current evidence and criteria
for hardware support, Android/Linux compatibility and installation readiness.

Independent Linux operating-system development track. Buildroot builds a Linux
kernel, BusyBox userspace and ext4 root filesystem, booted by QEMU without Android
or proot. Buildroot is pinned to the commit in `buildroot.ref` (2026.08.1).

This is a bootable console prototype, not yet a phone OS. The Android launcher,
Wayland compositor and OWL renderer have not been ported to native Linux. No
phone hardware is supported yet. The development image has a root console with
no password and no networking in the supplied emulator command; do not deploy it.

## Build with GitHub Actions

Open **Actions → Omalauncher OS → Run workflow**. CI builds the cross toolchain,
kernel and rootfs, then boots those exact files under QEMU and requires the
`OMALAUNCHER_OS_BOOT_OK` init marker. A successful run uploads `Image`,
`rootfs.ext4`, SHA256 checksums, source revisions and the boot log as an artifact.
Artifacts are development downloads, not signed installation releases.

## Run the downloaded artifact

Install QEMU (`qemu-system-aarch64`) on a development computer. Extract the
artifact, verify `sha256sum -c SHA256SUMS`, then run:

```sh
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 512 -smp 2 \
  -nographic -no-reboot -nic none -snapshot \
  -kernel Image -drive file=rootfs.ext4,if=virtio,format=raw \
  -append 'rootwait root=/dev/vda console=ttyAMA0'
```

Login: `root`. Exit QEMU with Ctrl-A, X. `-snapshot` discards guest disk writes.

## Replacing Android on an actual phone

The current phone was identified as Motorola moto g15 (`lamu`). See the
[hardware investigation](devices/lamu/README.md) for observed identity, source
repositories, board connections and the remaining acquisition requirements.

The QEMU files cannot be flashed to a phone. An installation target requires:

1. Exact manufacturer, model, board codename, SoC and bootloader unlock support.
2. A supported device kernel, device tree and redistributable required firmware.
3. Verified storage/partition map, boot image format, verified-boot requirements,
   recovery procedure and stock restore images for that specific device.
4. Working display, touch, storage, USB, power management and networking drivers;
   modem/audio/camera require further device-specific bring-up.
5. A native Linux graphical session and port of the Omalauncher UI/OWL runtime.
6. Device-specific image packaging, physical boot tests, then a guided installer
   with model checks, backups, image verification and explicit erase consent.

Bootloader unlocking commonly erases user data. Installing an APK cannot replace
Android. This repository currently provides no flashing or unlocking command.

## Architecture direction

Use Linux for kernel/drivers/init on embedded boards and phones; move the OWL
language/runtime and device capabilities behind portable interfaces; build a
native Wayland graphical shell for Linux. Desktop and mobile can share that
shell once hardware support exists. A browser edition would be a client/runtime,
not a bootable operating system. Preserve Android support while extracting its
platform dependencies rather than treating the current Compose UI as portable.

References: [Buildroot manual](https://buildroot.org/downloads/manual/manual.html),
[Android bootloader requirements](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking).
