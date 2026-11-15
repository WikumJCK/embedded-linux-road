# Fast track: 10 weeks to interview-ready

!!! abstract "Target"
    **Embedded Linux Senior Software Engineer – Optimisation, Canonical.** The job is to make Ubuntu run *well* on new silicon, across the whole stack (kernel → GUI), and to act as technical lead with customers from cloud to edge.
    **Start:** Mon 2026-11-16 · **Mock-ready:** Sun 2027-01-24 · **Apply:** around week 6–7. The hiring process takes weeks, so keep studying through it.

## The weekly rhythm (so it never gets boring)

| Day | Time | Mode | What happens |
|---|---|---|---|
| Mon | 2 h | :material-book-open: **Story** | New concept. Illustration first, then the lesson |
| Tue | 2 h | :material-book-open: **Story** | Second concept, plus reading from LKD or the docs |
| Wed | 2 h | :material-flask: **Lab** | Hands-on in QEMU or on the Pi |
| Thu | 2 h | :material-book-open: **Story** | Third concept |
| Fri | 2 h | :material-head-question: **Quiz + revise** | `/quiz`, spaced repetition, update the tracker |
| Sat | 4–6 h | :material-hammer-wrench: **Build** | The week's project on real hardware |
| Sun | 1–2 h | :material-bug: **Break-fix** *or* :material-sword: **Boss fight** | Odd weeks: a debugging challenge. Even weeks: a mock interview (`/mock`) |

**Priority legend:** **P0** = the Canonical interview depends on it · **P1** = expected for a senior · **P2** = professional mastery, can continue after the interview.
**Exercise safety:** :material-shield-check: SAFE-ON-BOARD · :material-delete-alert: DISPOSABLE-VM (it might break the system).

---

## Week 1: How a computer becomes Linux
**Objective:** explain, from memory, everything between pressing power and the login prompt on an ARM board, and what the kernel actually *is*.
**Prerequisites:** none, which is what makes this week the foundation.
**LKD:** ch 1 (Intro), ch 2 (Getting started), ch 3 (Process management), ch 5 (System calls), ch 19 (Portability: skim).

| # | Lesson | Pri | Key concepts, in order |
|---|---|---|---|
| 1.1 | [What a kernel is](../lessons/w01/01-what-a-kernel-is.md) | P0 | Hardware needs a manager · user vs kernel mode · monolithic vs microkernel · modules · kernel source tree tour · kernel versions and LTS · Ubuntu kernel flavours |
| 1.2 | [Power-on to login](../lessons/w01/02-power-on-to-login.md) | P0 | Boot ROM · SPL · TF-A (BL31) · OP-TEE · U-Boot · FIT/Image + DTB · kernel decompress → `start_kernel` · initramfs · `/sbin/init` = systemd · targets · getty · UEFI/GRUB variant (Ubuntu on arm64 servers) |
| 1.3 | [Processes and task_struct](../lessons/w01/03-processes-and-task-struct.md) | P0 | Program vs process vs thread · `task_struct` · PID/TGID · `fork`/`clone`/`exec` · copy-on-write · process states · zombies · `/proc/<pid>` |
| 1.4 | [System calls](../lessons/w01/04-system-calls.md) | P0 | Library vs syscall · `svc #0` on arm64 · syscall table · `copy_from_user` · vDSO · `strace` |
| 1.5 | [CPU primer: arm64](../lessons/w01/05-cpu-arm64-primer.md) | P1 | Registers · exception levels EL0–EL3 · interrupts and exceptions · MMU and virtual memory (preview) · caches L1/L2/L3 · why this matters for optimisation |

