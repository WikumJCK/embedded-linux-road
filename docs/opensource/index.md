# Open-source contribution ladder

Upstream commits are permanent, public, reviewed proof of skill, which a CV line can never be. Climb one rung at a time. Each rung takes about 2–6 hours.

| Rung | Project | What to do | Where to find work | When |
|---|---|---|---|---|
| 1 | Ubuntu / snapcraft docs | Fix a confusing doc page, report a reproducible bug with logs | [Launchpad bugs](https://bugs.launchpad.net/ubuntu), [snapcraft GitHub](https://github.com/canonical/snapcraft/issues), [Ubuntu Core docs](https://github.com/canonical/ubuntu-core-docs) | W2–W4 |
| 2 | meta-openembedded | Upgrade a stale recipe, fix a build warning | [OE layer index](https://layers.openembedded.org), `meta-oe` mailing list via [lore](https://lore.kernel.org/openembedded-devel/) | W5+ |
| 3 | Linux kernel: DT bindings | Convert an old `.txt` binding to YAML schema (a common, welcomed first contribution) | `git grep -l "" Documentation/devicetree/bindings/**/*.txt` | W6–W10 |
| 4 | Linux kernel: hwmon/iio | Fix or improve a driver for a sensor you own (SHT3x, ADXL345) | `scripts/get_maintainer.pl drivers/hwmon/sht3x.c` | deep track |
| 5 | Debian / Ubuntu packaging | Adopt an RFH/RFA package, do an Ubuntu merge or fix an FTBFS | [WNPP](https://www.debian.org/devel/wnpp/), [Ubuntu merges](https://merges.ubuntu.com/) | deep track |
| 6 | Bigger projects | snapd, GStreamer, libcamera, U-Boot, Zephyr, micro-ROS | each has "good first issue" labels or TODO lists | deep track |

## Kernel patch workflow (rung 3+)
```bash
git clone https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git
git checkout -b dt-yaml-foo
# ... edit ...
make dt_binding_check DT_SCHEMA_FILES=path/to/foo.yaml
git commit -s            # -s adds the DCO Signed-off-by
./scripts/checkpatch.pl --strict -g HEAD
./scripts/get_maintainer.pl -f path/to/foo.yaml
b4 prep / b4 send        # or: git format-patch -1 && git send-email
```
**Etiquette:** plain-text email, no top-posting, answer every review comment, send v2 with a changelog below `---`.

## Log your contributions
Record each one in `me/journal/` with its link. They go on your CV and LinkedIn as "Upstream contributions".
