# 1.2 Power-on to login

!!! abstract "In one picture"
    Booting is a **relay race of ten runners**. Each one is small and limited, wakes up the next, more capable runner, and hands over the baton (the CPU).

**Time:** 45 min · **Track:** A · **Priority:** P0 (asked in nearly every embedded interview) · **LKD:** ch 2 "Building the Kernel" (for the kernel image) · **Prereqs:** [1.1](01-what-a-kernel-is.md)

## 1. The idea in one breath
<p class="analogy">At power-on the SoC knows almost nothing: its RAM controller isn't set up, it can't read a filesystem, and it doesn't know your board exists. So it boots in stages. Each stage is just smart enough to load the next, bigger one.</p>

## 2. Why so many stages?
Because of **chicken-and-egg memory problems**:

| Stage | Can use | Can't use yet | So it must… |
|---|---|---|---|
| Boot ROM | a few KB of SRAM | DRAM, filesystems | load a *tiny* program into SRAM |
| SPL | SRAM (~hundreds of KB) | DRAM (not trained) | **train DDR**, then load bigger things into DRAM |
| U-Boot | all of DRAM, drivers | your full OS | find and load kernel + DTB + initramfs |
| Kernel | everything | the root filesystem (maybe encrypted, maybe needs a module) | use initramfs to get there |

Security adds stages too: **TF-A** (the EL3 secure monitor) and **OP-TEE** (the secure world) must be in place *before* the normal world starts.

## 3. Interactive: step through it
<iframe src="../../../illustrations/A-linux/boot-chain.html" class="illus" loading="lazy" title="Interactive boot chain"></iframe>

