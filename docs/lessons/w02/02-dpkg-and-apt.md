# 2.2 dpkg and APT internals

!!! abstract "In one picture"
    **dpkg** installs one `.deb` file it's given: unpack, run scripts, record everything. **APT** is the planner on top: it finds packages in signed repositories, solves dependencies, downloads and verifies, then calls dpkg.

**Time:** 45 min · **Track:** D · **Priority:** P0 · **Prereqs:** [2.1](01-ubuntu-vs-yocto.md)

## 1. The idea in one breath
<p class="analogy">dpkg is the fitter: hand it a box and it fits the part, following the instruction sheet and writing it in the inventory. APT is the purchasing department: it knows the trusted suppliers, checks each delivery's seal and fingerprint, and works out which other parts must be ordered first.</p>

## 2. Interactive: step through an install
<iframe src="../../../illustrations/D-ubuntu/apt-install.html" class="illus" loading="lazy" title="Inside apt install"></iframe>

[Open full screen](../../illustrations/D-ubuntu/apt-install.html){ .md-button } [Open as Artifact](https://claude.ai/artifact/D1sWj8PCejkCwGwQbqGuyF){ .md-button }

**Do this now:** step through it once in *Simple* mode, then switch on **Tamper with the .deb** and replay. Then read the *Real detail* version of steps 2, 5 and 8.

## 3. The problem it solves
Installing software by copying files works once. It fails at scale: who owns `/usr/lib/libfoo.so.1`? What else breaks if I remove it? Was this file modified in transit? How do I upgrade 2,000 packages consistently, and survive a power cut halfway through? Package management answers all of these.

## 4. Architecture: what's inside a .deb
```text
sht3x-logd_0.1.0-1_arm64.deb   (an 'ar' archive)
├── debian-binary              "2.0"
├── control.tar.zst            metadata + scripts
│   ├── control                Package, Version, Architecture, Depends, Description...
│   ├── md5sums                hash of every installed file
│   ├── conffiles              files under /etc that dpkg must preserve on upgrade
│   ├── preinst postinst prerm postrm   maintainer scripts (optional)
│   ├── triggers               trigger interests/activations (optional)
│   └── shlibs / symbols       for library packages
└── data.tar.zst               the files, as they'll appear under /
    ├── usr/bin/sht3x-logd
    ├── usr/lib/systemd/system/sht3x-logd.service
    └── usr/share/doc/sht3x-logd/{copyright,changelog.Debian.gz}
```
(Ubuntu switched to **zstd** compression in 21.10; Debian uses xz.)

## 5. Step by step: maintainer scripts and the order they run
dpkg calls the scripts with arguments that say *why* they're running:

| Action | Sequence |
|---|---|
| Fresh install | `new-preinst install` → unpack → `new-postinst configure` |
| Upgrade 1.0 → 1.1 | `old-prerm upgrade 1.1` → `new-preinst upgrade 1.0` → unpack new files → `old-postrm upgrade 1.1` → remove files gone in 1.1 → `new-postinst configure 1.0` |
| Remove | `prerm remove` → delete files (not conffiles) → `postrm remove` |
| Purge | (remove) + delete conffiles → `postrm purge` |

If a script fails, dpkg stops and leaves a recorded state. The package states are `not-installed`, `config-files`, `half-installed`, `unpacked`, `half-configured`, `triggers-awaited`, `triggers-pending` and `installed`. The repair command is **`dpkg --configure -a`**, and if dependencies are missing too, **`apt -f install`**.

**Dependency fields (control file):**

| Field | Meaning |
|---|---|
| `Depends` | must be installed and **configured** before this is configured |
| `Pre-Depends` | must be configured before this is even **unpacked** (rare; e.g. for preinst needs) |
| `Recommends` | installed by default by APT; skip with `--no-install-recommends` |
| `Suggests` | only mentioned |
| `Breaks` | the other package (version range) stops working if this is installed |
| `Conflicts` | can't be unpacked at the same time at all |
| `Replaces` | allowed to overwrite the other package's files |
| `Provides` | offers a virtual package (e.g. `mail-transport-agent`) |

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| Binary package | a `.deb` you install |
| Source package | what packages are built from: `.dsc` + tarballs (lesson 2.3) |
| Conffile | a config file under `/etc` that dpkg protects from being overwritten on upgrade |
| Trigger | deferred, shared post-install work (man-db, ldconfig) |
| Pin priority | APT's preference for versions from a given source |
| Candidate | the version APT would install now |
| deb822 | the new key-value format for APT sources (`.sources` files) |
| `Signed-By` | the exact key allowed to sign one source (no more global trust) |

## 7. Picture it: useful commands
```bash
# --- dpkg: one package, local view ---
dpkg -l | head                      # ii = installed OK, rc = removed, configs remain
dpkg -L openssh-server | head       # files it owns
dpkg -S /usr/sbin/sshd              # which package owns this file?
dpkg -s openssh-server              # its status + control fields
dpkg --verify openssh-server        # files changed since install (md5)
ls /var/lib/dpkg/info/openssh-server.*   # its scripts, file list and md5sums

# --- inspect a .deb without installing ---
apt download hello && ar t hello_*.deb
dpkg-deb -I hello_*.deb             # control info
dpkg-deb -c hello_*.deb             # file list

# --- APT: the planner ---
apt policy hello                    # candidate + pins per source
apt-cache depends hello; apt-cache rdepends libc6 | head
apt install --simulate nginx        # see the plan without doing it
apt-mark showauto | head            # auto-installed dependencies
less /var/log/apt/history.log /var/log/dpkg.log
```

## 8. In real embedded products
- **Read-only rootfs and A/B images** (common in embedded) don't run apt on the device. Instead, you build images *from* packages (Ubuntu's `ubuntu-image`, Debian's `debos`/`mmdebstrap`), then update whole images or snaps. Packages remain the building blocks.
- **Power loss during `apt upgrade`** on a field device can leave packages `half-configured`. This is one reason Ubuntu Core uses transactional snaps instead (week 4).
- **Your own PPA or archive** (project P01) is how a company distributes its software to Ubuntu devices with dependencies and signatures handled.

## 9. Do it :material-delete-alert: DISPOSABLE-VM ([Lab 02](../../labs/lab02-debian-packages.md))
Lab 02 walks you through dissecting a real package, writing a broken postinst, and recovering a half-configured system.

## 10. When it breaks
| Symptom | Meaning | Fix |
|---|---|---|
| `NO_PUBKEY ABCD...` | source not signed by a known key | add the right key and `Signed-By` |
| `Hash Sum mismatch` | download didn't match the index | `apt clean`, retry, check proxy/mirror |
| `dpkg was interrupted, you must manually run 'sudo dpkg --configure -a'` | a previous run died mid-way | run it |
| `trying to overwrite '/usr/bin/x', which is also in package y` | file clash | needs `Replaces`/`Breaks` in packaging; `dpkg -i --force-overwrite` only as a last resort |
| `unmet dependencies` / held broken packages | the solver can't satisfy the constraints | `apt policy`, look for pins or mixed releases/PPAs |

## 11. Common mistakes
- Mixing releases (adding a newer Ubuntu's sources) causes "FrankenDebian" dependency hell.
- Using `apt-key add` (deprecated, globally trusts the key). Use a keyring file + `Signed-By`.
- Editing files a package owns in `/usr` (they get overwritten on upgrade). Use `/etc`, drop-in directories, or `dpkg-divert`.
- Postinst scripts that aren't idempotent (they fail when run twice).

## 12. Interview questions
- 🟢 What's inside a `.deb`?
- 🟡 How does APT know a package hasn't been tampered with, given that `.deb` files aren't signed?
??? success "Model answer"
    Through a hash chain anchored in a signature. The repository's `InRelease` file is GPG-signed by the archive key, and APT verifies it with the keyring named in `Signed-By`. `InRelease` lists the SHA256 of each `Packages` index; each `Packages` stanza lists the SHA256 of its `.deb`. APT checks every hash on download, so any modification fails with a hash mismatch before dpkg runs. `Valid-Until` limits replay of stale indexes.
- 🟡 Difference between `Depends`, `Pre-Depends`, `Breaks` and `Conflicts`?
- 🔴 An upgrade fails in `postinst` on 10,000 field devices. What state are they in, and how would you design packages to avoid this?
??? success "Model answer"
    They're `half-configured`. The files are unpacked, but configuration didn't finish, and apt will refuse further work until `dpkg --configure -a` succeeds. Prevention: make maintainer scripts minimal, idempotent and failure-tolerant (`set -e`, but don't fail on optional steps such as restarting a service that's absent); test upgrade paths from every supported version with autopkgtest/piuparts; stage the rollout (phased updates); and on devices, prefer image-based or transactional updates (A/B, snaps) so a failure means rollback, not a half-configured system.

## 13. Going deeper
- `man dpkg`, `man apt_preferences`, `man sources.list`, `man deb-control`, `man deb-triggers`
- [Debian Policy ch. 6: maintainer scripts](https://www.debian.org/doc/debian-policy/ch-maintainerscripts.html) (with the flowcharts)
- [Debian Wiki: SecureApt](https://wiki.debian.org/SecureApt)

## 14. Revision notes
- `.deb` = ar(debian-binary, control.tar, data.tar).
- dpkg = install one package + state machine + file database; APT = sources, signatures, solver, download.
- Trust chain: key → InRelease → Packages → .deb (hashes).
- Maintainer scripts run with arguments that say why; failures leave recorded states; `dpkg --configure -a` repairs.
- Use deb822 sources with `Signed-By`; never `apt-key`.

## 15. Knowledge check
- [ ] Explain the trust chain in 3 sentences without notes.
- [ ] From memory: the script sequence for an upgrade.
- [ ] Complete Lab 02.
