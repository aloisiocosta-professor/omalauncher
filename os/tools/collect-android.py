#!/usr/bin/env python3
"""Read-only Android hardware inventory; requires an already authorized ADB device."""
import argparse
import datetime
import json
import pathlib
import subprocess

PROPERTIES = (
    'ro.product.manufacturer', 'ro.product.model', 'ro.product.device',
    'ro.product.board', 'ro.board.platform', 'ro.hardware', 'ro.soc.model',
    'ro.soc.manufacturer', 'ro.boot.hardware.sku', 'ro.boot.product.hardware.sku',
    'ro.build.display.id', 'ro.build.version.release', 'ro.build.version.security_patch',
    'ro.product.cpu.abilist', 'ro.boot.flash.locked', 'ro.boot.vbmeta.device_state',
    'ro.boot.verifiedbootstate', 'ro.boot.slot_suffix', 'ro.boot.dynamic_partitions',
)
PROBES = {
    'kernel': 'uname -a',
    'modules': 'cat /proc/modules',
    'partitions': 'cat /proc/partitions',
    'partition_names': 'ls -l /dev/block/by-name',
    'input_devices': 'cat /proc/bus/input/devices',
    'dt_model': 'cat /sys/firmware/devicetree/base/model',
    'dt_compatible': 'cat /sys/firmware/devicetree/base/compatible',
    'i2c_names': 'for d in /sys/bus/i2c/devices/*; do test -r "$d/name" && { echo "$d"; cat "$d/name"; }; done',
    'spi_drivers': 'for d in /sys/bus/spi/devices/*; do test -L "$d/driver" && { echo "$d"; readlink "$d/driver"; }; done',
    'drm_names': 'ls /sys/class/drm',
}


def capture(argv):
    try:
        result = subprocess.run(argv, capture_output=True, timeout=20)
        return {'code': result.returncode,
                'out': result.stdout.decode(errors='replace')[:262144],
                'err': result.stderr.decode(errors='replace')[:4096]}
    except subprocess.TimeoutExpired:
        return {'code': None, 'out': '', 'err': 'timeout'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=pathlib.Path,
                        default=pathlib.Path.home() / '.cache/omalauncher-hardware/adb-inventory.json')
    args = parser.parse_args()
    try:
        listing = subprocess.run(['adb', 'devices'], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Cannot access ADB: {exc}\n')
    devices = [line.split()[0] for line in listing.stdout.splitlines()
               if len(line.split()) == 2 and line.split()[1] == 'device']
    if len(devices) != 1:
        parser.exit(1, 'Exactly one authorized Android device is required; no probes executed.\n')
    adb = ['adb', '-s', devices[0], 'shell']
    data = {
        'collected_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'method': 'authorized ADB shell, read-only commands',
        'properties': {p: capture(adb + ['getprop', p]) for p in PROPERTIES},
        'probes': {name: capture(adb + [command]) for name, command in PROBES.items()},
        'limitations': 'Denied/missing/empty data stays unknown. No root, partition reads, bus scans, reboot, unlock or flash.',
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2) + '\n')
    args.output.chmod(0o600)
    print(f'Local inventory saved: {args.output}. Review before sharing; nothing uploaded.')


if __name__ == '__main__':
    main()
