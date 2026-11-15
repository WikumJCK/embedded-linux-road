# 2.4 Building like Canonical: sbuild, lintian, autopkgtest, PPAs

!!! abstract "In one picture"
    "It builds on my laptop" proves nothing. Canonical and Debian build every package in a **clean, minimal chroot** with only the declared dependencies, lint it, test the *installed* package, and only then publish it, signed, through Launchpad.

**Time:** 45 min · **Track:** D · **Priority:** P0 · **Prereqs:** [2.3](03-anatomy-of-debian-dir.md)

## 1. The idea in one breath
<p class="analogy">A recipe that only works in your kitchen (with your spices already in the cupboard) isn't a recipe. A clean build is cooking it in an <b>empty, freshly cleaned kitchen</b> with only the ingredients on the list. If it works there, it works everywhere.</p>

## 2. Why it exists
Your machine has hundreds of extra packages installed. Build there and your package may silently depend on things it never declared, which breaks for everyone else. Clean builds also make builds **reproducible** (same source → same binary), which is a supply-chain security requirement (week 7).

## 3. The pipeline
```mermaid
flowchart LR
  A[debian/ + source] --> B["Source package<br/>dpkg-buildpackage -S"]
  B --> C["Clean build<br/>sbuild (chroot)"]
  C --> D["Lint<br/>lintian"]
  D --> E["Test installed pkg<br/>autopkgtest"]
  E --> F["Sign + upload<br/>debsign · dput"]
  F --> G["Launchpad builds<br/>amd64 · arm64 · armhf · riscv64…"]
  G --> H["PPA / -proposed"]
  H --> I["users: apt install"]
```

## 4. Step by step

**a) Tools (WSL/Ubuntu)**
```bash
sudo apt install devscripts debhelper dh-make lintian sbuild ubuntu-dev-tools \
                 autopkgtest quilt git-buildpackage dput
```

**b) Clean build with sbuild**
```bash
mk-sbuild noble                         # one-time: creates a schroot named noble-amd64
mk-sbuild --arch=arm64 noble            # arm64 chroot via qemu-user-static (slower, but tests arm64!)
sbuild -d noble                         # build the package in the current dir in the clean chroot
sbuild -d noble --arch=arm64            # cross-arch native build under emulation
```
`mk-sbuild` will ask you to log out and back in once (group membership). sbuild installs *only* `Build-Essential` + your `Build-Depends`, builds, and throws the environment away.

**c) lintian: the package policy checker**
```bash
lintian -EvIL +pedantic --profile ubuntu ../sht3x-logd_0.1.0-1_amd64.changes
```
Tags have severities: **E** error, **W** warning, **I** info, **P** pedantic. `lintian-explain-tags <tag>` explains each one. Aim for zero E/W on your own packages. Overrides (`debian/<pkg>.lintian-overrides`) are only for justified false positives.

**d) autopkgtest: test the installed package**
`debian/tests/control`:
```text
Tests: smoke
Depends: @
Restrictions: needs-root, isolation-container
```
`debian/tests/smoke`:
```bash
#!/bin/sh
set -e
sht3x-logd --version
systemctl is-enabled sht3x-logd
```
Run it: `autopkgtest ../sht3x-logd_*.changes -- schroot noble-amd64` (reuses your sbuild chroot), or `-- null` for a quick check on your own machine. For full isolation, build a container image once with `autopkgtest-build-lxd ubuntu:noble` and use `-- lxd autopkgtest/ubuntu/noble/amd64`. **Ubuntu runs autopkgtests of a package *and of everything that depends on it* before migrating it from `-proposed`.** That's how regressions are caught.

**e) Versioning: the rules that bite**

| Version | Meaning |
|---|---|
| `1.2-3` | upstream 1.2, Debian revision 3 |
| `1.2-3ubuntu1` | Ubuntu's first change on top of Debian's `1.2-3` |
| `1.2-3build1` | Ubuntu no-change rebuild |
| `1.2-3ubuntu0.1` | a typical SRU/security update to a released Ubuntu |
| `1.2-3~ppa1` | PPA build that sorts **below** `1.2-3`, so the official package wins when it arrives |
| `1.2~rc1-1` | `~` sorts before everything: `1.2~rc1 < 1.2` |
| `1:0.9-1` | epoch `1:` beats any version without one (use **very** rarely; it's forever) |

Check comparisons with `dpkg --compare-versions 1.2~rc1 lt 1.2 && echo yes`.

**f) GPG + Launchpad PPA**
```bash
gpg --full-generate-key                          # RSA 4096 or ed25519 (use your Launchpad email)
gpg --keyserver keyserver.ubuntu.com --send-keys <KEYID>
# Launchpad → your profile → OpenPGP keys → import the fingerprint, confirm the email
# Launchpad → "Create a new PPA" (e.g. ppa:<you>/sensors)
debuild -S -sa -k<KEYID>                         # build SOURCE package only; -sa = include orig tarball
dput ppa:<you>/sensors ../sht3x-logd_0.1.0-1~ppa1_source.changes
```
**Launchpad only accepts source uploads** and builds the binaries itself, for every architecture you enable in the PPA settings (enable arm64!). You get an email on accept or reject, then build logs on the PPA page.

