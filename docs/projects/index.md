# Projects

Projects are where knowledge turns into proof. Each one ends in a **public artefact** (a repo, a write-up, a PPA, a patch) that an interviewer can open.
:material-shield-check: **SAFE-ON-BOARD**: fine on your real hardware. :material-delete-alert: **DISPOSABLE-VM**: may break the OS, so use WSL/QEMU/Multipass first.

| # | Project | Week | Hardware | No-hardware alternative |
|---|---|---|---|---|
| P01 | Debian package for a C daemon | 2 | Pi (any arm64) | WSL Ubuntu + `sbuild` with an arm64 chroot via qemu-user |
| P02 | Your own SHT3x I2C kernel driver | 3 | Pi + SHT3x + logic analyzer | QEMU with an emulated I2C device (`-device tmp105`) |
| P03 | Custom Yocto image with your driver | deep C.9 | AM62A or i.MX95, or Pi with `meta-raspberrypi` | `MACHINE=qemuarm64` |
| P04 | Sensor → MQTT snap on Ubuntu Core | 4 | Pi (separate SD card) | Ubuntu Core in QEMU (amd64 image) |
| P05 | MQTT IoT system with mTLS | 8 | ESP32 + Pi | Python publisher in WSL |
| P06 | epoll TCP/UDP telemetry server in C | 8 | Pi | WSL |
| P07 | Secure OTA: STM32 + Linux | 7 | STM32 (SWD) + Pi | Renode for STM32; QEMU for Linux |
| P08 | Profile and optimise an app (≥5×) | 5 | Pi 4/5 or Jetson | WSL (no PMU counters, so use `perf` in a Multipass VM or on the Pi) |
| P09 | Containerise the IoT stack (by hand first) | 9 | Pi | WSL |
| P10 | Hardware-integration write-up | 10 | (your i.MX95 work) | none |
| P11 | Boot-time challenge | 6 | Pi | QEMU (less realistic) |
| P12 | Camera pipeline latency study | 6 | Jetson Orin or i.MX95 + IMX219 | `v4l2loopback` + `videotestsrc` |
| P13 | Hardened secure IoT device, end to end | deep H.8 | Pi + TPM module (optional) + ESP32 | QEMU + swtpm |
| P14 | System bottleneck analysis report | deep J.9 | Jetson | any Linux box |

---

## P01: Debian package for a C daemon {#p01}
:material-book-open-page-variant: **Full step-by-step guide: [P01 · Package and publish a C sensor daemon](p01-debian-package.md)**

**Goal:** `sht3x-logd`, a small C daemon that reads temperature/humidity (via `/dev/i2c-1` or hwmon sysfs) and logs to journald and a CSV.
**Steps:** CMake project → `debmake`/`dh_make` → write `debian/control`, `rules` (dh), `changelog`, `copyright` (DEP-5), `.service` → `dpkg-buildpackage -us -uc` → `lintian -EvIL +pedantic` until clean → `sbuild -d noble --arch=arm64` → sign with GPG → upload to a Launchpad PPA → install on the Pi with `add-apt-repository`.
**Done when:** `apt install sht3x-logd` on the Pi works from your PPA, the service starts, `lintian` is clean, and you can explain every file in `debian/`.
**Interview story:** "I packaged and published my own daemon in a PPA; here's how dependencies and the systemd integration work."

## P02: Your own SHT3x I2C kernel driver {#p02}
**Goal:** `sht3x_lite.ko`, written from the datasheet and *then* compared with upstream `drivers/hwmon/sht3x.c`.
**Steps:**
1. Hello module.
2. Write an `i2c_driver` with `of_match_table` and a DT overlay.
3. Single-shot measurement with clock stretching off, plus CRC-8.
4. Expose it through hwmon (`temp1_input`, `humidity1_input`).
5. Add a periodic mode using a delayed workqueue.
6. Add `dev_dbg` and dynamic debug.
7. Capture the bus on the logic analyzer and annotate the waveform.
8. Run `checkpatch.pl --strict` until clean.

**Stretch:** add a `regmap` version. Write a tiny **fake I2C adapter** driver (the FPGA-bridge idea from your CV) that forwards to `i2c-gpio`.
**Done when:** the readings match the upstream driver within tolerance, and you can explain each line of probe().

## P03: Custom Yocto image with your driver {#p03}
**Goal:** a `meta-<yourname>` layer with: a machine `.bbappend`, a kernel module recipe (`inherit module`) for P02, a DT overlay, an image recipe based on `core-image-minimal` + your daemon from P01 (as a recipe), an SPDX SBOM and CVE check enabled.
**Done when:** the image boots on the board or `qemuarm64`, the module autoloads, and `bitbake -g` shows your dependency graph.

