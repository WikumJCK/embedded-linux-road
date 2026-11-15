# 1.1 What a kernel is

!!! abstract "In one picture"
    The kernel is the only program allowed to touch the hardware directly. Every other program has to *ask* it.

**Time:** 30 min · **Track:** A · **Priority:** P0 · **LKD:** ch 1 "Overview of Operating Systems and Kernels", "Linux Versus Classic Unix Kernels"; ch 2 "The Kernel Source Tree", "A Beast of a Different Nature" · **Prereqs:** none

## 1. The idea in one breath
<p class="analogy">Think of a busy workshop with one set of expensive machines: CPU, memory, storage, network, sensors. If every worker grabbed machines whenever they liked, things would break and people would get hurt. So there's a <b>workshop manager</b>, the kernel. Workers (programs) hand in requests; the manager schedules machine time, hands out workspace, and stops anyone from touching someone else's work.</p>

## 2. Why it exists
On your STM32 there's no kernel. Your firmware *is* the only program, so it pokes registers directly. That's fine for one program. On a Linux SoC you run **hundreds** of programs from different authors, any of which might be buggy or malicious. Something has to:

- **share** the CPU between them (scheduling),
- give each its own **private memory** (virtual memory),
- give everyone the **same interface** to very different hardware (drivers, VFS),
- **protect** them from each other, and the hardware from all of them.

## 3. The problem it solves
| Without a kernel (bare metal) | With the Linux kernel |
|---|---|
| One program owns everything | Many programs share safely |
| A bug can corrupt anything | A bug kills one process; the rest survive |
| Each app writes its own I2C/SD/Ethernet code | Drivers written once, used through files (`/dev`, `/sys`) and sockets |
| Port the app to new hardware = rewrite | Port the kernel (BSP) once; apps don't change |

That last row is **your future job**: making Linux and Ubuntu run on new silicon, so that millions of apps "just work".

## 4. Architecture
```mermaid
flowchart TB
  subgraph EL0["User space · EL0 (unprivileged)"]
    A1[systemd] --- A2[your app] --- A3[gstreamer] --- A4[bash]
    L[C library: glibc / musl]
  end
  subgraph EL1["Kernel space · EL1 (privileged)"]
    SC[System call interface]
    P[Process mgmt & scheduler] --- MM[Memory mgmt] --- VFS[VFS & filesystems]
    NET[Network stack] --- DRV[Device drivers] --- IRQ[Interrupts & timers]
    ARCH[arch/arm64 · CPU-specific code]
  end
  HW[(Hardware: CPU cores · RAM · eMMC · I2C · CSI-2 · Ethernet)]
  A2 --> L --> SC
  SC --> P & MM & VFS & NET
  VFS --> DRV
  NET --> DRV
  DRV --> HW
  ARCH --> HW
  IRQ <-- interrupts --- HW
```