[Open full screen](../../illustrations/A-linux/boot-chain.html){ .md-button } [Open as Artifact](https://claude.ai/artifact/LTD4aSnHeeefcb4sSsYp69){ .md-button }

**Do this now:** step through in *Simple* mode, then switch to *Real detail* and select **TI AM62A**, then **NXP i.MX95**. You've built Yocto images for both. Notice how the *same ten roles* are filled by different pieces.

## 4. Architecture: the chain as a sequence
```mermaid
sequenceDiagram
  participant ROM as Boot ROM
  participant SPL as SPL (SRAM)
  participant TFA as TF-A BL31 (EL3)
  participant TEE as OP-TEE (S-EL1)
  participant UB as U-Boot (EL2)
  participant K as Linux (EL1)
  participant I as initramfs /init
  participant S as systemd (PID 1)
  ROM->>SPL: load + verify (fuses = root of trust)
  SPL->>SPL: train DDR, init UART
  SPL->>TFA: load into DRAM, jump
  TFA->>TEE: start secure world
  TEE-->>TFA: done
  TFA->>UB: drop to EL2 (normal world)
  UB->>K: Image + DTB + initramfs, x0 = DTB address
  K->>K: MMU on, start_kernel(), probe drivers
  K->>I: run /init as PID 1
  I->>S: mount real root, switch_root
  S->>S: units → multi-user.target → getty
```

## 5. Step by step, with what can go wrong
| # | Stage | Key job | Typical failure | First thing to check |
|---|---|---|---|---|
| 1 | Power/reset | rails in sequence, reset released | dead board, random resets | scope the rails and reset; PMIC config |
| 2 | Boot ROM | read boot pins, load + verify SPL | nothing on UART | boot-mode pins/fuses; is the image at the right offset? |
| 3 | SPL | DDR training, console | SPL banner then hang | DDR timing config for *your* memory part |
| 4 | TF-A | EL3 monitor, PSCI | hang after BL31 banner | TF-A platform port, memory map |
| 5 | OP-TEE | secure world | hang / secure firewall errors | reserved memory overlap |
| 6 | U-Boot | find and load OS | "Bad Linux ARM64 Image magic", "Wrong FDT" | load addresses, file names, `bootcmd` |
| 7 | Kernel | MMU on, drivers | silence after "Starting kernel..." | add `earlycon` to `bootargs`; wrong DTB |
| 8 | initramfs | find/unlock root | "Gave up waiting for root device" | missing storage driver/module, wrong `root=` |
| 9 | systemd | start services | stuck at a unit, emergency shell | `systemctl --failed`, `journalctl -b` |
| 10 | getty | login | no prompt on serial | wrong console in `console=`; getty unit |

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| SPL | Secondary Program Loader: a mini U-Boot that fits in SRAM |
| DDR training | calibrating the timing between SoC and DRAM chips so reads/writes are reliable |
| TF-A / BL31 | Trusted Firmware-A, the EL3 runtime that stays resident; provides PSCI |
| PSCI | the standard API Linux uses to ask firmware to turn CPU cores on/off |
| OP-TEE | open-source Trusted Execution Environment (secure world OS) |
| FIT image | a U-Boot container holding kernel + DTB(s) + initramfs, optionally signed |
| DTB / DT overlay | compiled device tree / a patch applied on top for add-on hardware |
| `bootargs` | the kernel command line (`console=`, `root=`, `quiet`, ...) |
| initramfs | a RAM filesystem with early userspace tools |
| PID 1 | the first userspace process; if it dies, the kernel panics |

## 7. Picture it on your own board
Look at the actual files on your SD card or eMMC boot partition and match each one to a stage:
```bash
# On a Yocto AM62A build:   ls tmp/deploy/images/<machine>/
#   tiboot3.bin  tispl.bin  u-boot.img  Image  *.dtb  *.dtbo
# On i.MX95:                imx-boot-*.bin-flash_*  Image  *.dtb
# On a Raspberry Pi:        ls /boot/firmware
#   start4.elf  fixup4.dat  config.txt  kernel8.img  bcm2711-rpi-4-b.dtb  overlays/  cmdline.txt
```

## 8. In real embedded products
- **Your AM62A → i.MX95 migration** changed stages 2–6 completely (TI's R5 SPL + TIFS vs NXP's ELE + System Manager + imx-boot container), while stages 7–10 barely changed. That's a great interview story. Write it up in `me/journal/`.
- **Ubuntu on arm64 servers** replaces stages 2–6 with **UEFI** firmware + shim + GRUB, and uses **ACPI** instead of DT. Ubuntu Core on boards uses signed boot assets and a TPM/secure boot chain (week 7).
- **Boot time** (week 6) is the sum of all ten stages. You can't optimise what you haven't measured per stage.

## 9. Do it :material-shield-check: SAFE-ON-BOARD
1. Connect a USB-UART (3.3 V!) to the Pi's GPIO14/15 (or your AM62A/i.MX95 debug UART). Open it with `picocom -b 115200 /dev/ttyUSB0`.
2. Power-cycle and **save the whole log**: `picocom ... | tee boot.log`, or use `grabserial -t` for timestamps per line.
3. Annotate `boot.log` with the stage number (1–10) beside each section.
4. After login: `systemd-analyze`, `systemd-analyze blame | head -20`, `systemd-analyze critical-chain`, `systemd-analyze plot > boot.svg`.
5. Save it all to `me/journal/` as **your week-6 baseline**.

**Then Lab 01** (Wednesday): build stages 7–9 yourself in QEMU → [Lab 01](../../labs/lab01-qemu-arm64-boot.md).

## 10. When it breaks: debugging scenarios
- **Silent board, nothing on UART.** Is the UART really the boot console (`stdout-path` in DT, U-Boot config)? Check the boot pins, the power rails and the image offset. If you have JTAG, halt the core and read the PC: is it still in ROM?
- **"Starting kernel ..." then silence.** Add `earlycon` (or `earlycon=pl011,0x...`) to `bootargs`. Check you passed the DTB for *this* board and that the kernel Image matches its architecture.
- **Kernel panic: VFS: Unable to mount root fs.** Check `root=`, that the storage driver is built in (not a module) when there's no initramfs, and the partition table.

## 11. Common mistakes
- Mixing up **initrd** (an old block-device image) and **initramfs** (a cpio unpacked to tmpfs). Modern Linux uses initramfs.
- Assuming U-Boot is always present. The Pi firmware and UEFI systems can skip it.
- Forgetting that TF-A **stays resident**. Power management bugs (CPU hotplug, suspend) often live there.

## 12. Interview questions
- 🟡 Walk me through the boot process of an ARM64 embedded board. *(Answer in the [question bank](../../interview/question-bank.md#linux-fundamentals).)*
- 🟡 Why does SPL exist? Why not load U-Boot directly?
??? success "Model answer"
    The Boot ROM can only load into on-chip SRAM because DRAM isn't initialised yet, and SRAM is too small for full U-Boot. SPL is a minimal U-Boot build that fits in SRAM, initialises (trains) DDR and the console, then loads the larger stages (TF-A, OP-TEE, U-Boot) into DRAM. On some SoCs, vendor firmware does this job instead (the Pi's GPU firmware, NXP's OEI/System Manager pieces).
- 🔴 Where in the boot chain does secure boot verification happen, and what's the root of trust?
??? success "Model answer"
    The root of trust is immutable ROM code plus a hash of the OEM public key burned into one-time-programmable fuses. ROM verifies SPL/first-stage containers (NXP AHAB via ELE, TI on HS devices). Each stage then verifies the next: SPL verifies a signed FIT containing TF-A, OP-TEE and U-Boot, and U-Boot verifies the signed kernel FIT. On UEFI, firmware verifies shim, shim verifies GRUB, and GRUB verifies the kernel. A measured boot additionally records hashes into TPM PCRs for attestation and for sealing disk-encryption keys.
- 🎭 A customer's board randomly fails to boot about 1 time in 50 at SPL. How do you approach it?

## 13. Going deeper
- U-Boot docs: [bootflow / standard boot](https://docs.u-boot.org/en/latest/develop/bootstd/index.html) · [TI K3 boot flow](https://docs.u-boot.org/en/latest/board/ti/k3.html) · [arm64 booting protocol](https://docs.kernel.org/arch/arm64/booting.html)
- Bootlin's [embedded Linux training](https://bootlin.com/doc/training/embedded-linux/) chapters on bootloaders.
!!! note "What changed since 2.6.34"
    In 2010 ARM boards used board files and `ATAGS`. Today: device tree is mandatory, arm64 has a defined boot protocol (x0 = DTB), U-Boot has *standard boot* (bootflows), and UEFI on Arm (SystemReady) lets generic distro images boot on many boards, which matters a lot for Ubuntu.

## 14. Revision notes
- 10 stages; memory constraints explain the order (SRAM → DRAM).
- SPL trains DDR; TF-A is resident at EL3 (PSCI); OP-TEE is the secure world.
- U-Boot hands Image + DTB + initramfs to the kernel, with x0 = DTB address.
- initramfs unlocks or mounts the real root, then `switch_root`; systemd is PID 1.
- Debug by stage: know the *last line printed* and what comes next.

## 15. Knowledge check
- [ ] Draw the 10 stages from memory, with the EL for each.
- [ ] For your AM62A and i.MX95, name the file that contains each early stage.
- [ ] Explain it back in 3 sentences: why can't the ROM load Linux directly?
- [ ] Answer the 5 questions at the bottom of the illustration.
