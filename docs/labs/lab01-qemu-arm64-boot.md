# Lab 01: build and boot your own arm64 Linux in QEMU

:material-delete-alert: **DISPOSABLE-VM:** run it in WSL Ubuntu. Nothing here touches your boards.
**Time:** 1.5–2 h (the kernel build takes a while; read lesson 1.3 meanwhile) · **Week:** 1 · **Covers:** boot stages 7–10, LKD ch 2

## Goal
Cross-compile a mainline kernel and a BusyBox userspace, pack it into an initramfs, and boot it on an emulated arm64 machine. Then **break it on purpose** three ways and read the errors.

```mermaid
flowchart LR
  K[linux/arch/arm64/boot/Image] --> Q[qemu-system-aarch64 -M virt]
  BB[BusyBox static] --> R[rootfs dir + /init] --> C[initramfs.cpio.gz] --> Q
  Q --> S["/ # shell on ttyAMA0"]
```
QEMU's `virt` machine plays the role of firmware + U-Boot (stages 1–6): it loads the kernel, generates a DTB and passes it in `x0`.

## 0. Setup (WSL Ubuntu)
```bash
sudo apt update
sudo apt install -y build-essential gcc-aarch64-linux-gnu qemu-system-arm \
     flex bison bc libssl-dev libelf-dev cpio git wget
mkdir -p ~/lab01 && cd ~/lab01
```

## 1. Build the kernel
```bash
git clone --depth 1 --branch v6.12 https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git
cd linux
export ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu-
make defconfig                 # arch/arm64/configs/defconfig
make -j"$(nproc)" Image        # ~10–40 min, depending on your PC
ls -lh arch/arm64/boot/Image   # ~30–40 MB uncompressed
cd ..
```
**While it builds:** open `.config` and find `CONFIG_ARCH_MXC` (NXP i.MX), `CONFIG_ARCH_K3` (TI) and `CONFIG_ARCH_TEGRA` (NVIDIA). The arm64 defconfig is a *multi-platform* kernel, the same idea Ubuntu uses for its generic arm64 kernel.

## 2. Build BusyBox (static)
```bash
wget https://busybox.net/downloads/busybox-1.36.1.tar.bz2 && tar xf busybox-1.36.1.tar.bz2
cd busybox-1.36.1
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- defconfig
sed -i 's/# CONFIG_STATIC is not set/CONFIG_STATIC=y/' .config
sed -i 's/CONFIG_TC=y/# CONFIG_TC is not set/' .config   # 'tc' applet fails to build with newer kernel headers
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -j"$(nproc)"
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- CONFIG_PREFIX=../rootfs install
cd ..
```

## 3. Make the initramfs
```bash
cd rootfs
mkdir -p proc sys dev etc tmp
cat > init <<'EOF'
#!/bin/sh
mount -t proc none /proc
mount -t sysfs none /sys
mount -t devtmpfs none /dev
echo
echo "=== Hello from YOUR arm64 Linux! Uptime: $(cut -d' ' -f1 /proc/uptime)s ==="
exec /bin/sh
EOF
chmod +x init
find . -print0 | cpio --null -o -H newc | gzip -9 > ../initramfs.cpio.gz
cd ..
```

## 4. Boot it
```bash
qemu-system-aarch64 -M virt -cpu cortex-a57 -smp 2 -m 1024 -nographic \
  -kernel linux/arch/arm64/boot/Image \
  -initrd initramfs.cpio.gz \
  -append "console=ttyAMA0 rdinit=/init"
# Quit QEMU: Ctrl-A then X
```
You should see the kernel log, your banner and a `/ #` prompt. 🎉 **You just ran stages 7–9 of the boot chain that you built yourself.**

## 5. Explore (and write answers in your journal)
```sh
cat /proc/cpuinfo          # what CPU does QEMU pretend to be?
cat /proc/cmdline          # the bootargs you passed
dmesg | head -40           # find: "Machine model", "Unpacking initramfs", "Run /init as init process"
ls /sys/firmware/devicetree/base/   # the DTB QEMU generated, as a directory tree!
cat /proc/interrupts       # GIC interrupts
ps                         # your init is PID 1
```
**Bonus:** dump the generated DT: `qemu-system-aarch64 -M virt,dumpdtb=virt.dtb -cpu cortex-a57 -nographic` then `dtc -I dtb -O dts virt.dtb | less`. Compare its structure with your i.MX95 DTS.

## 6. Break it on purpose (the real learning)
| Break | How | What you'll see | Why |
|---|---|---|---|
| No init | delete `rootfs/init`, rebuild the cpio | `Kernel panic - not syncing: No working init found` | nothing to run as PID 1 |
| Init exits | change `exec /bin/sh` to `echo bye` | `Kernel panic - not syncing: Attempted to kill init!` | PID 1 must never die |
| Wrong console | `-append "console=ttyS0 ..."` | silence after QEMU starts | the virt UART is PL011 = `ttyAMA0` |
| Wrong root | drop `-initrd`, add `root=/dev/vda` | `VFS: Unable to mount root fs on unknown-block(0,0)` | no disk, no initramfs |
| Earlycon rescue | wrong console **plus** `earlycon` in append | early messages appear again | earlycon uses the UART described in the DT's `stdout-path`, before the real driver loads |

## 7. Measure (preview of week 6)
Add `initcall_debug printk.time=1` to `-append` and look for the slowest initcalls: `dmesg | grep "initcall" | sort -t' ' -k... ` (or just eyeball the `after ... usecs` values). Which driver takes the longest?

## Done when
- [ ] You booted to a shell and answered the section-5 questions.
- [ ] You triggered all four failures and can explain each in one sentence.
- [ ] Notes saved: `/log lab01 done 2h confidence 4` (and paste anything interesting into `me/journal/`).

## Stretch goals
- Build a **minimal** kernel: start with `make tinyconfig` + `CONFIG_64BIT`, then enable only the virt platform, PL011, initramfs and printk. How small can `Image` get? How fast does it boot?
- Add your **own syscall-tracing**: enable `CONFIG_FTRACE` and use the `tracefs` from the shell.
- Boot the same `Image` through **U-Boot** in QEMU (`make qemu_arm64_defconfig` in U-Boot, `-bios u-boot.bin`) to get stage 6 back.
