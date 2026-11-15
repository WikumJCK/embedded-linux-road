# Lab 02: dissect, break and repair Debian packages

:material-delete-alert: **DISPOSABLE-VM.** You'll deliberately break dpkg's state. Use WSL Ubuntu, or better, a throwaway container: `lxc launch ubuntu:24.04 lab02` / `docker run -it ubuntu:24.04`.
**Time:** 1.5 h · **Week:** 2 · **Covers:** lessons 2.2 and 2.3

## Goal
See the inside of a `.deb`, build one by hand **without** any helper tools, then break installs in the three classic ways and recover each.

## 1. Dissect a real package (15 min)
```bash
mkdir -p ~/lab02 && cd ~/lab02
apt download hello                  # fetches hello_*.deb without installing
ar t hello_*.deb                    # debian-binary, control.tar.zst, data.tar.zst
mkdir x && cd x && ar x ../hello_*.deb
cat debian-binary
tar --zstd -xf control.tar.zst && cat control md5sums
tar --zstd -tf data.tar.zst | head
cd .. && dpkg-deb -I hello_*.deb && dpkg-deb -c hello_*.deb
```
**Journal:** what's the `Installed-Size`, and which files does it ship apart from the binary?

## 2. Follow the trust chain by hand (15 min)
```bash
apt-get download hello --print-uris | head -1          # where it came from
grep -A12 "^Package: hello$" /var/lib/apt/lists/*_noble_main_binary-amd64_Packages | grep -E "Version|SHA256|Filename"
sha256sum hello_*.deb                                   # must match the Packages entry
grep -m3 -A2 "main/binary-amd64/Packages" /var/lib/apt/lists/*noble_InRelease   # hash of the index itself
gpgv --keyring /usr/share/keyrings/ubuntu-archive-keyring.gpg /var/lib/apt/lists/*_noble_InRelease
```
You just did by hand what APT does on every download. (On arm64, replace `amd64` with `arm64`. In WSL, the lists may be named after your mirror host.)

## 3. Build a .deb with nothing but dpkg-deb (20 min)
```bash
mkdir -p mypkg/DEBIAN mypkg/usr/bin
cat > mypkg/usr/bin/hello-lab <<'EOF'
#!/bin/sh
echo "Hello from lab 02, running on $(uname -m)"
EOF
chmod 755 mypkg/usr/bin/hello-lab
cat > mypkg/DEBIAN/control <<'EOF'
Package: hello-lab
Version: 1.0
Architecture: all
Maintainer: Lab <lab@example.com>
Description: Lab 02 test package
 Built by hand with dpkg-deb.
EOF
cat > mypkg/DEBIAN/postinst <<'EOF'
#!/bin/sh
set -e
echo "postinst called with: $*"
EOF
chmod 755 mypkg/DEBIAN/postinst
dpkg-deb --build --root-owner-group mypkg hello-lab_1.0_all.deb
sudo dpkg -i hello-lab_1.0_all.deb && hello-lab
dpkg -L hello-lab; dpkg -s hello-lab | head -3
```
**Then** bump the version to 1.1, rebuild, and `dpkg -i` again. Note the arguments postinst receives on upgrade (`configure 1.0`).
This is the "hand-made" way, useful for understanding, but **never** for real packages. That's what `debian/` + `dh` are for (P01).

## 4. Break it on purpose
| # | Break | How | You'll see | Recover with |
|---|---|---|---|---|
| A | Failing postinst | make postinst `exit 1`, rebuild as 1.2, `dpkg -i` | `dpkg: error processing package hello-lab (--configure)`; `dpkg -s` shows **half-configured** | fix the script in `/var/lib/dpkg/info/hello-lab.postinst` (or ship a fixed 1.3), then `sudo dpkg --configure -a` |
| B | Missing dependency | add `Depends: no-such-pkg` to control, `dpkg -i` | `dependency problems - leaving unconfigured`; apt then complains about unmet deps | `sudo apt -f install` (it proposes removing your package) |
| C | File conflict | make a second package that also ships `/usr/bin/hello-lab` | `trying to overwrite '/usr/bin/hello-lab', which is also in package hello-lab` | add `Replaces: hello-lab` + `Breaks: hello-lab (<< 2.0)` to the new package |
| D | Interrupted dpkg | start installing a big package and `kill -9` the dpkg process mid-unpack | next apt run: `dpkg was interrupted, you must manually run 'sudo dpkg --configure -a'` | exactly that |
| E | Conffile conflict | ship `/etc/hello-lab.conf` (listed in `DEBIAN/conffiles`), edit it locally, then install a version that changes it | dpkg prompts: keep yours / install maintainer's / diff | understand `--force-confold` / `--force-confnew` (useful for unattended installs) |

## 5. Clean up
```bash
sudo dpkg --purge hello-lab
dpkg -l | grep -E "^(iU|iF|rc)"     # anything half-done or leftover configs?
```

## Done when
- [ ] You can list the contents of a .deb from memory.
- [ ] You verified a .deb's hash against the Packages index by hand.
- [ ] You triggered and fixed failures A–E and wrote one line about each in your journal.
- [ ] `/log L02 done 90min confidence ?`
