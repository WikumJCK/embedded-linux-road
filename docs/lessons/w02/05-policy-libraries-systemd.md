# 2.5 Policy and good citizenship: libraries, multiarch, systemd

!!! abstract "In one picture"
    A good package plays nicely with 60,000 others. **Libraries** must allow old and new programs to coexist (SONAMEs, symbols). **Multiarch** lets arm64 and armhf libraries sit side by side. **Services** integrate with systemd the standard way. Debian Policy is the rulebook.

**Time:** 40 min · **Track:** D · **Priority:** P1 · **Prereqs:** [2.3](03-anatomy-of-debian-dir.md), [2.4](04-building-like-canonical.md)

## 1. The idea in one breath
<p class="analogy">A shared library is a shared toolbox used by hundreds of programs. If you change a tool's shape, every program built for the old shape breaks. So the toolbox carries a version label (the SONAME), and when the shape changes you put out a new toolbox <i>next to</i> the old one, never in place of it.</p>

## 2. Libraries: SONAME and the package split
```text
libsht3x.so.1.2.0     the real file
libsht3x.so.1  ──►    SONAME symlink (what programs load at runtime)
libsht3x.so    ──►    dev symlink (what the linker uses at build time: -lsht3x)
```
| Package | Contains |
|---|---|
| `libsht3x1` (named after the SONAME!) | `/usr/lib/aarch64-linux-gnu/libsht3x.so.1*` |
| `libsht3x-dev` | headers, the `libsht3x.so` symlink, `.pc` file, static lib (optional) |
| `sht3x-tools` | programs that use the library |

**When the ABI breaks** (removing a function, changing a struct layout), the SONAME becomes `.so.2` and the package becomes `libsht3x2`. Both can be installed together while dependants are rebuilt. In Debian/Ubuntu this rebuild wave is called a **transition**.

**Symbols files** (`debian/libsht3x1.symbols`, generated with `dpkg-gensymbols`) record which version introduced each exported symbol. Then a program that only uses old functions gets a *looser* dependency (`libsht3x1 (>= 1.0)`) than one using new functions (`>= 1.2`). `dh_makeshlibs` and `dh_shlibdeps` use this to fill `${shlibs:Depends}`.

```bash
readelf -d /usr/lib/*/libssl.so.3 | grep SONAME
objdump -T /usr/lib/*/libssl.so.3 | head      # exported dynamic symbols
ldd /usr/bin/openssl                          # what a binary loads
```

## 3. Multiarch
Debian/Ubuntu put libraries in **triplet** directories so several architectures can coexist:
`/usr/lib/aarch64-linux-gnu/`, `/usr/lib/arm-linux-gnueabihf/`, `/usr/lib/x86_64-linux-gnu/`.
```bash
sudo dpkg --add-architecture armhf && sudo apt update
sudo apt install libc6:armhf          # run 32-bit Arm binaries on an arm64 board
```
Control-file hints: `Multi-Arch: same` (a library that can be co-installed for several architectures; its files must be identical or in arch paths), `Multi-Arch: foreign` (a tool that satisfies dependencies from any architecture, e.g. `make`). This is how cross-building in Debian works: `apt install libfoo-dev:arm64` on an amd64 host.

## 4. Services: systemd integration
Put the unit at `debian/<pkg>.service`. `dh_installsystemd` installs it to `/usr/lib/systemd/system/` and adds postinst/prerm snippets that:
- **enable** it on install (unless you set `--no-enable`),
- **start/restart** it on install/upgrade (`--no-start`, `--restart-after-upgrade` control this),
- stop it on removal, and remove the enablement links on purge.

A well-behaved embedded daemon unit:
```ini
[Unit]
Description=SHT3x temperature/humidity logger
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/usr/bin/sht3x-logd --bus /dev/i2c-1
DynamicUser=yes
SupplementaryGroups=i2c
StateDirectory=sht3x-logd
Restart=on-failure
# hardening (week 7 explains each one)
ProtectSystem=strict
ProtectHome=yes
NoNewPrivileges=yes
PrivateTmp=yes
DeviceAllow=/dev/i2c-1 rw

[Install]
WantedBy=multi-user.target
```
`systemd-analyze security sht3x-logd` scores the hardening.

**System users**, if you need a fixed one: ship `debian/<pkg>.sysusers` (handled by `dh_installsysusers`) rather than calling `adduser` by hand in postinst. Config defaults go in `/etc/<pkg>/` (as conffiles) or, better, `/usr/lib/<pkg>/defaults` with an overridable `/etc` drop-in.