**Two modes, enforced by the CPU itself.** On arm64, user programs run at **EL0** and the kernel at **EL1**. Certain instructions (changing page tables, masking interrupts, touching device registers that aren't mapped for you) simply *fault* at EL0. You'll see the full ladder (EL0–EL3) in lesson 1.5.

**Monolithic, but modular.** Linux is a *monolithic* kernel: the scheduler, memory manager, filesystems, network stack and drivers all run in one privileged address space and call each other directly, which makes it fast. A *microkernel* (QNX, seL4, Zephyr partly) keeps only the minimum in the kernel and runs drivers as separate processes, which isolates them better but costs more message passing. Linux softens its monolithic design with **loadable modules** (`.ko` files) that you can insert at runtime. You've done this with your sensor drivers.

## 5. Step by step: what the kernel does all day
1. **Boots** the machine (lesson 1.2) and becomes the manager.
2. **Creates processes**: `fork`/`exec` (lesson 1.3).
3. **Schedules** them: picks who runs on which core, many times a second (week 5).
4. **Manages memory**: gives each process its own virtual address space and maps it to physical RAM (week 6).
5. **Answers system calls**: `read`, `write`, `ioctl`, `mmap`… (lesson 1.4).
6. **Handles interrupts**: "the I2C transfer finished", "a packet arrived", "the timer ticked" (week 3).
7. **Drives devices** through drivers, and exposes them as files in `/dev` and attributes in `/sys`.

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| Kernel space / user space | Privileged mode where the kernel runs / unprivileged mode where apps run |
| System call (syscall) | The official doorway from an app into the kernel |
| Process | A running program with its own memory |
| Driver | Kernel code that knows how to talk to one kind of hardware |
| Module (`.ko`) | A piece of kernel code you can load or unload at runtime |
| BSP | Board Support Package: the bootloader, kernel config/patches, device tree and firmware that make Linux run on a board |
| Mainline / vendor kernel | Linus's official tree / a SoC vendor's fork with extra (often not-yet-upstream) patches, e.g. `linux-imx`, `ti-linux-kernel` |

## 7. Picture it
Run this and look at the layers yourself:
```bash
uname -a                 # kernel version + architecture
cat /proc/version        # who built it, with which compiler
lsmod | head             # loaded modules
ls /sys/bus/i2c/devices  # devices the kernel found on I2C buses
```

## 8. In real embedded products
- Your **i.MX95** runs NXP's `linux-imx` (a vendor kernel) built by Yocto. Canonical's job is often to get such hardware working on **Ubuntu's** kernel, ideally with drivers **upstream** in mainline so they're maintained for 10+ years.
- Ubuntu ships kernel **flavours** (`generic`, `lowlatency`, `realtime` with Ubuntu Pro, and board-specific ones such as `raspi`). `uname -r` on Ubuntu shows something like `6.8.0-45-generic`.
- Releases: a new mainline version every ~9–10 weeks; **LTS** kernels are maintained for years; Ubuntu LTS releases use a kernel that Canonical maintains for the release's life (plus HWE kernels for newer hardware).

## 9. Do it :material-shield-check: SAFE-ON-BOARD (Pi) or WSL
**Tour the kernel source** (WSL, 10 min):
```bash
git clone --depth 1 https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git
cd linux && ls
#  arch/      CPU-specific code (arch/arm64!)     drivers/   ~70% of all code
#  kernel/    scheduler, signals, time            mm/        memory management
#  fs/        VFS + filesystems                   net/       network stack
#  include/   headers                             Documentation/  the docs you read online
find drivers/hwmon -name 'sht3*'        # the upstream driver for your SHT3x
find drivers/iio -name 'adxl345*'       # and your ADXL345
grep -rl "nxp,pca9548" drivers/ | head  # the I2C mux driver from your i.MX95 board
```
**Answer in your journal:** which directory holds the most code? (Hint: `du -sh */ | sort -h`.)

## 10. When it breaks
- *"Kernel panic: not syncing"* means the manager itself hit something it can't recover from. The whole machine stops. (Compare: an app crash just kills that app.)
- *"Oops"* means a kernel bug was caught. The kernel may limp on, but you can't trust it any more. Week 3 teaches you to decode one.

## 11. Common mistakes
- Thinking "Linux" = the whole OS. Strictly, Linux is the **kernel**. Ubuntu = Linux kernel + GNU userland + systemd + packages + policy.
- Thinking drivers are "programs". They're kernel code: no `main()`, no libc, they can't sleep in some contexts, and one bug can crash everything.
- Believing the kernel is a process. It's not a process that runs alongside others; it runs *on behalf of* processes (syscalls) or in response to hardware (interrupts), plus a few kernel threads.

## 12. Interview questions
- 🟢 What's the difference between kernel space and user space, and how does the CPU enforce it?
??? success "Model answer"
    Kernel space is code running at a privileged CPU level (EL1 on arm64, ring 0 on x86) with access to all memory and hardware. User space runs at EL0/ring 3 and can only touch its own virtual memory. The CPU enforces this: privileged instructions fault at EL0, and the MMU's page-table permission bits stop user code from accessing kernel pages. The only legitimate way in is a system call (`svc` on arm64), an exception, or an interrupt.
- 🟡 Monolithic vs microkernel: which is Linux, and what are the trade-offs?
??? success "Model answer"
    Linux is monolithic: all core services and drivers share one kernel address space and call each other directly, which is fast with low overhead. The trade-off is isolation: a driver bug can crash the whole system. Microkernels (QNX, seL4) move drivers and services into user-space processes that talk via IPC: better fault isolation and easier formal verification, at some performance cost. Linux softens this with loadable modules and, more recently, some user-space driver frameworks (UIO, VFIO).
- 🟡 What is a BSP, and what would you need to change to bring Linux up on a new board with a known SoC?

## 13. Going deeper
- Read LKD ch 1 and ch 2 "A Beast of a Different Nature": no libc in the kernel, no floating point, a small fixed-size stack, and synchronisation everywhere.
!!! note "What changed since 2.6.34"
    Versions are now 6.x with a ~9–10 week cycle. Rust is accepted for some drivers (6.1+). Docs moved to reStructuredText at [docs.kernel.org](https://docs.kernel.org). On ARM, **device tree** is mandatory (in 2010 many ARM boards still used C "board files").

## 14. Revision notes
- The kernel is the privileged manager: it schedules, manages memory, answers syscalls, handles interrupts and drives hardware.
- The CPU enforces the split: EL0 (apps) vs EL1 (kernel).
- Linux is monolithic + modular.
- Kernel = the porting layer, so a BSP makes apps portable.
- Most kernel code lives in `drivers/`, and that's where your career is.

## 15. Knowledge check
- [ ] Explain in 3 sentences, without notes, why your STM32 doesn't need a kernel but your i.MX95 does.
- [ ] Name 4 jobs of the kernel.
- [ ] Find the upstream driver file for one sensor you've used.
- [ ] Log it: `/log lesson 1.1 done, confidence ?/5`
