#!/usr/bin/env python3
"""Boot the real kernel/rootfs and require a userspace init marker."""
import pathlib
import selectors
import subprocess
import sys
import time

images = pathlib.Path(sys.argv[1]).resolve()
command = [
    "qemu-system-aarch64", "-M", "virt", "-cpu", "cortex-a53",
    "-m", "512", "-smp", "2", "-nographic", "-no-reboot",
    "-nic", "none", "-snapshot",
    "-kernel", str(images / "Image"),
    "-drive", f"file={images / 'rootfs.ext4'},if=virtio,format=raw",
    "-append", "rootwait root=/dev/vda console=ttyAMA0",
]
process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
selector = selectors.DefaultSelector()
selector.register(process.stdout, selectors.EVENT_READ)
deadline = time.monotonic() + 180
output = bytearray()
try:
    while time.monotonic() < deadline:
        for key, _ in selector.select(timeout=1):
            chunk = key.fileobj.read1(65536)
            if not chunk:
                raise SystemExit("QEMU exited before userspace boot completed")
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            output.extend(chunk)
            if b"OMALAUNCHER_OS_BOOT_OK" in output:
                print("\nPASS: Omalauncher OS reached userspace init")
                sys.exit(0)
        if process.poll() is not None:
            raise SystemExit("QEMU exited before userspace boot completed")
    raise SystemExit("Timed out waiting for userspace boot")
finally:
    selector.close()
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