## 5. Debian Policy highlights (what reviewers check)
- Files go in FHS locations: binaries `/usr/bin`, never `/usr/local`; data `/usr/share/<pkg>`; state `/var/lib/<pkg>`.
- `/etc` files are conffiles: dpkg preserves user edits.
- Every package has `copyright` and `changelog` in `/usr/share/doc/<pkg>/`.
- Binaries are built with hardening flags (`dpkg-buildflags`: PIE, stack protector, `_FORTIFY_SOURCE`, RELRO). debhelper applies them automatically if your build system honours `CFLAGS`/`LDFLAGS`.
- Maintainer scripts are idempotent and don't prompt (use debconf for questions).
- Programs have man pages (lintian notices).

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| SONAME | the ABI version label embedded in a shared library |
| ABI vs API | binary compatibility (struct layout, symbols) vs source compatibility (headers) |
| Transition | rebuilding all dependants after a SONAME bump |
| Symbols file | per-symbol minimum-version map for precise dependencies |
| Multiarch triplet | e.g. `aarch64-linux-gnu`: an architecture-specific library path |
| `Multi-Arch: same / foreign` | co-installable library / satisfies deps for any arch |
| Hardening flags | compiler/linker flags that make exploits harder |

## 7. Do it :material-delete-alert: DISPOSABLE-VM
1. Split your P01 project into a small library (`libsht3x`: CRC + measurement decode) and the daemon. Package it as `libsht3x1`, `libsht3x-dev` and `sht3x-logd`, with a symbols file.
2. Remove a function from the library, rebuild, and run `dpkg-gensymbols` again. Watch it complain. Bump the SONAME correctly.
3. Add the hardened unit above and run `systemd-analyze security`.
4. On the Pi: `dpkg --add-architecture armhf`, install an armhf binary and run it on arm64.

## 8. In real embedded products
- Vendor BSP libraries (e.g. camera/ISP or GPU userspace libraries) are often shipped without proper SONAME discipline. Repackaging them cleanly for Ubuntu is real enablement work.
- Hardened systemd units are a cheap, high-value security win on IoT devices, and a great talking point with Canonical customers.

## 9. Common mistakes
- Naming the library package after the project (`sht3x`) instead of the SONAME (`libsht3x1`).
- Shipping `.so` symlinks in the runtime package (they belong in `-dev`).
- Bumping the SONAME without a transition plan, or *not* bumping it after an ABI break (silent crashes).
- Hard-coding `/usr/lib/` instead of the multiarch path (`$(DEB_HOST_MULTIARCH)` in `debian/rules`).

## 10. Interview questions
- 🟡 Why are runtime library packages named after the SONAME?
??? success "Model answer"
    So that incompatible ABI versions can be installed side by side. When the SONAME changes (`.so.1` → `.so.2`), a new package (`libfoo2`) is created. Already-installed programs keep depending on `libfoo1` and keep working, while dependants are rebuilt against `libfoo2` (a transition). If the package name stayed the same, upgrading the library would replace `.so.1` and break every program not yet rebuilt.
- 🟡 What does `dh_installsystemd` do for you?
- 🔴 A customer's proprietary library breaks ABI in a "minor" update and devices crash after upgrade. How do you detect and prevent this?
??? success "Model answer"
    Detect: compare ABIs between versions with `abi-compliance-checker`/`libabigail` (`abidiff`), and keep a symbols file so `dpkg-gensymbols` fails the build when symbols disappear. Run autopkgtests of reverse dependencies. Prevent: enforce SONAME bumps on ABI breaks, use symbol versioning (linker version scripts), hide internals (`-fvisibility=hidden`), keep opaque structs, and gate releases in CI on an ABI diff. Roll out through a staged/phased update with rollback.

## 11. Going deeper
- [Debian Policy](https://www.debian.org/doc/debian-policy/) (ch. 8: shared libraries; ch. 9: the operating system; ch. 10: files) · [Debian Multiarch](https://wiki.debian.org/Multiarch/HOWTO) · `man dh_installsystemd`, `man dpkg-gensymbols`, `man systemd.exec`

## 12. Revision notes
- Library package name = SONAME; `-dev` has headers + `.so` link; ABI break means a new SONAME, a new package and a transition.
- Symbols files give precise, minimal dependencies.
- Multiarch: triplet paths; `Multi-Arch: same/foreign`.
- `dh_installsystemd` enables/starts/stops services; harden units.
- Policy: FHS paths, conffiles, hardening flags, idempotent scripts.

## 13. Knowledge check
- [ ] Explain in 3 sentences why SONAMEs exist.
- [ ] Your P01 package has a hardened unit with a `systemd-analyze security` score below 5.
- [ ] Run an armhf binary on your arm64 Pi via multiarch.
