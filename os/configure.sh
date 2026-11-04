#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "$0")/.." && pwd)
buildroot=${1:?Usage: os/configure.sh BUILDROOT_DIRECTORY OUTPUT_DIRECTORY}
output=${2:?Usage: os/configure.sh BUILDROOT_DIRECTORY OUTPUT_DIRECTORY}
buildroot=$(realpath "$buildroot")
mkdir -p "$output"
output=$(realpath "$output")
expected=$(cat "$repo/os/buildroot.ref")
test "$(git -C "$buildroot" rev-parse HEAD)" = "$expected" || {
    echo 'Buildroot checkout differs from os/buildroot.ref' >&2
    exit 1
}
make -C "$buildroot" O="$output" qemu_aarch64_virt_defconfig
cat >> "$output/.config" <<EOF
BR2_TARGET_GENERIC_HOSTNAME="omalauncher-os"
BR2_TARGET_GENERIC_ISSUE="Omalauncher OS development image - QEMU only"
BR2_ROOTFS_OVERLAY="$repo/os/overlay"
# BR2_PACKAGE_HOST_QEMU is not set
# BR2_PACKAGE_HOST_QEMU_SYSTEM_MODE is not set
EOF
make -C "$buildroot" O="$output" olddefconfig
