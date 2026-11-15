# P01: Package and publish a C sensor daemon

!!! abstract "What you'll have at the end"
    `sudo add-apt-repository ppa:<you>/sensors && sudo apt install sht3x-logd` works on your Raspberry Pi. The daemon reads the SHT3x, logs to the journal and a CSV, runs as a hardened systemd service, is lintian-clean, and has an autopkgtest. **It's your first public proof of Ubuntu packaging skill.**

**Week:** 2 (Saturday build, about 5 h) · **Lessons:** 2.2–2.5 · **Hardware:** Pi + SHT3x on I2C-1 (3.3 V, SDA=GPIO2, SCL=GPIO3, address 0x44) · **No hardware?** Use `--fake` mode (built into the code below).
:material-shield-check: Installing on the Pi is safe. :material-delete-alert: Build in WSL/sbuild.

## Milestones
| # | Milestone | Proof |
|---|---|---|
| 1 | Upstream project builds with CMake | `./build/sht3x-logd --once` prints a reading |
| 2 | `debian/` written; `dpkg-buildpackage -us -uc` works | a `.deb` exists |
| 3 | lintian clean (`-EvIL +pedantic`) | no E/W tags |
| 4 | sbuild clean build for amd64 **and** arm64 | both build logs succeed |
| 5 | autopkgtest passes | `autopkgtest ... -- schroot noble-amd64` is green |
| 6 | Uploaded to your PPA; installed on the Pi | `apt policy sht3x-logd` shows your PPA |
| 7 | Upgrade path: release 0.1.1, `apt upgrade` restarts the service | `journalctl -u sht3x-logd` shows the restart |

