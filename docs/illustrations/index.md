# Interactive illustrations

Each illustration is a self-contained HTML page. It works offline from this repo, and is also published as a private Claude Artifact (open the link to view it full screen or share it).

| Illustration | Lesson | Local | Artifact |
|---|---|---|---|
| The boot chain: power button to login | [1.2](../lessons/w01/02-power-on-to-login.md) | [open](A-linux/boot-chain.html) | [claude.ai](https://claude.ai/artifact/LTD4aSnHeeefcb4sSsYp69) |
| Journey of a `read()` system call | [1.4](../lessons/w01/04-system-calls.md) | [open](A-linux/syscall-journey.html) | [claude.ai](https://claude.ai/artifact/UXFaEBzkTQZBDGJNZSF4jB) |
| Inside `apt install` (with tamper mode) | [2.2](../lessons/w02/02-dpkg-and-apt.md) | [open](D-ubuntu/apt-install.html) | [claude.ai](https://claude.ai/artifact/D1sWj8PCejkCwGwQbqGuyF) |

## Coming next (built as you reach them)
Process and `task_struct` explorer · arm64 exception levels and the MMU page-table walk · cache hit/miss simulator · scheduler timeline (CFS → EEVDF) · interrupt → softirq → workqueue flow · spinlock vs mutex race visualiser · I2C/SPI waveform decoder · device-model probe tree · TCP handshake and congestion window · MQTT QoS 0/1/2 · "follow a frame" CSI-2 → V4L2 → GStreamer → Wayland.

## Style guide (for contributors)
- Tokens: `_shared/tokens.css`. The theme is PCB copper on a solder-mask background, and each exception level has its own colour (EL0 teal, EL1 copper, EL2 violet, EL3 wine).
- Every illustration has: step controls (buttons + arrow keys), a **Simple / Real detail** toggle, light and dark themes, phone-width layout, and a short self-check.
- Content is real: register names, console lines and kernel function names come from actual systems.
