# *Linux Kernel Development* (Love, 3rd ed.): chapter map

!!! info "How to use this map"
    The book is a beautiful, readable tour of the kernel's core. It describes **Linux 2.6.34 (2010)**, though. Each chapter below lists the week you read it, the lab that makes it real, interview hooks, and **what changed since**, so you never quote outdated facts in an interview.
    The book is copyrighted. Buy or borrow your own copy (ISBN 978-0672329463). This site explains the ideas in its own words.

| Ch | Topic | Read in | Hands-on lab | Interview hook | What changed since 2.6.34 |
|---|---|---|---|---|---|
| 1 | Intro to the kernel | W1 | Explore `/proc`, `uname -a`, kernel source tree | "Monolithic vs microkernel?" | Version scheme is now N.x (6.x); ~9-10 week release cycle; LTS + Ubuntu SRU kernels; Rust support (6.1+) |
| 2 | Getting started | W1 | Lab 01: cross-build arm64 kernel, boot in QEMU | "How do you configure and build a kernel?" | Git is universal; `make LLVM=1`; `scripts/config`; kernel docs in reST at docs.kernel.org |
| 3 | Process management | W1 | Module that walks `task_struct` list; `/proc/<pid>/status` | "Process vs thread in Linux?" | `clone3()`, pidfd; `task_struct` grew (cgroups, seccomp, BPF hooks); thread_info moved into task_struct on arm64 |
| 4 | Scheduling | W5 | `chrt`, `taskset`, `perf sched`, measure context switches | "How does the Linux scheduler pick the next task?" | **CFS → EEVDF (6.6)**; SCHED_DEADLINE (3.14); energy-aware scheduling on big.LITTLE; **PREEMPT_RT merged (6.12)**; sched_ext (6.12) |
| 5 | System calls | W1 | `strace`; add a syscall in a QEMU kernel | "What happens on `read()`?" | arm64 uses `svc #0` and a generic syscall table; vDSO for time calls; seccomp-bpf; io_uring (5.1) |
| 6 | Data structures | Deep B.3 | Kernel `list_head`, kfifo, rbtree in a module | "How does the kernel's linked list work without type-specific code?" | idr → **xarray**; **maple tree** for VMAs (6.1) |
| 7 | Interrupts | W3 | Threaded IRQ on a GPIO from your sensor/button | "Top half vs bottom half?" | IRQF_DISABLED gone (handlers always run with IRQs off); threaded IRQs standard; IRQ domains; GICv3 on arm64 |
| 8 | Bottom halves | W3 | Workqueue in your SHT3x driver | "Softirq vs tasklet vs workqueue?" | **Tasklets deprecated → BH workqueues (6.9)**; concurrency-managed workqueues (cmwq, 2.6.36) |
| 9 | Sync intro | W5 | Race condition demo in a module, then fix | "What is a race condition? A deadlock?" | lockdep is standard; KCSAN data-race detector |
| 10 | Sync methods | W5 | Spinlock vs mutex benchmark | "When can you sleep?" | **BKL removed (2.6.39)**; RCU everywhere; `refcount_t`; LKMM formal memory model; RT-mutex based locks on PREEMPT_RT |
| 11 | Timers and time | W6 | hrtimer module; measure jitter | "What is a jiffy? HZ?" | Tickless (NO_HZ_IDLE/FULL) standard; hrtimers central; `timer_setup()` API (4.15) |
| 12 | Memory management | W6 | kmalloc vs vmalloc in a module; `/proc/slabinfo` | "kmalloc vs vmalloc?" | **SLAB removed, SLUB only (6.8)**; SLOB removed (6.4); CMA; highmem fading (irrelevant on arm64); memory cgroups; folios |
| 13 | VFS | W9 | Tiny filesystem / procfs entry | "What are inode, dentry, file?" | Folio-based address_space ops; new mount API (5.2); overlayfs, squashfs important for snaps |
| 14 | Block I/O | W9 | `fio` with different schedulers | "How does a write reach the disk?" | **blk-mq is the only path (5.0)**; CFQ/deadline/noop → mq-deadline, BFQ, kyber, none; NVMe; io_uring |
| 15 | Address space | W6 | `/proc/<pid>/maps`, `pmap`; trigger page faults | "What happens on a page fault?" | **Maple tree replaced VMA rbtree (6.1)**; per-VMA locks (6.4); 5-level paging (x86) and 52-bit VA (arm64) |
| 16 | Page cache | W6 | `vmtouch`, `drop_caches`, `vmstat` | "Why does Linux 'use all my RAM'?" | **Folios (5.16+)**; writeback per-bdi; MGLRU (6.1) |
| 17 | Devices and modules | W3 | P02 driver + sysfs attributes | "Explain the device model." | Device tree on ARM (it barely features in the book!); devres `devm_*`; deferred probe; fw_devlink |
| 18 | Debugging | W3 | Decode a real oops; `git bisect` a regression | "How do you debug a kernel crash?" | ftrace, perf, eBPF, KASAN, KCSAN, kdump/crash, dynamic debug, `decode_stacktrace.sh` |
| 19 | Portability | W1 (skim) | Endianness & alignment test on ARM vs x86 | "How do you write portable driver code?" | arm64 dominant in embedded; `__be32`/`le16_to_cpu` sparse checks; RISC-V upstream |
| 20 | Patches and community | W10 | Send your first patch (see open-source ladder) | "How does a patch get into Linux?" | b4, lore.kernel.org, `checkpatch.pl`, `get_maintainer.pl`; Rust and DCO norms |
