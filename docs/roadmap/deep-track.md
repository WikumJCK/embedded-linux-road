# Deep track: the long road (week 11 onward)

The fast track gets you interview-ready. The deep track makes you the engineer that semiconductor companies fight over. It runs at the same rhythm (2 h on weekdays, a weekend build), roughly **one track block of 2–4 weeks at a time**, chosen by `/week` according to your weakest confidence scores.

**How to read this page:** each track lists its lessons **in sequence**. **[FT]** marks a lesson already covered in the fast track (you'll revisit it deeper, not repeat it). **[I]** = must know for interviews · **[M]** = mastery for professional work. Lessons are generated just in time with `/lesson <track>.<n>`.

## Track M: CPU and computer architecture (from the bottom)
*This track is why you won't be replaceable. Everything else sits on it.*

1. Bits, logic gates and the clocked state machine (how a CPU is just a big FSM) [M]
2. The instruction cycle: fetch → decode → execute → writeback [I]
3. ISA vs microarchitecture: Armv8-A/Armv9-A, x86-64, RISC-V [I]
4. Registers, calling conventions (AAPCS64), the stack frame [I]
5. Reading arm64 assembly from `objdump -d` and `gcc -S` [M]
6. Pipelines, hazards, branch prediction and why `likely()` exists [I]
7. Superscalar and out-of-order execution, Spectre-class side channels [M]
8. Cache hierarchy: lines, sets, associativity, write-back, MESI/MOESI coherency [I]
9. Virtual memory hardware: MMU, page tables (4-level, 4K/16K/64K granules), TLB, ASID [I]
10. Exception levels EL0–EL3, secure world, TrustZone, TF-A, OP-TEE [I]
11. Interrupt controllers: GICv3/v4, SPIs/PPIs/SGIs/LPIs, affinity routing [I]
12. Memory ordering and barriers (`dmb`, `dsb`, `isb`), acquire/release, kernel memory model [M]
13. SIMD: NEON/SVE and auto-vectorisation [M]
14. Timers: the Arm generic timer, clocksource/clockevent [M]
15. Power: DVFS, idle states, PSCI, big.LITTLE/DynamIQ, energy-aware scheduling [I]
16. SMMU/IOMMU and DMA coherency [M]
17. Buses and interconnects: AXI/AHB/APB, NoC; PCIe basics (TLPs, BARs, enumeration) [M]
18. Heterogeneous SoCs: GPU, NPU, DSP (Hexagon), ISP, VPU and how Linux talks to them [M]
19. x86 for comparison: rings, APIC, ACPI vs DT, UEFI [I]
20. RISC-V privileged architecture (M/S/U), SBI, OpenSBI [M]

## Track A: Linux fundamentals and internals
1. Linux architecture and the kernel/user split [FT]
2. Filesystem Hierarchy Standard, `/proc`, `/sys`, `/dev` [I]
3. Processes and threads [FT] → signals, sessions, process groups, job control [I]
4. Virtual memory from userspace: mmap, brk, page faults, overcommit [I]
5. Scheduling from userspace: nice, chrt, taskset, cgroups cpu controller [I]
6. System calls [FT] → seccomp, vDSO, io_uring [M]
7. IPC: pipes, FIFOs, UNIX sockets, shared memory, message queues, eventfd, D-Bus [I]
8. systemd in depth: units, targets, dependencies, ordering, sandboxing options, journald, udev [I]
9. The boot process [FT] → U-Boot internals (env, boot scripts, distro boot, bootflow), SPL, FIT images [I]
10. initramfs: dracut/initramfs-tools, early userspace [I]
11. Filesystems and mounting: ext4, squashfs, overlayfs, tmpfs, fstab, bind mounts [I]
12. Administration and debugging: journalctl, dmesg, ss, lsof, strace, coredumps [I]

## Track B: Kernel and driver development
1. Kernel source, Kconfig/Kbuild, cross-compiling for arm64 [I]
2. Modules [FT] · device model [FT] · DT [FT]
3. Kernel data structures: `list_head`, kfifo, idr/xarray, rbtree, maple tree [I] (LKD ch 6)
4. Character devices in depth: `file_operations`, ioctl design, `poll`, mmap [I]
5. Platform drivers, MFD, regmap [I]
6. I2C [FT] → SPI drivers, spidev, DMA with SPI [I]
7. GPIO: gpiolib, gpio-chip drivers, IRQ chips, the SX1509 as a case study [I]
8. Pinctrl, clocks (CCF), regulators, reset controllers, power domains [I]
9. Interrupts [FT] → threaded IRQs, IRQ domains, chained/nested IRQ chips [M]
10. Deferred work: softirq, tasklets → BH workqueues, workqueues, kthreads, timers, hrtimers [I] (LKD ch 8, 11)
11. Locking: atomics, spinlocks, mutexes, rwsems, seqlocks, RCU, lockdep [I] (LKD ch 9–10)
12. Memory allocation in drivers: kmalloc/vmalloc/devm, DMA API (coherent vs streaming), CMA, DMA-BUF [I] (LKD ch 12)
13. sysfs, debugfs, configfs, procfs: choosing the right ABI [I]
14. IIO and hwmon subsystems (sensor drivers done right) [M]
15. Kernel debugging: kgdb, KASAN, KCSAN, lockdep, kmemleak, crash/kdump, `perf` for kernel [I] (LKD ch 18)
16. Hardware bring-up methodology: power rails → clocks → UART → DDR → boot → peripherals [I]
17. ARM SoC integration: mainline vs vendor kernels, upstreaming a board [M]
18. Rust for Linux: why and what's there [M]
19. Real-time Linux: PREEMPT_RT, latency measurement (cyclictest) [I]

## Track C: Yocto and distributions
1. BitBake architecture: tasks, the dependency graph, sstate, signatures [I]
2. Layers, priorities, overrides (new syntax), bbappends [I]
3. Machine, distro, image configuration [I]
4. Kernel and U-Boot recipes, `linux-yocto` vs vendor kernels, kernel fragments [I]
5. Packaging in Yocto (rpm/ipk/deb), package feeds, runtime package management [I]
6. devtool, eSDK, SDK generation [I]
7. Build debugging: `bitbake -e`, `-g`, task logs, `bitbake-diffsigs` [I]
8. Reproducible builds, license compliance, SBOM (`create-spdx`), CVE checking [I]
9. Project P03: a custom image with your driver from P02 [I]
10. Yocto vs Buildroot vs Ubuntu: the honest comparison [I]

## Track D: Ubuntu and Debian ecosystem
1. Packaging [FT] → library packaging, symbols files, multiarch [I]
2. Launchpad workflow: bugs, merge proposals, SRU process, the -proposed pocket [I]
3. Ubuntu kernel: flavours, SRU cadence, `linux-firmware`, DKMS [I]
4. Ubuntu Core [FT] → custom gadget and kernel snaps for a new board [I]
5. snapd internals: assertions, refresh, confinement implementation [M]
6. Ubuntu Pro, ESM, Livepatch, Landscape [I]
7. cloud-init, netplan, subiquity/autoinstall [I]
8. Ubuntu on Arm: UEFI on arm64 (SystemReady), u-boot-based images, Raspberry Pi images [I]
9. Enabling a new board in Ubuntu (Canonical partner engineering) [M]

## Track E: C, C++ and system programming
1. Advanced C: UB, aliasing, `volatile`, `restrict`, alignment, packing, bit fields, inline asm [I]
2. Pointers and memory, plus data structures in C (list, ring buffer, hash table, tree) [I]
3. Function pointers and callback tables (how the kernel's `ops` structs work) [I]
4. Concurrency: pthreads, mutex/condvar, C11 atomics, lock-free ring buffers [I]
5. File descriptors, epoll, signals, timers (timerfd), eventfd [I]
6. Processes, IPC and sockets [FT, week 8]
7. C++17/20: RAII, smart pointers, move semantics, templates, constexpr, STL [I]
8. CMake (modern, targets), cross toolchain files, pkg-config [I]
9. Testing: unity/cmocka/GoogleTest, sanitizers (ASan, UBSan, TSan), fuzzing (libFuzzer) [I]
10. GDB mastery, core dumps, remote gdbserver on targets [I]

## Track F: Networking
1. Layers and frames [FT] · TCP/UDP [FT]
2. DNS, DHCP, NTP, ICMP in depth [I]
3. TLS 1.3, certificates, PKI [I]
4. Linux network stack internals: sk_buff, NAPI, GRO/GSO, qdiscs, XDP/eBPF [M]
5. Network namespaces, bridges, veth, VLANs, nftables, tc [I]
6. Performance: latency/jitter, iperf3, socket buffers, interrupt coalescing, RSS/RPS [I]
7. Wireshark and tcpdump mastery [I]

## Track G: IoT and communication protocols
For **each** protocol: architecture → frame/packet format → connection → flow → errors → performance → security → a C or Python implementation exercise.
1. UART, RS-232, RS-485 (Modbus RTU) [I]
2. SPI and I2C at the electrical level (logic analyzer labs) [I]
3. CAN / CAN-FD, SocketCAN, J1939 intro [I]
4. Ethernet PHY/MAC, MDIO, RGMII [M]
5. BLE: GAP, GATT, advertising, BlueZ on Linux [I]
6. MQTT, CoAP, HTTP/REST, WebSocket [I]
7. DDS and ROS 2: QoS, discovery, micro-ROS/XRCE-DDS [I]
8. Cloud: Azure IoT Hub/DPS, AWS IoT, Node-RED, cloud-to-edge patterns [I]

## Track H: Security
1. Permissions, capabilities, sudo [FT] · AppArmor [FT] · SELinux basics [I]
2. Secure Boot, UEFI, TPM 2.0, measured boot, FDE [FT → M]
3. Firewalls: nftables, iptables (legacy), UFW [I]
4. SSH hardening, mTLS, device identity, certificate rotation [I]
5. CVE/CVSS, USNs, SBOM, supply chain (SLSA, reproducibility, signing) [I]
6. Secure OTA and firmware signing, anti-rollback [FT → M]
7. Threat modelling (STRIDE) for an IoT device; IEC 62443 and the EU Cyber Resilience Act [I]
8. Project P13: a hardened, secure IoT device end to end [M]

## Track I: Multimedia and graphics
1. V4L2 and the Media Controller, subdevs, `media-ctl` [I]
2. Camera drivers: sensor driver anatomy (IMX219 as a case study), CSI-2 receivers, ISPs, libcamera [I]
3. DMA-BUF, dma-heaps, zero-copy pipelines [I]
4. GStreamer internals: caps negotiation, buffer pools, queues, latency, hardware plugins [I]
5. ALSA: PCM, ASoC (codec/platform/machine drivers), PipeWire [I]
6. DRM/KMS: CRTC/planes/encoders/connectors, atomic modeset [I]
7. Wayland vs X11, Weston/Mutter, EGL, Mesa, OpenGL ES basics [I]
8. Hardware acceleration: VPU (V4L2 M2M codecs), GPU, NPU [M]

## Track J: Performance optimisation
1. Method [FT] · perf [FT] · ftrace [FT] · boot-time [FT]
2. eBPF and bpftrace for production observability [I]
3. Memory profiling: Valgrind (massif, cachegrind), heaptrack, `/proc/<pid>/smaps` [I]
4. Interrupt latency and real-time: cyclictest, rtla, osnoise, timerlat [I]
5. Storage and I/O optimisation: fio, filesystem choice, writeback tuning [I]
6. Power profiling: measuring energy, runtime PM, wakeup sources [I]
7. GStreamer/graphics optimisation [FT → M]
8. Compiler optimisation: -O levels, LTO, PGO, `-mcpu` tuning [I]
9. Project P14: a full system bottleneck analysis report [M]

## Track K: Containers and cloud-edge
1. Namespaces/cgroups [FT] · Docker/OCI [FT]
2. LXD system containers (Canonical) [I]
3. Kubernetes fundamentals; MicroK8s at the edge [I]
4. Edge architectures: fleet management, OTA for containers [I]

## Track L: Engineering practice and open source
1. Git like a kernel developer: rebase -i, format-patch, send-email, b4, range-diff [I]
2. Code review: giving and receiving [I]
3. Licences: GPL-2.0 (and "only"), LGPL, MIT, Apache-2.0, BSD; EXPORT_SYMBOL_GPL [I]
4. Kernel contribution workflow: MAINTAINERS, checkpatch, mailing lists, patch versions [I] (LKD ch 20)
5. Technical writing: design docs, ADRs, customer-facing docs [I]
6. Testing strategy: unit, integration, HIL, KUnit, kselftest, LAVA [I]
7. CI/CD for embedded: GitHub Actions, Launchpad builders, Yocto autobuilder [I]
8. Debugging methodology: bisect, minimise, hypothesise, instrument [I]

## Semiconductor path (Qualcomm / NVIDIA / AMD / Intel / Arm)
After the deep track, you go further in M (architecture), B (upstream drivers) and J (performance):
- **NVIDIA:** Jetson L4T BSP, Tegra kernel, nvgpu, CUDA basics, Holoscan, DeepStream (you own an Orin!)
- **Qualcomm:** Snapdragon/QCS platforms, Qualcomm Linux (Yocto), remoteproc/rpmsg, Hexagon DSP, the upstream `arm64/boot/dts/qcom` community
- **AMD:** Xilinx/AMD adaptive SoCs (you used Xilinx), PetaLinux/Yocto, amdgpu
- **Intel:** x86 platform, ACPI, UEFI, i915/xe graphics, power management (RAPL, P-states)
- **Arm:** SystemReady, TF-A, SCMI, Arm performance libraries
