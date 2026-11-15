# 2.3 Anatomy of `debian/`

!!! abstract "In one picture"
    A **source package** is the upstream code plus a `debian/` folder: the recipe. If you know Yocto, `debian/` is your `.bb` recipe, `debian/patches/` is your `SRC_URI` patches, and `debian/rules` is your `do_compile` / `do_install`. One source package can produce several binary `.deb`s.

**Time:** 45 min · **Track:** D · **Priority:** P0 · **Prereqs:** [2.2](02-dpkg-and-apt.md)

## 1. The idea in one breath
<p class="analogy">Upstream gives you raw ingredients (a tarball). The <code>debian/</code> folder is the kitchen card pinned next to them: what it's called, what you need to cook it, how to cook it, which tweaks you made, who owns the recipe, and what changed in each version.</p>

## 2. Yocto ↔ Debian translation table
You already know half of this:

| Yocto (BitBake) | Debian source package |
|---|---|
| `foo_1.0.bb` | `debian/control` + `debian/rules` |
| `SRC_URI` (tarball) | `foo_1.0.orig.tar.gz` |
| `SRC_URI += "file://fix.patch"` | `debian/patches/fix.patch` + `debian/patches/series` |
| `DEPENDS` (build-time) | `Build-Depends:` in `debian/control` |
| `RDEPENDS:${PN}` | `Depends:` in each binary stanza |
| `PACKAGES`, `FILES:${PN}-dev` | multiple `Package:` stanzas + `debian/foo-dev.install` |
| `inherit cmake` | `dh` auto-detects CMake (`dh_auto_configure`) |
| `do_install:append()` | `override_dh_auto_install:` in `debian/rules` |
| `inherit systemd` + `SYSTEMD_SERVICE` | `debian/foo.service` + `dh_installsystemd` (automatic) |
| `LICENSE` / `LIC_FILES_CHKSUM` | `debian/copyright` (DEP-5 machine-readable) |
| `PR` bump | `debian/changelog` revision (`1.0-2`) |
| `bitbake foo` | `dpkg-buildpackage` / `sbuild` |

## 3. Architecture: the files
```text
sht3x-logd-0.1.0/
├── CMakeLists.txt, src/...        ← upstream code
└── debian/
    ├── changelog          version history, decides the package version  (REQUIRED)
    ├── control            source + binary package metadata              (REQUIRED)
    ├── copyright          licences, DEP-5 format                        (REQUIRED)
    ├── rules              executable Makefile that builds it            (REQUIRED)
    ├── source/format      "3.0 (quilt)" or "3.0 (native)"               (REQUIRED)
    ├── sht3x-logd.service systemd unit, installed by dh_installsystemd
    ├── sht3x-logd.install extra files → paths (if dh_auto_install isn't enough)
    ├── sht3x-logd.manpages / .docs / .examples
    ├── patches/series + *.patch     changes to upstream (quilt)
    ├── watch              how to find new upstream releases (uscan)
    ├── tests/control      autopkgtest definitions (lesson 2.4)
    └── gbp.conf           (optional) git-buildpackage settings
```

## 4. Each file, explained
**`debian/control`.** A source stanza, then one stanza per binary:
```text
Source: sht3x-logd
Section: utils
Priority: optional
Maintainer: Your Name <you@example.com>
Build-Depends: debhelper-compat (= 13), cmake, pkgconf, libsystemd-dev
Standards-Version: 4.7.0
Homepage: https://github.com/you/sht3x-logd
Rules-Requires-Root: no

Package: sht3x-logd
Architecture: any
Depends: ${shlibs:Depends}, ${misc:Depends}
Description: SHT3x temperature and humidity logger
 Small daemon that reads a Sensirion SHT3x sensor over I2C
 and logs readings to the systemd journal and a CSV file.
```
- `debhelper-compat (= 13)` selects debhelper behaviour (no separate `compat` file).
- `${shlibs:Depends}` is filled automatically by `dh_shlibdeps` from the libraries your binary links (e.g. `libc6 (>= 2.34)`). **Never hand-write library dependencies.**
- `Architecture: any` = compiled per architecture; `all` = arch-independent (scripts, data).

