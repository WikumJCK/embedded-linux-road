# 2.1 Ubuntu vs Yocto: two philosophies

!!! abstract "In one picture"
    **Yocto** is a factory that builds *your own* Linux distribution from source for one product. **Ubuntu** is a ready-made distribution, built once by Canonical and installed as binary packages on millions of machines. Same kernel, same open-source projects, completely different way of working.

**Time:** 30 min · **Track:** D · **Priority:** P0 (this is how Canonical will judge your Yocto background) · **Prereqs:** week 1

## 1. The idea in one breath
<p class="analogy">Yocto is like running your own bakery: you pick every ingredient and recipe, bake exactly the bread your shop needs, and you're responsible for every loaf forever. Ubuntu is a huge, trusted supermarket chain: the bread is already baked, tested and labelled, and a recall reaches every shelf within hours. You pick what goes in your basket.</p>

## 2. Why both exist
| Need | Yocto shines | Ubuntu shines |
|---|---|---|
| Tiny image (flash < 64 MB) | ✅ build only what you need | ❌ too large (Ubuntu Core is ~ hundreds of MB) |
| Unusual SoC with a vendor BSP | ✅ vendor layers (meta-imx, meta-ti) | 🟡 needs enablement, which is **Canonical's job** |
| 10+ years of security updates without a big team | ❌ you maintain every CVE fix | ✅ Canonical does it (LTS + Pro) |
| Developer convenience (`apt install`, same as their laptop) | ❌ | ✅ |
| Full control and reproducibility of every bit | ✅ | 🟡 you control the image composition, not each package's build |
| Certification (FIPS, CIS hardening, Secure Boot keys) | 🟡 DIY | ✅ provided |
| Fleet updates with rollback | 🟡 add Mender/RAUC/SWUpdate | ✅ Ubuntu Core snaps (week 4) |

**The Canonical pitch to a customer like your employer:** "Stop maintaining your own distro. Use Ubuntu (or Ubuntu Core) on your i.MX95, and get security fixes for 10+ years." Your Yocto experience is valuable precisely because you understand what the customer is giving up and gaining.

## 3. Architecture side by side
```mermaid
flowchart LR
  subgraph Y["Yocto: build-from-source, per product"]
    direction TB
    Y1[Layers: poky, meta-oe,<br/>meta-imx, meta-yourproduct] --> Y2[BitBake builds<br/>toolchain + every package]
    Y2 --> Y3[Packages ipk/rpm/deb<br/>in your build dir] --> Y4[One image file<br/>.wic for one machine]
  end
  subgraph U["Ubuntu: binary distro, shared by millions"]
    direction TB
    U1[Debian + Ubuntu source packages] --> U2[Launchpad builds each package<br/>once per architecture]
    U2 --> U3[The Ubuntu archive<br/>signed, mirrored worldwide] --> U4[apt install on any machine<br/>or ubuntu-image builds an image]
  end
```

## 4. How Ubuntu is put together
- **Debian underneath.** Ubuntu starts each cycle by importing packages from Debian *unstable*, then adds Ubuntu changes (version suffix `ubuntuN`). Most of the archive is Debian's work.
- **Release cadence.** A release every 6 months (April `.04`, October `.10`). Every second April is an **LTS**: 5 years of standard support, extended to 10+ years with **Ubuntu Pro** (ESM).
- **The archive.** Organised as:
  - **Components:** `main` (Canonical-supported), `restricted` (proprietary drivers), `universe` (community), `multiverse` (non-free).
  - **Pockets:** `noble` (release), `noble-updates`, `noble-security`, `noble-proposed` (testing), `noble-backports`.
- **Kernels.** Each LTS ships a GA kernel; **HWE** kernels from later releases arrive in LTS point releases for newer hardware. Some boards get specific kernel flavours (e.g. `linux-raspi`).
- **Images.** Server, Desktop, and **Ubuntu Core** (all snaps, immutable, week 4) for IoT. Arm boards are supported through *certified* images done with silicon partners.

## 5. Step by step: how a fix reaches a device
| Yocto | Ubuntu |
|---|---|
| 1. CVE announced | 1. CVE announced |
| 2. You find which recipes are affected (`cve-check`) | 2. Canonical's security team patches the package |
| 3. You backport the patch, update the recipe | 3. Launchpad builds it for all architectures |
| 4. You rebuild the image, test it | 4. It's published to `-security`, with a **USN** (Ubuntu Security Notice) |
| 5. You push it through your own OTA system | 5. Devices get it with `apt upgrade` / unattended-upgrades, or a snap refresh |

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| Archive | Ubuntu's package repository (and its mirrors) |
| Pocket | a sub-channel of a release: release / updates / security / proposed / backports |
| Component | main / restricted / universe / multiverse (support level + licence) |
| LTS | Long Term Support release (every 2 years) |
| ESM / Ubuntu Pro | extended security maintenance beyond standard support |
| HWE | Hardware Enablement: newer kernel and graphics stack for an LTS |
| SRU | Stable Release Update: the process for fixing bugs in a released Ubuntu |
| Sync / merge | importing a package from Debian unchanged / with Ubuntu changes reapplied |
| USN | Ubuntu Security Notice |

