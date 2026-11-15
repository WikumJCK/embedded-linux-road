# Roadmap

```mermaid
flowchart LR
  M["M · CPU architecture"] --> A["A · Linux internals"]
  A --> B["B · Kernel & drivers"]
  A --> D["D · Ubuntu & Debian"]
  B --> C["C · Yocto & BSP"]
  B --> I["I · Multimedia"]
  A --> E["E · C/C++ systems"]
  E --> F["F · Networking"]
  F --> G["G · IoT protocols"]
  D --> H["H · Security"]
  B --> J["J · Performance"]
  A --> K["K · Containers"]
  J --> GOAL(("Canonical ·<br/>Optimisation"))
  D --> GOAL
  H --> GOAL
  C --> GOAL
  GOAL --> SEMI(("Qualcomm · NVIDIA<br/>AMD · Intel · Arm"))
  L["L · Open source & practice"] -.-> GOAL
```

| Phase | Duration | Page |
|---|---|---|
| **Fast track**: Canonical interview-ready | 10 weeks | [fast-track-10wk](fast-track-10wk.md) |
| **Deep track**: mastery, tracks A–M | ongoing, ~12–18 months | [deep-track](deep-track.md) |
| **Semiconductor path** | after the deep track | [deep-track § Semiconductor path](deep-track.md#semiconductor-path-qualcomm-nvidia-amd-intel-arm) |

**Fast-tracking:** need to go faster? Run `/week compress`. It drops P2 items, merges Story days, and turns Sundays into mocks. **Slowing down** is fine too: the tracker moves your revision dates.