**`debian/changelog`.** It looks like documentation, but it *sets the version*:
```text
sht3x-logd (0.1.0-1) noble; urgency=medium

  * Initial release. (Closes: #nnnn)

 -- Your Name <you@example.com>  Mon, 23 Nov 2026 20:00:00 +0530
```
Edit it with `dch -i` / `dch -v 0.1.0-2`. Format: `[epoch:]upstream-debianrevision`.

**`debian/rules`.** The modern minimum is three lines:
```make
#!/usr/bin/make -f
%:
	dh $@
```
`dh` runs a standard sequence: `dh_auto_configure` → `dh_auto_build` → `dh_auto_test` → `dh_auto_install` → `dh_install` → `dh_installsystemd` → `dh_strip` (creates `-dbgsym` debug packages) → `dh_shlibdeps` → `dh_gencontrol` → `dh_builddeb`. Customise only what you must:
```make
override_dh_auto_configure:
	dh_auto_configure -- -DENABLE_CSV=ON
```
(Recipe lines in Makefiles must start with a **tab**.)

**`debian/copyright`.** DEP-5, machine-readable:
```text
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: sht3x-logd
Source: https://github.com/you/sht3x-logd

Files: *
Copyright: 2026 Your Name
License: MIT
 Permission is hereby granted, ...
```

**`debian/source/format`.**
- `3.0 (quilt)`: upstream tarball + `debian.tar.xz`, with patches managed by quilt. Use this for most packages.
- `3.0 (native)`: the software *is* the Debian package, with no separate upstream (versions like `1.4`, no `-1`).

## 5. Step by step: patches with quilt
```bash
export QUILT_PATCHES=debian/patches QUILT_REFRESH_ARGS="-p ab --no-timestamps --no-index"
quilt new fix-i2c-bus-path.patch     # start a patch
quilt edit src/main.c                # edit through quilt so it tracks the file
quilt refresh                        # write the diff into debian/patches/
quilt header -e                      # add DEP-3 header: Description, Author, Forwarded, Bug
quilt pop -a                         # unapply all before building the source package
```
**DEP-3 headers** say *why* the patch exists and whether it was sent upstream (`Forwarded: yes/no/not-needed`). Canonical engineers are expected to forward fixes upstream.

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| `.dsc` | the source package's description file (lists the tarballs + hashes; signed) |
| `.orig.tar.gz` | the pristine upstream tarball |
| `.debian.tar.xz` | the packaged `debian/` directory |
| `.changes` | the upload description (what you send to Launchpad/Debian) |
| debhelper / `dh` | the helper suite that automates standard build steps |
| substvar | a `${variable}` filled at build time, e.g. `${shlibs:Depends}` |
| DEP-3 / DEP-5 | standards for patch headers / copyright files |
| `-dbgsym` / `.ddeb` | automatically generated debug-symbol packages |

## 7. Picture it: a real source package
```bash
sudo sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources && sudo apt update
apt source hello          # downloads .dsc, .orig, .debian and unpacks it
cd hello-*/ && ls debian && cat debian/rules debian/control
ls ../hello_*             # the three source files
```

## 8. In real embedded products
- Your company's internal tools (calibration daemons, sensor services, the Mongoose dashboard) become **one source package with several binaries**: `foo` (daemon), `foo-tools` (CLI), `libfoo1` + `libfoo-dev` (if there's a library), `foo-doc`.
- **Vendor BSP pieces on Ubuntu:** e.g. firmware blobs, gstreamer plugins and user-space camera libraries for i.MX or TI parts get packaged as debs in a partner PPA. That's typical Canonical enablement work.