## 7. Picture it on a real system
```bash
cat /etc/os-release                         # which Ubuntu
cat /etc/apt/sources.list.d/ubuntu.sources  # pockets and components you use (24.04+)
apt policy openssl                          # versions available per pocket
apt changelog openssl | head -30            # Ubuntu's change history, with CVE numbers
pro status                                  # Ubuntu Pro services (if attached)
```

## 8. In real embedded products
- **Your RAD-style setup** (Yocto on i.MX95) vs **Ubuntu on the same board**. Canonical has enablement programmes with NXP, TI, MediaTek, NVIDIA and others, so customers can run certified Ubuntu instead of a vendor Yocto BSP.
- **Hybrid reality:** many teams develop on Ubuntu (Docker/Distrobox, as you do) and ship Yocto. Others prototype on Yocto vendor BSPs and move to Ubuntu Core for long-term maintenance.
- **Jetson** ships L4T, which is Ubuntu-based, so you've already used an Ubuntu-derived embedded OS.

## 9. Do it :material-shield-check: SAFE-ON-BOARD (Pi with Ubuntu) or WSL
1. In WSL: run the commands in section 7. Then `apt-cache policy` (all sources with priorities) and `apt list --upgradable`.
2. Pick one package (e.g. `openssl`) and find its latest USN at <https://ubuntu.com/security/notices>. Match the version in the USN to `apt policy openssl`.
3. Journal exercise (10 min): write the **"Yocto vs Ubuntu for our robot"** comparison for your current product, as if advising a customer. Keep it to one page. This becomes interview material.

## 10. When it breaks
- **"The package version on the board isn't what I expected."** Check `apt policy <pkg>` for pinning or a PPA overriding it.
- **"A security fix isn't installed."** Is `-security` enabled? Is unattended-upgrades running? Is the package in `universe` without Pro (no ESM coverage)?

## 11. Common mistakes
- Saying "Yocto is a distribution". It's a *build system* (plus reference distro Poky) that you use to make one.
- Thinking Ubuntu can't be customised. You can: custom images (`ubuntu-image`), your own PPA, model assertions (week 4).
- Underestimating maintenance cost: a Yocto product needs someone to own security for its whole life.

## 12. Interview questions
- 🟡 A customer has a Yocto product and asks whether to move to Ubuntu Core. How do you advise them?
??? success "Model answer"
    Start with their requirements: device lifetime, security/compliance obligations (e.g. the EU Cyber Resilience Act), team size, image size and storage, boot time, real-time needs, BSP availability for their SoC, update strategy and fleet size. Ubuntu Core wins on long-term security maintenance by Canonical, transactional updates with rollback, strict confinement, and a familiar dev experience. Yocto wins on minimal footprint, total control, and support for unusual hardware or vendor BSPs. Propose a proof of concept on their board: measure boot time, footprint and performance, map their services to snaps, and identify missing enablement (kernel drivers, gadget snap). A hybrid path is often realistic: keep the vendor kernel via a kernel snap while upstreaming drivers.
- 🟢 What are Ubuntu's pockets and why do they exist?
- 🔴 What is an SRU and why is the bar for changes so high?
??? success "Model answer"
    A Stable Release Update fixes a bug in an already-released Ubuntu. Millions of systems run it, so every change carries regression risk. An SRU needs a bug report with clear impact, a test case, a regression analysis and minimal patches. It's uploaded to `-proposed`, verified by someone running the test case, kept for a minimum ageing period (usually 7 days) and checked by autopkgtests before release to `-updates`. Security fixes go through the security team to `-security` instead.

## 13. Going deeper
- [Ubuntu release cycle](https://ubuntu.com/about/release-cycle) · [Ubuntu Packaging Guide: the archive](https://canonical-ubuntu-packaging-guide.readthedocs-hosted.com/) · [SRU process](https://documentation.ubuntu.com/sru/)
- [Yocto overview and concepts](https://docs.yoctoproject.org/overview-manual/index.html)

## 14. Revision notes
- Yocto = build your own distro from source per product; Ubuntu = shared binary distro maintained by Canonical.
- Ubuntu = Debian + Ubuntu changes; releases every 6 months, LTS every 2 years, 10+ years with Pro.
- Archive: components (main/restricted/universe/multiverse) × pockets (release/updates/security/proposed/backports).
- Fixes flow: Launchpad build → `-proposed` → tests → `-updates` / `-security` + USN.
- Your value at Canonical: you understand both worlds.

## 15. Knowledge check
- [ ] Explain in 3 sentences why a customer would pay Canonical rather than maintain Yocto.
- [ ] Name the 5 pockets and 4 components.
- [ ] Finish the one-page Yocto vs Ubuntu comparison for your current product.