## 1. The upstream project (about 1 h)
```text
sht3x-logd/
├── CMakeLists.txt
├── src/sht3x-logd.c
├── sht3x-logd.1        (man page)
└── LICENSE             (MIT)
```
`CMakeLists.txt`:
```cmake
cmake_minimum_required(VERSION 3.16)
project(sht3x-logd VERSION 0.1.0 LANGUAGES C)
include(GNUInstallDirs)
add_executable(sht3x-logd src/sht3x-logd.c)
target_compile_options(sht3x-logd PRIVATE -Wall -Wextra -Wpedantic)
install(TARGETS sht3x-logd RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES sht3x-logd.1 DESTINATION ${CMAKE_INSTALL_MANDIR}/man1)
```
`src/sht3x-logd.c` (userspace I2C via `/dev/i2c-N`; in P02 you'll replace this with your own kernel driver):
```c
#include <errno.h>
#include <fcntl.h>
#include <getopt.h>
#include <linux/i2c-dev.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stop;
static void on_signal(int s) { (void)s; stop = 1; }

/* CRC-8, polynomial 0x31, init 0xFF (SHT3x datasheet section 4.12) */
static uint8_t crc8(const uint8_t *d, int n) {
    uint8_t c = 0xFF;
    for (int i = 0; i < n; i++) {
        c ^= d[i];
        for (int b = 0; b < 8; b++) c = (c & 0x80) ? (uint8_t)((c << 1) ^ 0x31) : (uint8_t)(c << 1);
    }
    return c;
}

static int read_sht3x(int fd, double *t, double *rh) {
    const uint8_t cmd[2] = { 0x24, 0x00 };          /* single shot, high repeatability, no clock stretching */
    uint8_t r[6];
    if (write(fd, cmd, 2) != 2) return -errno;
    usleep(16000);                                   /* max measurement time ~15.5 ms */
    if (read(fd, r, 6) != 6) return -errno;
    if (crc8(r, 2) != r[2] || crc8(r + 3, 2) != r[5]) return -EBADMSG;
    *t  = -45.0 + 175.0 * ((r[0] << 8) | r[1]) / 65535.0;
    *rh = 100.0 * ((r[3] << 8) | r[4]) / 65535.0;
    return 0;
}

int main(int argc, char **argv) {
    const char *bus = "/dev/i2c-1", *csv = NULL;
    int addr = 0x44, period = 10, once = 0, fake = 0, opt;
    static const struct option lo[] = {
        {"bus",1,0,'b'}, {"addr",1,0,'a'}, {"period",1,0,'p'}, {"csv",1,0,'c'},
        {"once",0,0,'o'}, {"fake",0,0,'f'}, {"version",0,0,'V'}, {0,0,0,0} };
    while ((opt = getopt_long(argc, argv, "b:a:p:c:ofV", lo, NULL)) != -1) {
        switch (opt) {
        case 'b': bus = optarg; break;            case 'a': addr = (int)strtol(optarg, NULL, 0); break;
        case 'p': period = atoi(optarg); break;   case 'c': csv = optarg; break;
        case 'o': once = 1; break;                case 'f': fake = 1; break;
        case 'V': puts("sht3x-logd 0.1.0"); return 0;
        default: fprintf(stderr, "usage: %s [--bus DEV] [--addr 0x44] [--period S] [--csv FILE] [--once] [--fake]\n", argv[0]); return 2;
        }
    }
    signal(SIGTERM, on_signal); signal(SIGINT, on_signal);
    int fd = -1;
    if (!fake) {
        if ((fd = open(bus, O_RDWR)) < 0 || ioctl(fd, I2C_SLAVE, addr) < 0) {
            fprintf(stderr, "<3>cannot open %s addr 0x%02x: %s\n", bus, addr, strerror(errno)); return 1;
        }
    }
    while (!stop) {
        double t = 21.5, rh = 45.0; int rc = 0;
        if (!fake) rc = read_sht3x(fd, &t, &rh);
        if (rc) fprintf(stderr, "<4>read failed: %s\n", strerror(-rc));
        else {
            printf("<6>temperature=%.2fC humidity=%.2f%%\n", t, rh); fflush(stdout);   /* <6> = journald priority */
            if (csv) { FILE *f = fopen(csv, "a"); if (f) { fprintf(f, "%ld,%.2f,%.2f\n", (long)time(NULL), t, rh); fclose(f); } }
        }
        if (once) break;
        sleep((unsigned)period);
    }
    if (fd >= 0) close(fd);
    return 0;
}
```
Build and test: `cmake -B build && cmake --build build && ./build/sht3x-logd --once --fake`. Then, on the Pi, test without `--fake` (check the wiring with `i2cdetect -y 1` first; you should see `44`).

**Before packaging:** tag a release and make an upstream tarball: `git archive --prefix=sht3x-logd-0.1.0/ -o ../sht3x-logd_0.1.0.orig.tar.gz v0.1.0`.

## 2. The `debian/` directory (about 1 h)
Write it by hand using [lesson 2.3](../lessons/w02/03-anatomy-of-debian-dir.md):
- `control`: `Build-Depends: debhelper-compat (= 13), cmake`, `Depends: ${shlibs:Depends}, ${misc:Depends}`
- `rules`: `dh $@`
- `changelog`: `sht3x-logd (0.1.0-1~ppa1) noble; urgency=medium`
- `copyright`: DEP-5, MIT
- `source/format`: `3.0 (quilt)`
- `sht3x-logd.service`: the hardened unit from [lesson 2.5](../lessons/w02/05-policy-libraries-systemd.md), with `ExecStart=/usr/bin/sht3x-logd --csv /var/lib/sht3x-logd/readings.csv`
- `tests/control` + `tests/smoke` (below)
- `watch` (optional): point it at your GitHub releases

`debian/tests/control`:
```text
Tests: smoke
Restrictions: superficial
```
`debian/tests/smoke`:
```sh
#!/bin/sh
set -e
sht3x-logd --version
sht3x-logd --once --fake | grep -q temperature=
```

## 3. Build, lint, test (about 1.5 h)
```bash
dpkg-buildpackage -us -uc                        # quick local build
lintian -EvIL +pedantic --profile ubuntu ../sht3x-logd_*.changes
sbuild -d noble && sbuild -d noble --arch=arm64  # clean builds
autopkgtest ../sht3x-logd_0.1.0-1~ppa1_amd64.changes -- schroot noble-amd64
```
Fix every lintian error and warning. Typical first-timers: `no-manual-page` (ship the `.1`), `initial-upload-closes-no-bugs` (fine to override for a PPA), `debian-watch-file-is-missing` (info only).

## 4. Publish (about 45 min)
1. Create a GPG key, upload it to keyserver.ubuntu.com, and import it into your Launchpad profile ([lesson 2.4](../lessons/w02/04-building-like-canonical.md)).
2. Create the PPA `sensors`. In its settings, **enable arm64**.
3. `debuild -S -sa -k<KEYID>` then `dput ppa:<you>/sensors ../sht3x-logd_0.1.0-1~ppa1_source.changes`.
4. Wait for the build emails, then on the Pi:
```bash
sudo add-apt-repository ppa:<you>/sensors
sudo apt install sht3x-logd
systemctl status sht3x-logd; journalctl -u sht3x-logd -f
systemd-analyze security sht3x-logd
```

## 5. Upgrade path (about 30 min)
Change the default period, bump the upstream version to 0.1.1, and make a new orig tarball. Add a changelog entry `0.1.1-1~ppa1` and upload. On the Pi, `sudo apt upgrade`, then check that the service restarted and the CSV kept its old data (StateDirectory).

## Stretch goals
- Split out `libsht3x1` + `libsht3x-dev` with a symbols file ([lesson 2.5](../lessons/w02/05-policy-libraries-systemd.md)).
- Add a **debconf** question for the I2C bus.
- GitHub Actions CI: build the package in a Debian/Ubuntu container and run lintian on every push.
- Make the build reproducible: build twice and compare with `diffoscope`.

## Interview story to prepare
"I packaged my own sensor daemon: a source package built cleanly with sbuild for amd64 and arm64, lintian-clean, an autopkgtest, a hardened systemd unit, published via Launchpad PPA and installed on a Pi. Here's how versioning works so the official package wins later, and here's how the upgrade path preserves state."

## Done when
- [ ] Milestones 1–7 checked, and links (PPA page, repo) saved in `me/journal/`
- [ ] `/log P01 done <time> confidence <n>`
