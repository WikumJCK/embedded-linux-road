# Interview question bank

**Attempt first, then open the answer.** Say your answer out loud, or write it in `me/journal/`, before clicking. Run `/mock <topic>` to have Claude ask these questions, grade you and follow up like a real interviewer.
Levels: 🟢 beginner · 🟡 intermediate · 🔴 advanced · 🎭 scenario (Canonical-style).

!!! tip "Growing bank"
    This page holds the core questions. Each lesson adds its own questions, and `/mock` generates new ones from your weak spots and saves them to `me/mock-results/`.

## Linux fundamentals
- 🟢 What is the difference between a process and a thread in Linux?
??? success "Model answer"
    Both are `task_struct`s, which the kernel schedules the same way. A thread is a task that **shares** its address space (`mm_struct`), file table, signal handlers etc. with others, because it was created with `clone(CLONE_VM|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD...)`. A process (`fork`) gets copies, made lazily with copy-on-write. The PID you see in `ps` is actually the TGID; each thread has its own TID. Real use: threads for shared state with cheap communication; processes for isolation (a crash doesn't take out the others).

- 🟡 Walk me through the boot of an ARM64 embedded board, from power-on to a login prompt.
??? success "Model answer"
    Boot ROM (in silicon, verifies and loads the first stage from eMMC/SD/SPI) → SPL/first-stage loader (initialises DDR; on TI AM62A this runs on an R5 core with TIFS; on i.MX95 the ELE/ROM loads a container) → TF-A BL31 (EL3 secure monitor, PSCI) and optionally OP-TEE (secure world) → U-Boot proper (EL2/EL1; env, loads kernel Image/FIT + DTB + initramfs) → the kernel (head.S, MMU on, `start_kernel`: memory, scheduler, IRQs, drivers via initcalls, mounts the initramfs) → `/init` in the initramfs (find and mount the real root, `switch_root`) → systemd (PID 1: units, targets, udev, journald) → getty/login or the graphical target. Mention measurement (`systemd-analyze`) and security (each stage verifies the next = chain of trust).

- 🟡 What happens, step by step, when a program calls `read(fd, buf, n)`?
??? success "Model answer"
    The glibc wrapper puts the syscall number in `x8` and the args in `x0–x2`, then `svc #0` → exception to EL1 → the kernel entry saves registers → syscall table → `ksys_read` → `fdget(fd)` → `vfs_read` → the file's `f_op->read`/`read_iter` (page cache for regular files: on a hit, copy; on a miss, submit I/O and sleep) → `copy_to_user` → return the count in `x0` → `eret` back to EL0. Errors come back as negative errno, which glibc converts to -1 and sets `errno`.

- 🔴 Why can free memory look almost zero on a healthy Linux system?
??? success "Model answer"
    Linux uses spare RAM for the page cache (and slab caches). That memory is *reclaimable*. Look at `MemAvailable` in `/proc/meminfo`, not `MemFree`. Real pressure shows up as reclaim activity (`vmstat` si/so, `pgscan`), PSI (`/proc/pressure/memory`) or OOM kills.

## Kernel and drivers
- 🟢 What is a kernel module? Why `EXPORT_SYMBOL_GPL`?
- 🟡 Explain the path from `insmod` to your driver's `probe()` being called.
??? success "Model answer"
    `init_module` syscall → the module is loaded, relocated, `module_init` runs → `i2c_add_driver()` registers the driver with the I2C bus → the driver core walks the existing devices on that bus and calls `bus->match` (OF compatible, ACPI, or the id_table) → on a match, `really_probe` → your `probe()`. Devices come from DT: at boot, the I2C controller driver's probe registers an adapter, and `of_i2c_register_devices` creates an `i2c_client` for each child node. If a resource (clock, regulator, GPIO) isn't ready, probe returns `-EPROBE_DEFER` and the driver core retries later.

- 🟡 Spinlock or mutex in an interrupt handler? Why?
??? success "Model answer"
    A spinlock (`spin_lock_irqsave` when the same lock is also taken in process context). Interrupt context cannot sleep, and a mutex may sleep. Keep the hold time tiny. If the work is long, use a threaded IRQ (it runs in a kthread, so it can sleep and take mutexes) or a workqueue.

- 🔴 Your driver works on 6.1 but hangs at boot on 6.8. How do you find the cause?
- 🎭 A partner's new SoC boots Ubuntu but the camera doesn't show up. How do you triage it?

## Yocto
- 🟢 Difference between a recipe, a layer, and a bbappend?
- 🟡 Why did changing one variable cause a full rebuild? How do you investigate?
??? success "Model answer"
    Task signatures (hashes of a task's inputs, including variables it depends on) changed, so sstate missed. Use `bitbake-diffsigs` / `bitbake-dumpsig` on the old and new sigdata to see which variable changed. Fixes: avoid date/time or host-specific values in variables, use `vardepsexclude` where it is legitimate, and share sstate/hash equivalence servers.
- 🔴 How do you produce reproducible builds and an SBOM for a product image?
- 🎭 A customer has a Yocto product but wants 10 years of security updates. Advise them.

## Ubuntu and Debian
- 🟢 What's in a .deb file?
- 🟡 How would you ship a patched version of a library in Ubuntu without breaking dependants?
- 🟡 How does a snap get access to `/dev/i2c-1`?
??? success "Model answer"
    Under strict confinement, the snap declares a plug on the `i2c` interface. Its slot is provided by the gadget snap, which names the bus path. The interface is connected (`snap connect` or auto-connect via a store assertion). snapd then generates AppArmor rules and a device cgroup entry allowing exactly that device node. Debug denials with `journalctl` / `snappy-debug`.
- 🟢 What's the difference between dpkg and APT?
??? success "Model answer"
    dpkg installs, removes and queries individual `.deb` files on the local system. It runs maintainer scripts, tracks file ownership and package states in `/var/lib/dpkg`, but doesn't fetch packages or resolve dependencies. APT works on top: it reads repository sources, verifies signed indexes, resolves dependencies (Depends/Recommends/Conflicts/Breaks), picks versions by pin priority, downloads and verifies `.deb`s, then calls dpkg in the right order.
- 🟢 What are the five pockets of an Ubuntu release, and what goes in each?
- 🟡 What's the difference between a source package and a binary package? Which files make up a source package?
??? success "Model answer"
    A source package is what you *build from*: a `.dsc` (description + hashes, signed), the pristine upstream `.orig.tar.*` and the packaging `.debian.tar.*` (or a single tarball for native packages). One source package can produce several binary packages (`.deb`), the installable, architecture-specific results, e.g. `openssl`, `libssl3`, `libssl-dev`. Launchpad and Debian accept source uploads and build binaries on their own builders.
- 🟡 Explain the Debian version string `2:1.4~rc2-3ubuntu0.1`.
??? success "Model answer"
    Epoch `2` (overrides any version without a higher epoch, used only after a numbering mistake). Upstream version `1.4~rc2` (`~` sorts *before* everything, so this is lower than `1.4`). Debian revision `3`. `ubuntu0.1` is an Ubuntu change on top of Debian's revision 3, numbered `0.1` as is typical for a stable/security update to an already-released Ubuntu so it doesn't collide with a later `ubuntu1` in the development release.
- 🟡 What do `Breaks` and `Replaces` do together, and when do you need them?
- 🟡 Your postinst fails on upgrade. What state is the package in and how do you recover?
- 🔴 Walk me through what happens between `dput` of a source package and a user receiving the update on Ubuntu.
??? success "Model answer"
    The signed `_source.changes` is uploaded to Launchpad, which checks the signature against the uploader's registered key and their upload rights (PPA owner, or archive permissions). Launchpad builds binaries in clean chroots on each enabled architecture. For the main archive, packages land in `-proposed`. There, autopkgtests for the package and its reverse dependencies run, installability is checked, and the proposed-migration tool lets it migrate to the release pocket (development release) when nothing regresses. For stable releases, an SRU goes through review, `-proposed`, user verification of the test case and a minimum ageing period, then is copied to `-updates`, often with phased rollout. Security fixes are built in a private PPA and published to `-security` with a USN. Mirrors sync; users get it via `apt upgrade` or unattended-upgrades.
- 🔴 How does Ubuntu handle a library ABI break (SONAME bump)? What's a transition?
- 🎭 The customer's devices run an Ubuntu LTS with their own apps from a private PPA. A security fix for a library they also ship privately is released. How do you make sure their devices get it and don't keep the vulnerable private copy?
- 🔴 Explain how Ubuntu Core performs a transactional kernel update with rollback.
- 🎭 A silicon partner wants Ubuntu certified on their new board. Plan the enablement work.

## C / C++
- 🟢 What does `volatile` guarantee, and what doesn't it guarantee?
- 🟡 Implement a lock-free single-producer/single-consumer ring buffer. What ordering do you need?
- 🔴 What undefined behaviour have you hit in embedded code, and how do you find it systematically?

## Networking and IoT
- 🟢 TCP vs UDP: when would you choose each on a robot?
- 🟡 Explain TIME_WAIT. Why does it exist and when does it hurt?
- 🟡 Draw the MQTT QoS 2 flow.
??? success "Model answer"
    PUBLISH (packet id) → PUBREC → PUBREL → PUBCOMP. The receiver stores the packet id at PUBREC and won't deliver it twice; PUBREL/PUBCOMP release that state. This gives exactly-once delivery between those two hops only, not end to end.
- 🔴 Throughput over a 200 ms RTT link is 2 Mbit/s on a 100 Mbit link. Why, and how do you fix it?
- 🎭 A fleet of 10k devices must report to the cloud securely. Design the identity and provisioning.

## Security
- 🟢 What are Linux capabilities?
- 🟡 Explain the chain of trust in Secure Boot on an i.MX or a UEFI system.
- 🔴 How do you prevent a rollback attack in OTA updates?
- 🎭 A high-severity CVE in the kernel affects a customer's devices. Walk through the response.

## Performance
- 🟢 What's the difference between latency and throughput?
- 🟡 A customer says "the system is slow". What do you do first?
??? success "Model answer"
    Clarify: what is slow, by how much, since when, measured how? Get a baseline. Then a quick 60-second triage: `uptime`, `dmesg -T | tail`, `vmstat 1`, `mpstat -P ALL 1`, `pidstat 1`, `iostat -xz 1`, `free -m`, `sar -n DEV 1`, `top`. Apply the USE method to each resource. Form a hypothesis, then go to the targeted tool (`perf record -g`, off-CPU analysis, ftrace, bpftrace). Change one thing and re-measure.
- 🔴 Reduce boot time from 40 s to 10 s on an Ubuntu Core device. Your plan?
- 🔴 Explain false sharing and how you'd detect it.

## System architecture and leadership
- 🎭 Design the software architecture for a security robot: Linux SoC + MCUs + cameras + cloud.
- 🎭 You disagree with a customer's technical decision that will hurt them later. What do you do?
- 🎭 Tell me about a time you debugged a hard hardware/software issue. (Prepare 3 STAR stories.)