## 5. Words you'll hear
| Term | Plain meaning |
|---|---|
| sbuild / schroot | Debian's clean-build tool / the chroot manager it uses |
| `mk-sbuild` | Ubuntu helper that creates sbuild chroots |
| lintian | static checker for packaging bugs and policy violations |
| autopkgtest (DEP-8) | tests that run against the *installed* package |
| proposed-migration (britney) | the gatekeeper that moves packages from `-proposed` to release when tests pass |
| PPA | Personal Package Archive on Launchpad |
| dput / debsign | upload / sign uploads |
| reproducible build | identical source and environment produce byte-identical output |

## 6. In real embedded products
- **Partner enablement:** when Canonical enables a new board, kernel and userspace pieces often go into a **project PPA** first (built for arm64 by Launchpad), then into the archive or a dedicated image.
- **Your CI:** build in sbuild (or `debuild` in a clean Docker image), run lintian + autopkgtest, push to a PPA or private archive (aptly/reprepro). This is the Ubuntu equivalent of your Yocto autobuilder.
- **Cross-compiling:** Debian supports `sbuild --host=arm64` cross builds, but native/emulated arm64 builds (like Launchpad's real arm64 builders) are more reliable. Compare this with Yocto, where *everything* is cross-compiled.

## 7. Do it :material-delete-alert: DISPOSABLE-VM (WSL) → then real PPA
1. Install the tools; `mk-sbuild noble`.
2. Build `hello` (from 2.3) with `sbuild`, lint it, run `autopkgtest -- null` if it has tests.
3. Continue **[P01](../../projects/index.md#p01)**: get your daemon lintian-clean in sbuild, for amd64 *and* arm64.
4. Create your Launchpad account + GPG key + PPA, and upload `~ppa1`. Install it on the Pi from the PPA (`sudo add-apt-repository ppa:<you>/sensors`).

## 8. When it breaks
| Symptom | Cause | Fix |
|---|---|---|
| sbuild: `Package X not found` / compile error about a missing header | undeclared Build-Depends | add it to `debian/control` |
| Launchpad rejects: "Signer has no upload rights" / unknown key | key not registered on your Launchpad profile | import the fingerprint, confirm the email |
| Rejected: "orig.tar.gz already exists with different contents" | you re-generated the orig tarball | reuse the exact same orig, and bump only the Debian revision |
| PPA build "Failed to build" only on arm64 | arch-specific bug (char signedness, alignment, endianness assumptions) | read the build log; `sbuild --arch=arm64` locally |
| lintian `E: ... no-copyright-file` / `bad-distribution-in-changes-file` | missing file / wrong suite in changelog | fix the file / use `noble` not `UNRELEASED` |

## 9. Common mistakes
- Uploading binary packages to a PPA (Launchpad wants `_source.changes`).
- Leaving `UNRELEASED` as the distribution in `debian/changelog`.
- Version numbers that will **outrank** the future official package (forgetting `~ppa`).
- Ignoring lintian warnings that are real bugs (e.g. `binary-without-manpage` is minor, but `missing-dependency-on-libc` is not).

## 10. Interview questions
- 🟡 Why build packages in a clean chroot?
- 🟡 Your package builds fine on amd64 but fails on arm64 in Launchpad. Typical causes?
??? success "Model answer"
    `char` is unsigned by default on arm64 (signed on x86), so code comparing `char` to -1/EOF breaks. Unaligned accesses and type-punning (UB that x86 tolerates). Assuming `long`/pointer sizes, or using x86-only intrinsics/assembly (SSE) without fallbacks. Memory-ordering bugs hidden by x86's stronger model. Build-system detection of the host vs the build arch. Different default compiler flags or missing optional dependencies on that arch. Reproduce with `sbuild --arch=arm64` (qemu) or on a real arm64 board, and read the log.
- 🟡 What version would you give a PPA package so it's replaced when the official update lands?
- 🔴 What is autopkgtest and how does Ubuntu use it to block regressions?
??? success "Model answer"
    autopkgtest (DEP-8) runs tests declared in `debian/tests/control` against the installed binary packages in a testbed (container, VM, schroot). When a package is uploaded to `-proposed`, Ubuntu's infrastructure runs its tests and the tests of all packages that depend on it, on every architecture. The proposed-migration tool (britney) only lets the package migrate to the release pocket if there are no regressions (tests passing before and failing now), no uninstallability, and the builds succeeded. That is how a library change that breaks a reverse dependency gets caught before users see it.

## 11. Going deeper
- [Launchpad PPA help](https://help.launchpad.net/Packaging/PPA) · [Ubuntu Packaging Guide: build and upload](https://canonical-ubuntu-packaging-guide.readthedocs-hosted.com/) · [autopkgtest docs](https://salsa.debian.org/ci-team/autopkgtest/-/blob/master/doc/README.package-tests.rst) · [reproducible-builds.org](https://reproducible-builds.org/)

## 12. Revision notes
- Clean build (sbuild) → lint (lintian) → test installed (autopkgtest) → sign + upload source (dput) → Launchpad builds all arches.
- Versions: `ubuntuN`, `buildN`, `~ppaN`, `~` sorts lowest, epochs are forever.
- PPAs accept source only; enable arm64.
- `-proposed` + autopkgtest of reverse-dependencies = Ubuntu's regression gate.

## 13. Knowledge check
- [ ] Explain in 3 sentences what happens between `dput` and `apt install`.
- [ ] Build your P01 daemon in sbuild for arm64.
- [ ] Your package is in your PPA and installs on the Pi.