- **Lab (Wed):** [Lab 01: boot an arm64 kernel + BusyBox initramfs in QEMU](../labs/lab01-qemu-arm64-boot.md) :material-delete-alert:
- **Build (Sat):** on the Pi, capture the full boot log over UART with your logic analyzer or a USB-UART adapter, and annotate each stage. Run `systemd-analyze`, `systemd-analyze blame` and `critical-chain`. Save it as a baseline for week 6. :material-shield-check:
- **Break-fix (Sun):** in QEMU, remove `init` from the initramfs, then pass a wrong `root=`. Read the panic and explain it.
- **Deliverables:** an annotated boot log; Lab 01 working; a 1-page "boot chain on AM62A vs i.MX95 vs Pi" comparison (your own experience!); the self-rating column filled in the gap matrix.
- **Interview questions:** "Walk me through the boot process of an ARM board." · "What is the difference between a process and a thread in Linux?" · "What happens when you call `read()`?" · "Why does the kernel need an initramfs?"
- **Docs:** [kernel boot parameters](https://docs.kernel.org/admin-guide/kernel-parameters.html) · [arm64 booting](https://docs.kernel.org/arch/arm64/booting.html) · [Bootlin embedded Linux slides](https://bootlin.com/doc/training/embedded-linux/) · [Arm: exception model](https://developer.arm.com/documentation/102412/latest/)

## Week 2: Debian and Ubuntu packaging (P0)
**Objective:** build, lint and publish a proper Debian source and binary package for a C application. Understand how Ubuntu is assembled from packages, which is the opposite of the Yocto mindset.
**Prerequisites:** week 1 (filesystem layout, systemd basics).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 2.1 | [Ubuntu vs Yocto: two philosophies](../lessons/w02/01-ubuntu-vs-yocto.md) | P0 | Binary distro vs build-from-source · archive, pockets (release/updates/security/proposed) · LTS cadence · HWE kernels · Ubuntu flavours for IoT (Server, Core, Desktop) |
| 2.2 | [dpkg and APT internals](../lessons/w02/02-dpkg-and-apt.md) | P0 | .deb = ar(control.tar, data.tar) · maintainer scripts (preinst/postinst…) · dependency resolution · `/var/lib/dpkg` · apt sources (deb822) · pinning · signed `InRelease` |
| 2.3 | [Anatomy of `debian/`](../lessons/w02/03-anatomy-of-debian-dir.md) | P0 | control · changelog · rules (dh sequencer) · copyright (DEP-5) · install files · source format 3.0 (quilt) · patches with quilt |
| 2.4 | [Building like Canonical](../lessons/w02/04-building-like-canonical.md) | P0 | `dpkg-buildpackage` · `sbuild`/schroot · `lintian` · `autopkgtest` · Launchpad · PPAs · `dput` · signing with GPG |
| 2.5 | [Policy and good citizenship](../lessons/w02/05-policy-libraries-systemd.md) | P1 | Debian Policy highlights · versioning (epochs, `~`, `ubuntu1`) · library packaging, SONAME and symbols · systemd unit integration (`dh_installsystemd`) |

- **Lab (Wed):** [Lab 02: dissect, break and repair Debian packages](../labs/lab02-debian-packages.md) :material-delete-alert:
- **Build (P01):** [package your own C sensor daemon](../projects/p01-debian-package.md) (reads SHT3x via `/dev/i2c-*` or hwmon), with a systemd unit, a man page, `lintian`-clean output, an `sbuild` build for arm64, and an upload to a PPA. :material-shield-check:
- **Boss fight #1 (Sun):** `/mock linux-fundamentals+packaging` (30 min).
- **Interview questions:** "How would you add a patch to an Ubuntu package?" · "What is the difference between Depends, Recommends and Pre-Depends?" · "How does APT know a package is genuine?" · "Yocto or Ubuntu for a customer's IoT product? Discuss."
- **Docs:** [Ubuntu Packaging Guide](https://canonical-ubuntu-packaging-guide.readthedocs-hosted.com/) · [Debian Policy](https://www.debian.org/doc/debian-policy/) · [Guide for Debian Maintainers](https://www.debian.org/doc/manuals/debmake-doc/) · [Launchpad PPA help](https://help.launchpad.net/Packaging/PPA)

## Week 3: The kernel driver model, from your own I2C driver (P0)
**Objective:** write, build and load your own I2C driver, and explain probe → sysfs → IRQ → deferred work. Turn "integrated drivers" into "wrote drivers".
**Prerequisites:** week 1 (kernel/user split), C pointers and structs.
**LKD:** ch 17 (Devices and modules), ch 7 (Interrupts), ch 8 (Bottom halves), ch 18 (Debugging).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 3.1 | Kernel modules | P0 | `module_init`/`exit` · Kbuild out-of-tree · `insmod`/`modprobe`/`depmod` · symbols and `EXPORT_SYMBOL_GPL` · licensing |
| 3.2 | The device model | P0 | bus / device / driver / class · kobject and sysfs · matching (`of_match_table`, `compatible`) · probe/remove · devres (`devm_*`) · deferred probe |
| 3.3 | Device tree for drivers | P0 | nodes, `reg`, `interrupts`, phandles · bindings in YAML · `dtbs_check` · overlays on the Pi · pinctrl, clocks, regulators |
| 3.4 | I2C subsystem deep dive | P0 | adapter / algorithm / client · `i2c_transfer` · SMBus helpers · `regmap` · i2c-mux (PCA9548) · how you'd write the FPGA-bridge adapter |
| 3.5 | Interrupts and deferred work | P0 | top half / bottom half · `request_threaded_irq` · softirq · tasklets (deprecated) · workqueues · interrupt context rules |
| 3.6 | Kernel debugging basics | P0 | `printk`/`dev_dbg` + dynamic debug · reading an oops · `addr2line`/`faddr2line` · `ftrace` function tracer (preview) |

- **Lab:** a hello module, then a misc char device with `read`/`write`/`ioctl`. :material-delete-alert: in QEMU first, then the Pi.
- **Build (P02):** [your own SHT3x driver](../projects/index.md#p02) on the Pi: DT overlay, `regmap`, hwmon or IIO interface, CRC check, periodic sampling with a workqueue. Compare it line by line with upstream `drivers/hwmon/sht3x.c`. Capture the I2C transaction on the logic analyzer. :material-shield-check:
- **Break-fix:** a DT overlay with a wrong `reg` address and a wrong `compatible`. Find both using `dmesg`, `/sys/bus/i2c/devices`, `i2cdetect` and dynamic debug.
- **Interview questions:** "Explain what happens from `insmod` to `probe()`." · "Spinlock or mutex inside an interrupt handler? Why?" · "What is deferred probing and how do you debug it?" · "Your I2C sensor is not detected. Your debug steps?"
- **Docs:** [Driver model](https://docs.kernel.org/driver-api/driver-model/index.html) · [I2C writing clients](https://docs.kernel.org/i2c/writing-clients.html) · [DT usage model](https://docs.kernel.org/devicetree/usage-model.html) · [Bootlin kernel driver slides](https://bootlin.com/doc/training/linux-kernel/) · [LDD3, free](https://lwn.net/Kernel/LDD3/) (old, so check against current kernels)

## Week 4: Ubuntu Core and snaps (P0)
**Objective:** build a strictly confined snap, put it on a custom Ubuntu Core image for the Pi, and explain transactional updates.
**Prerequisites:** week 2 (packaging), week 3 (device access).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 4.1 | Why snaps exist | P0 | Immutable OS · transactional updates and rollback · confinement · channels/tracks · stores (Snap Store, dedicated/brand stores) |
| 4.2 | Snapcraft | P0 | `snapcraft.yaml` · parts and plugins · bases (core24) · apps and daemons · build with LXD/Multipass · `--destructive-mode` |
| 4.3 | Confinement and interfaces | P0 | strict/classic/devmode · AppArmor + seccomp + device cgroup underneath · plugs/slots · `i2c`, `gpio`, `serial-port`, `network` interfaces · `snap connections` · debugging denials (`snappy-debug`) |
| 4.4 | Ubuntu Core anatomy | P0 | the snaps that make it up: gadget, kernel, base, snapd · model assertions · `ubuntu-image` · recovery modes · FDE with TPM (preview of week 7) |
| 4.5 | Fleet and lifecycle | P1 | refresh control, validation sets · Landscape · Ubuntu Pro for devices |

- **Build (P04):** [sensor → MQTT snap on Ubuntu Core on the Pi](../projects/index.md#p04): strict confinement, the `i2c` interface, a daemon, config hooks (`snap set`), and a custom model plus `ubuntu-image`. :material-shield-check: (use a separate SD card)
- **Break-fix:** the snap fails with "permission denied" on `/dev/i2c-1`. Find the AppArmor denial and fix it with the right interface.
- **Boss fight #2:** `/mock kernel-drivers+snaps`.
- **Interview questions:** "How does Ubuntu Core guarantee an update can't brick a device?" · "What does a gadget snap contain?" · "How is a snap confined? Name the kernel mechanisms."
- **Docs:** [Snapcraft docs](https://snapcraft.io/docs) · [Ubuntu Core docs](https://ubuntu.com/core/docs) · [Interfaces](https://snapcraft.io/docs/supported-interfaces)

## Week 5: Performance I, measuring before guessing (P0)
**Objective:** profile a program and the kernel with perf and ftrace. Read a flame graph. Explain scheduling and locking costs.
**Prerequisites:** weeks 1 and 3. **LKD:** ch 4 (Scheduling), ch 9–10 (Synchronization).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 5.1 | The optimisation method | P0 | USE method · RED · the scientific loop (measure → hypothesise → change one thing → re-measure) · latency vs throughput · percentiles |
| 5.2 | perf | P0 | PMU counters (cycles, instructions, cache-misses) · `perf stat`, `perf record -g`, `perf report`, `perf top` · flame graphs · off-CPU analysis |
| 5.3 | ftrace and trace-cmd | P0 | function / function_graph tracers · tracepoints · `trace-cmd record`, KernelShark · kprobes · bpftrace (intro) |
| 5.4 | The scheduler | P0 | runqueues · CFS → **EEVDF** · nice, weights · RT classes (FIFO/RR/DEADLINE) · CPU affinity, isolcpus · context-switch cost · `PREEMPT_RT` |
| 5.5 | Synchronisation and its cost | P0 | atomics · spinlocks · mutexes · RCU idea · lock contention · cache-line bouncing / false sharing |
| 5.6 | Caches and memory, for performance | P1 | cache lines · locality · prefetch · NUMA (server) · `perf c2c` |

- **Build (P08):** [profile and optimise](../projects/index.md#p08) a deliberately slow image-processing C program (YUV422 → grayscale + blur) on the Pi or Jetson. Goal: at least 5× faster through algorithmic, cache, SIMD (NEON) and threading changes, with a before/after flame graph. :material-shield-check:
- **Break-fix:** a userspace program with false sharing between threads. Find it with `perf c2c` and fix it.
- **Interview questions:** "A customer says the system is 'slow'. What do you do first?" · "Explain the difference between `perf` sampling and ftrace tracing." · "What is priority inversion, and how does Linux address it?"
- **Docs:** [Brendan Gregg: perf](https://www.brendangregg.com/perf.html) · [ftrace](https://docs.kernel.org/trace/ftrace.html) · [EEVDF scheduler](https://docs.kernel.org/scheduler/sched-eevdf.html) · *Systems Performance*, 2nd ed. (book)

## Week 6: Performance II: boot, memory, power, pixels (P0)
**Objective:** cut the Pi's boot time, explain memory management and the page cache, tune power/thermal, and speed up a camera pipeline.
**Prerequisites:** week 5. **LKD:** ch 11 (Time), ch 12 (Memory), ch 15 (Address space), ch 16 (Page cache).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 6.1 | Boot-time optimisation | P0 | Measure (grabserial, `initcall_debug`, `systemd-analyze plot`) · bootloader (U-Boot delays, falcon mode) · kernel (config trim, modules vs built-in, `quiet`, deferred initcalls) · userspace (unit ordering, socket activation) |
| 6.2 | Memory management | P0 | pages, zones · buddy allocator · SLUB · kmalloc vs vmalloc · per-CPU data · OOM killer · CMA (cameras!) |
| 6.3 | Process address space and page cache | P0 | VMAs · page faults · mmap · page cache and folios · writeback · `free`, `vmstat`, `/proc/meminfo`, `smem` |
| 6.4 | Power and thermal | P0 | cpufreq governors (schedutil) · cpuidle states · runtime PM · thermal zones and throttling · `powertop`, `turbostat` (x86) |
| 6.5 | Multimedia pipeline optimisation | P1 | DMA-BUF zero-copy · CMA · V4L2 → GStreamer → Wayland path · DRM/KMS planes · `GST_TRACERS` latency · hardware encoders/ISP |

- **Build (P11):** [boot-time challenge](../projects/index.md#p11): take the week-1 baseline on the Pi and go as low as you can. Record each step in a table. Then a [camera pipeline latency study](../projects/index.md#p12) on Jetson/i.MX95. :material-shield-check:
- **Boss fight #3:** `/mock performance` (the most important one).
- **Interview questions:** "Reduce boot time of an Ubuntu Core device from 40 s to 10 s: your plan." · "Why is free memory low on Linux and is that bad?" · "Device throttles after 10 minutes — how do you investigate?"
- **Docs:** [Bootlin boot-time slides](https://bootlin.com/doc/training/boot-time/) · [CPUFreq](https://docs.kernel.org/admin-guide/pm/cpufreq.html) · [Memory management docs](https://docs.kernel.org/admin-guide/mm/index.html) · [systemd-analyze](https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html)

## Week 7: Security, from the silicon root of trust upwards (P0/P1)
**Objective:** explain the chain of trust from ROM to the snap, and design a secure OTA for STM32 + Linux.
**Prerequisites:** weeks 1, 2 and 4.

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 7.1 | Users, permissions, capabilities | P0 | DAC · setuid · capabilities · sudo · namespaces preview |
| 7.2 | MAC: AppArmor (and SELinux basics) | P0 | profiles, complain vs enforce, `aa-status`, writing a profile · how snaps use it |
| 7.3 | Secure Boot and the chain of trust | P0 | UEFI Secure Boot (shim, GRUB, signed kernel) · ARM: ROM key fuses → signed SPL/U-Boot (HAB/AHAB on NXP, TI HS devices) · measured boot and the TPM · FDE on Ubuntu Core |
| 7.4 | Patching and vulnerability management | P0 | CVE, CVSS · USNs · Ubuntu Pro/ESM · Livepatch · SBOM (SPDX/CycloneDX) · supply chain |
| 7.5 | Crypto for engineers | P1 | hashing, signatures, PKI, X.509 · TLS 1.3 handshake · mTLS device identity · GPG for packages |
| 7.6 | Secure updates | P0 | A/B, anti-rollback counters, signed images, watchdog confirmation · Mender/RAUC/SWUpdate vs snaps |

- **Build (P07):** [secure OTA architecture](../projects/index.md#p07): a design doc plus a prototype. Ed25519-signed firmware verified by an STM32 bootloader, A/B slots, and an anti-rollback counter. On Linux, signed artefacts and a RAUC or snap-refresh comparison. :material-shield-check: (the STM32 can be reflashed over SWD)
- **Break-fix:** a misconfigured SSH server plus world-writable systemd unit in a disposable VM. Harden it with ufw/nftables and AppArmor. :material-delete-alert:
- **Interview questions:** "How does Ubuntu Core protect user data if the device is stolen?" · "Explain Secure Boot on an i.MX device." · "A critical CVE hits OpenSSL. As a Canonical engineer, what's the customer process?"
- **Docs:** [Ubuntu security](https://ubuntu.com/security) · [AppArmor (Ubuntu Server docs)](https://documentation.ubuntu.com/server/how-to/security/apparmor/) · [Ubuntu Core FDE](https://ubuntu.com/core/docs/full-disk-encryption)

## Week 8: Networking and IoT protocols, revised properly (P1)
**Objective:** go from Ethernet frames to MQTT over mTLS. Write socket code in C. Read a pcap like a story.
**Prerequisites:** C, week 7 (TLS).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 8.1 | Layers and frames | P1 | OSI vs TCP/IP · Ethernet, MAC, ARP · VLAN · IPv4/IPv6, CIDR, subnetting · routing table · NAT |
| 8.2 | TCP and UDP for real | P0 | 3-way handshake · state machine (TIME_WAIT!) · flow vs congestion control (cubic, BBR) · Nagle/delayed ACK · UDP use cases, multicast |
| 8.3 | Linux networking stack | P1 | sk_buff · NAPI · `ip`, `ss`, `ethtool`, `tc` · namespaces + veth + bridge · nftables |
| 8.4 | Socket programming in C | P0 | blocking vs non-blocking · `select`/`poll`/`epoll` · TCP framing |
| 8.5 | IoT protocols | P1 | MQTT 3.1.1/5 (QoS flows, retained, LWT) · CoAP · HTTP/REST · WebSocket · CAN and SocketCAN · DDS/ROS 2 QoS · micro-ROS + XRCE-DDS |

- **Build (P05 + P06):** [epoll TCP/UDP telemetry server in C](../projects/index.md#p06) plus [MQTT system with mTLS](../projects/index.md#p05): ESP32 → Mosquitto (on the Pi) → a Python subscriber → dashboard. Capture and annotate it in Wireshark. :material-shield-check:
- **Boss fight #4:** `/mock networking+security`.
- **Interview questions:** "Explain TIME_WAIT and when it hurts." · "Packet loss on a robot's DDS link — how to debug?" · "MQTT QoS 2 — draw the message flow."
- **Docs:** [Beej's Guide to Network Programming](https://beej.us/guide/bgnet/) · [MQTT 5 spec](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html) · [micro-ROS docs](https://micro.ros.org/docs/)

## Week 9: Containers, filesystems and system design (P1)
**Objective:** build a container by hand, understand VFS and block I/O, and practise customer system-design scenarios.
**Prerequisites:** weeks 1–8. **LKD:** ch 13 (VFS), ch 14 (Block I/O).

| # | Lesson | Pri | Key concepts |
|---|---|---|---|
| 9.1 | Namespaces and cgroups | P1 | 8 namespace types · cgroup v2 controllers · `unshare`, `nsenter` · overlayfs |
| 9.2 | Docker/OCI and LXD | P1 | images, layers, registries · OCI runtime (runc) · Docker Compose · LXD system containers (Canonical) · container security |
| 9.3 | VFS and filesystems | P1 | superblock / inode / dentry / file · ext4, squashfs (snaps!), overlayfs, tmpfs |
| 9.4 | Block I/O and storage performance | P1 | bio, blk-mq, I/O schedulers · eMMC/SD/NVMe · `fio`, `iostat` |
| 9.5 | System design for customers | P0 | requirements → architecture → trade-offs · Yocto vs Ubuntu Core vs Ubuntu Server · cloud-to-edge (MQTT, k8s/MicroK8s at the edge) · how to present it |

- **Build (P09):** [containerise the IoT stack](../projects/index.md#p09): first a container *by hand* with `unshare` + `chroot` + cgroups, then Docker Compose with Mosquitto + collector + Grafana. :material-delete-alert: for the by-hand part.
- **Interview scenarios:** "A silicon partner gives you a new SoC. Plan Ubuntu enablement for it." · "The customer wants Yocto but also LTS security updates. Advise them."
- **Docs:** [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html) · [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) · [OCI runtime spec](https://github.com/opencontainers/runtime-spec)

## Week 10: The gauntlet
**Objective:** interview-ready. Every CV claim can be defended, and every P0 topic can be explained from a whiteboard.
**LKD:** ch 20 (Patches and community).

| Day | Activity |
|---|---|
| Mon | `/defend-cv`: the full CV drill |
| Tue | `/mock full` (90 min, technical) |
| Wed | Canonical written-interview prep. Canonical asks detailed written questions about your education and experience, so draft and polish your answers in `me/journal/` |
| Thu | `/mock system-design` + leadership/behavioural (STAR stories) |
| Fri | Weak-spot blitz from the tracker's lowest-confidence items |
| Sat | **P10**: [hardware-integration write-up](../projects/index.md#p10) (your i.MX95 multi-camera story) published as a portfolio post + first upstream patch submitted ([ladder](../opensource/index.md)) |
| Sun | Final `/mock full`. Rest. |

---

## Measuring progress
- Every lesson row in `me/tracker.csv` moves: Not started → Learning → Needs revision → Practically completed → **Interview ready**.
- **Exit criteria for the fast track:** all P0 lessons "Interview ready"; P01, P02, P04, P08 done; 4 boss fights logged with scores of at least 7/10 in the last two; one upstream patch sent.
- After week 10, continue with the [deep track](deep-track.md).