## P04: Sensor → MQTT snap on Ubuntu Core {#p04}
**Goal:** a strictly confined snap `sht3x-mqtt` (daemon) that publishes readings. It is configured with `snap set sht3x-mqtt broker=...` and uses the `i2c` and `network` interfaces.
**Steps:** `snapcraft.yaml` (core24) → build → install with `--dangerous` on Ubuntu Core on the Pi → connect the interfaces → configure hook → build your **own model assertion** and image with `ubuntu-image` → test `snap refresh` and `snap revert`.
**Done when:** the device boots your image, the snap runs confined, and a forced bad refresh rolls back.

## P05: MQTT IoT system with mTLS {#p05}
**Goal:** ESP32 (SHT3x/ADXL345) → Mosquitto on the Pi (TLS, client certificates from your own CA) → a Python subscriber → InfluxDB/Grafana or a simple web dashboard.
**Extras:** LWT for offline detection, QoS comparison under induced packet loss (`tc netem`), retained config topics.
**Done when:** an unauthenticated client is rejected, and a Wireshark capture shows the TLS 1.3 handshake.

## P06: epoll TCP/UDP telemetry server in C {#p06}
**Goal:** a single-threaded `epoll` server: TCP for commands (length-prefixed framing), UDP for high-rate telemetry, graceful shutdown with `signalfd`, and a load generator.
**Done when:** it handles 1000 concurrent clients on the Pi, you measured latency percentiles, and it runs clean under ASan/UBSan/valgrind.

## P07: Secure OTA for STM32 + Linux {#p07}
**Goal:** a design doc (threat model, key management, A/B layout, failure matrix) plus a prototype:
- An STM32 bootloader that verifies an Ed25519 signature (monocypher or TinyCrypt) over the image and enforces a monotonic version counter, then jumps to slot A or B.
- The app confirms a good boot or the watchdog triggers a rollback.
- Linux side: compare RAUC vs SWUpdate vs Mender vs snap refresh.

**Done when:** a tampered image is rejected, a downgraded image is rejected, and pulling power mid-update doesn't brick the device.

## P08: Profile and optimise an app {#p08}
**Goal:** a naive C image filter (YUV422 → gray → 5×5 blur → Sobel) on 1080p frames. Make it ≥5× faster.
**Path:** baseline `perf stat` → flame graph → loop order / cache blocking → `-O3 -mcpu=native` → NEON intrinsics or auto-vectorisation → pthreads → measure each step.
**Done when:** you have a table of each optimisation with the measured gain, plus before/after flame graphs, in a write-up.

## P09: Containerise the IoT stack {#p09}
**Goal:** (1) a container *by hand*: `unshare --pid --mount --net --uts --fork`, an overlayfs root, a cgroup v2 memory limit; (2) Docker Compose with Mosquitto + collector + Grafana; (3) the same on LXD.
**Done when:** you can explain what Docker does that your by-hand container doesn't.

## P10: Hardware-integration write-up {#p10}
**Goal:** a 1500-word public portfolio post. Cover your i.MX95 multi-camera + FPGA-tunnelled I2C architecture: the problem, a topology diagram, a DT excerpt (sanitised, with no employer secrets), the bring-up debugging story with scope captures, and lessons learned.
**Done when:** someone outside your company reviews it, and it's linked from your GitHub/LinkedIn. **Check with your employer what you may share.**

## P11: Boot-time challenge {#p11}
**Goal:** Pi from power-on to app running: baseline → target −50%. Measure with a GPIO toggle plus the logic analyzer (true wall-clock). Work through the bootloader, the kernel config, an initramfs vs none, and systemd units.
**Done when:** a table shows each change, its saving and its trade-off.

## P12: Camera pipeline latency study {#p12}
**Goal:** measure glass-to-glass latency (an LED blinking in front of the camera, captured by a second camera, or a GPIO + photodiode) for a CSI-2 → V4L2 → GStreamer → display pipeline. Optimise it with DMA-BUF zero-copy, the right caps, hardware converters and queue tuning.
**Done when:** you have a before/after latency distribution.

## P13: Hardened secure IoT device {#p13}
**Goal:** everything from week 7 on one device: secure boot (where the board supports it), an encrypted data partition, AppArmor profiles, nftables, mTLS identity, signed updates, an SBOM and a CVE scan, plus a STRIDE threat model document.

## P14: System bottleneck analysis report {#p14}
**Goal:** pick a realistic workload on the Jetson (camera → inference → MQTT). Find the bottleneck with the USE method across CPU, memory, I/O, network and GPU, write it up like a consultant report for a customer, and present it in 10 minutes.