## 9. Do it :material-delete-alert: DISPOSABLE-VM (WSL)
1. `apt source hello`; build it with `dpkg-buildpackage -us -uc -b` (after `sudo apt build-dep hello`). Find the `.deb`.
2. Add a patch with quilt that changes the greeting. Bump the changelog with `dch -i`, rebuild, install and run `hello`.
3. Start **[P01](../../projects/index.md#p01)**: create `debian/` for your own C daemon (`dh_make --createorig -s` gives you a skeleton). Write it by hand where you can; it sticks better.

## 10. When it breaks
- `dpkg-source: error: aborting due to unexpected upstream changes`: you edited upstream files directly in a 3.0 (quilt) package. Turn the change into a patch (`dpkg-source --commit`).
- `dh_install: missing files`: an `.install` line points at a path that `make install` didn't create. Check `debian/tmp/`.
- `dpkg-shlibdeps: warning: ... not linked against libm`: harmless, but it means a needless link.
- Build works locally but fails in sbuild: you're missing a `Build-Depends` (your machine had it installed). That's why clean builds matter (lesson 2.4).

## 11. Common mistakes
- Hand-writing `Depends: libc6` instead of using `${shlibs:Depends}`.
- Forgetting `${misc:Depends}` (debhelper adds dependencies through it).
- Installing to `/usr/local` (that's for the local admin, never for packages).
- Spaces instead of a tab in `debian/rules`.
- Using 3.0 (native) for software with a real upstream.

## 12. Interview questions
- 🟢 What are the mandatory files in `debian/`?
- 🟡 How would you add a patch to an existing Ubuntu package and rebuild it?
??? success "Model answer"
    `apt source pkg` (with deb-src enabled) and `sudo apt build-dep pkg`. Then `quilt new my-fix.patch`, `quilt edit` the files, `quilt refresh`, and add DEP-3 headers. Add the patch to `debian/patches/series` (quilt does this). Bump the version with `dch`: for a local build, use a suffix that sorts *above* the archive version but below the next official one (e.g. `1.2-3ubuntu1+local1`); for a PPA, `~ppa1`. Build in a clean environment (`sbuild`), test, and forward the fix upstream (Debian bug / upstream project) and to Ubuntu via Launchpad.
- 🟡 How does `dh` know how to build a CMake project?
- 🔴 One source package, three binaries: how does `dh_install` decide which files go where?
??? success "Model answer"
    `dh_auto_install` installs into `debian/tmp` when there are multiple binaries, or directly into `debian/<pkg>` when there is exactly one. Then `dh_install` reads `debian/<pkg>.install` files (globs relative to `debian/tmp`) and moves the matching files into each package's staging dir `debian/<pkg>/`. `dh_missing` reports files that were installed but not claimed by any package; since compat 13 that is a build failure (`--fail-missing` is the default). Library conventions: `libfoo1` gets `usr/lib/*/libfoo.so.1*`, and `libfoo-dev` gets headers, the `.so` symlink and `.pc` files.

## 13. Going deeper
- [Ubuntu Packaging Guide](https://canonical-ubuntu-packaging-guide.readthedocs-hosted.com/) · [Guide for Debian Maintainers](https://www.debian.org/doc/manuals/debmake-doc/) · `man debhelper`, `man dh`, `man deb-src-control`
- `git-buildpackage` (gbp) and Ubuntu's `git-ubuntu` workflow: packaging in git branches.

## 14. Revision notes
- Five required files: control, changelog, copyright, rules, source/format.
- `rules` = `dh $@` + overrides; `dh` sequences debhelper tools.
- Changelog sets the version; use `dch`.
- Patches: quilt + DEP-3 headers + `series`.
- `${shlibs:Depends}` and `${misc:Depends}` are filled automatically.

## 15. Knowledge check
- [ ] Explain in 3 sentences how a Yocto recipe maps onto `debian/`.
- [ ] Write a minimal `debian/control` from memory.
- [ ] Add a quilt patch to `hello` and rebuild.
