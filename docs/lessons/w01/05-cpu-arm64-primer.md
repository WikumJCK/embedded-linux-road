# 1.5 CPU primer: how an arm64 core really works

!!! abstract "In one picture"
    A CPU core is a very fast loop: **fetch → decode → execute → write back**. Around that loop sit registers (tiny, instant), caches (small, fast), RAM (big, slow) and privilege levels (who may do what). Every optimisation you'll ever do is about feeding this loop better.

**Time:** 40 min · **Track:** M · **Priority:** P1 (foundation for week 5 optimisation and semiconductor jobs) · **LKD:** ch 19 "Word Size and Data Types", "Data Alignment", "Byte Order", "Processor Ordering" (skim) · **Prereqs:** [1.1](01-what-a-kernel-is.md)

## 1. The idea in one breath
<p class="analogy">A chef (the core) can only cook what's on the cutting board (registers). Ingredients come from the counter (L1 cache, about 1 ns away), the fridge (L2/L3, ~5–15 ns), or the supermarket (DRAM, ~80–120 ns). A great chef is idle most of the time <i>waiting for ingredients</i>. Making software fast mostly means keeping ingredients on the counter.</p>

## 2. Why this matters to an Embedded Linux engineer
- **Optimisation** (the Canonical job title): cache misses, branch mispredictions and memory bandwidth explain most "mysterious" slowness.
- **Bring-up:** exception levels, MMU and caches explain the boot chain (1.2) and DMA bugs (stale cache lines!).
- **Semiconductor career:** Qualcomm/NVIDIA/AMD/Intel interviews expect this vocabulary.

## 3. The memory hierarchy (numbers to remember)
| Level | Typical size (Cortex-A55/A78 class) | Latency | Analogy |
|---|---|---|---|
| Registers | 31 × 64-bit general (x0–x30) + SIMD v0–v31 | 0 cycles | cutting board |
| L1 data/instruction cache | 32–64 KiB each, per core | ~4 cycles (~1–2 ns) | counter |
| L2 cache | 128 KiB – 1 MiB per core/cluster | ~10–15 cycles | fridge |
| L3 / system cache | 1–8 MiB shared | ~30–50 cycles | pantry |
| DRAM (LPDDR4/5) | GBs | ~100+ ns (hundreds of cycles) | supermarket |
| eMMC / SD | GBs | 100 µs – ms | another city |

Data moves between levels in **cache lines** of **64 bytes**. Touch 1 byte and you pay for 64. That's why arrays (sequential) beat linked lists (scattered).

## 4. Architecture of an arm64 core
```mermaid
flowchart LR
  subgraph Core["Cortex-A core"]
    F[Fetch] --> D[Decode] --> I[Issue / Rename] --> E[Execute units<br/>ALU · FPU/NEON · Load/Store · Branch] --> W[Writeback / Retire]
    BP[Branch predictor] -.-> F
    R[(Registers x0–x30, sp, pc)]
    E <--> R
    L1I[L1 I-cache] --> F
    E <--> L1D[L1 D-cache]
    MMU[MMU + TLB<br/>virtual → physical] --- L1D
  end
  L1D <--> L2[L2] <--> L3[L3 / SLC] <--> IC[Interconnect] <--> DDR[(DRAM)]
  GIC[GIC interrupt controller] -- IRQ --> Core
```
- **Pipeline:** several instructions are in flight at once, in different stages.
- **Branch predictor:** guesses which way an `if` goes so the pipeline doesn't stall. A wrong guess costs ~10–20 cycles. (That's what `likely()`/`unlikely()` hint at in kernel code.)
- **Out-of-order execution** (big cores like A78/X-series; the little A55 is in-order): runs later independent instructions while an earlier load waits.
- **MMU + TLB:** translate every virtual address to a physical one. The TLB caches translations (week 6).

## 5. Exception levels: the privilege ladder
| Level | Who runs here | Example on your boards |
|---|---|---|
| **EL0** | applications | your GStreamer app, systemd |
| **EL1** | OS kernel | Linux |
| **EL2** | hypervisor | KVM, Xen, or U-Boot during boot |
| **EL3** | secure monitor | TF-A BL31 |
| S-EL1 / S-EL0 | secure world OS and apps | OP-TEE + trusted apps |

You move **up** only through exceptions: `svc` (EL0→EL1, syscalls), `hvc` (→EL2), `smc` (→EL3, e.g. PSCI "turn on CPU 2"), interrupts, or faults. You move **down** with `eret`. You saw this in the [boot chain](../../illustrations/A-linux/boot-chain.html) and the [read() journey](../../illustrations/A-linux/syscall-journey.html).

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| ISA | Instruction Set Architecture: the contract (Armv8-A, Armv9-A) |
| Microarchitecture | one implementation of an ISA (Cortex-A55, A78, Neoverse N2, NVIDIA Carmel...) |
| big.LITTLE / DynamIQ | mixing fast big cores and efficient little cores in one SoC |
| Cache line | 64-byte unit of transfer between memory levels |
| Coherency | hardware keeping caches of different cores consistent (MESI-like protocols) |
| TLB | cache of virtual→physical address translations |
| NEON / SVE | SIMD units: one instruction processes 4–16 values at once |
| GIC | Generic Interrupt Controller: routes hardware interrupts to cores |
| Endianness | byte order; arm64 Linux is little-endian, network byte order is big-endian |

## 7. Picture it on your board
```bash
lscpu                                # cores, models (A55? A78AE?), caches
cat /proc/cpuinfo | head -20         # 'CPU part' 0xd05 = Cortex-A55, 0xd41 = A78, 0xd42 = A78AE
ls /sys/devices/system/cpu/cpu0/cache/index*/   # level, size, line size (coherency_line_size)
cat /proc/interrupts | head          # GIC interrupts per core
```
Run this on the i.MX95 (Cortex-A55), the Jetson Orin (Cortex-A78AE) and the Pi 4 (Cortex-A72). Put the cache sizes side by side in your journal.

## 8. In real embedded products
- **DMA + caches (classic camera bug):** a CSI-2 receiver DMAs a frame into RAM, but the CPU reads stale data from its cache, giving garbled frames. The kernel's **DMA API** (`dma_map_*`, coherent buffers) handles cache maintenance. Bypass it and you get bugs that appear only "sometimes".
- **Optimisation on the Jetson:** an image filter that walks pixels column-by-column (stride = row width) misses cache on almost every access. Walking row-by-row can be 5–10× faster. You'll prove it in P08.
- **Memory ordering:** on Arm, other cores (and devices) may see your writes *in a different order* than you wrote them, unless you use barriers. That's why drivers use `writel()` (which includes a barrier) instead of raw pointer writes to device registers.

## 9. Do it :material-shield-check: SAFE-ON-BOARD
**A. Feel the cache (row vs column traversal)** in `cache.c`:
```c
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define N 4096
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+t.tv_nsec*1e-9; }
int main(void){
    int *m = malloc(sizeof(int)*N*N); long s = 0;
    for (long i=0;i<(long)N*N;i++) m[i]=i&7;
    double t0=now(); for(int r=0;r<N;r++) for(int c=0;c<N;c++) s+=m[r*N+c]; double t1=now();
    for(int c=0;c<N;c++) for(int r=0;r<N;r++) s+=m[r*N+c]; double t2=now();
    printf("row-major %.3fs  column-major %.3fs  (x%.1f)  [%ld]\n", t1-t0, t2-t1, (t2-t1)/(t1-t0), s);
}
```
`gcc -O2 cache.c -o cache && ./cache` on the Pi and the Jetson. Then: `perf stat -e cache-misses,cache-references,instructions,cycles ./cache` (install `linux-tools`/`perf` on the board).

**B. Read assembly:** `gcc -O2 -S cache.c` and find the inner loop. Identify `ldr` (load), `add`, and `b.ne` (branch). On the Jetson, try `-O3 -mcpu=native` and look for NEON instructions (`ld1`, `add v0.4s`).

**C. Endianness:** write `uint32_t x = 0x11223344;` and print its bytes through a `uint8_t*`. Then use `htonl()` and print again.

## 10. When it breaks
- **Data corruption only under load, only on multi-core:** suspect missing memory barriers or locking (week 5).
- **Garbled DMA buffers:** suspect cache maintenance; check that the driver uses the DMA API properly.
- **An unexpectedly slow loop:** count cache misses with `perf stat` before rewriting anything.

## 11. Common mistakes
- Optimising instruction counts while ignoring memory access patterns.
- Assuming `volatile` gives ordering between cores. It doesn't; you need barriers/atomics.
- Confusing ISA with core: "ARM64" isn't a CPU; a Cortex-A55 and a Neoverse V2 differ hugely in performance.

## 12. Interview questions
- 🟢 What are exception levels on Arm, and what runs at each?
- 🟡 Why is iterating a 2D array column-by-column slow?
??? success "Model answer"
    Memory is stored row-major, so walking a column jumps by a whole row (here 16 KB) each access. Each access then touches a different 64-byte cache line, uses only 4 bytes of it, and evicts lines before they're reused, so nearly every access misses L1/L2 and the TLB may miss too. Row-wise traversal uses all 16 ints per line and lets the hardware prefetcher stream ahead. Fix: change the loop order, tile/block the loops, or transpose the data.
- 🟡 How does a DMA engine interact with CPU caches, and how does Linux keep them consistent?
??? success "Model answer"
    On non-coherent systems (common on embedded Arm), the device reads and writes DRAM directly while the CPU may hold stale or dirty copies in its caches. The DMA API handles it: for streaming mappings, `dma_map_single(DMA_TO_DEVICE)` cleans (writes back) the cache lines before the device reads, and `DMA_FROM_DEVICE` invalidates them so the CPU sees the new data after `dma_unmap`/`dma_sync_*_for_cpu`. Coherent allocations (`dma_alloc_coherent`) are mapped uncached or are hardware-coherent through the interconnect (ACE/CHI, an SMMU). Drivers must never skip these calls.
- 🔴 What's false sharing? (Week 5 goes deeper.)

## 13. Going deeper
- Arm "Learn the architecture" guides: [AArch64 exception model](https://developer.arm.com/documentation/102412/latest/) and the related memory-management and memory-model guides.
- *Computer Organization and Design, ARM Edition* (Patterson & Hennessy), ch 4–5.
- Track M in the [deep track](../../roadmap/deep-track.md#track-m-cpu-and-computer-architecture-from-the-bottom).
!!! note "What changed since 2.6.34"
    LKD's portability chapter predates arm64 entirely (merged in 3.7, 2012). Today arm64 dominates embedded and is growing in servers. Big-little scheduling (EAS), SVE/SVE2, Armv9 security features (MTE memory tagging, PAC/BTI pointer authentication used by the kernel) and RISC-V (upstream since 4.15) are all new since the book.

## 14. Revision notes
- Fetch-decode-execute loop, pipelined, often out-of-order.
- Memory hierarchy: registers → L1 → L2 → L3 → DRAM, each ~3–10× slower; 64-byte lines.
- EL0 apps, EL1 kernel, EL2 hypervisor, EL3 secure monitor; go up via exceptions, down via `eret`.
- DMA + caches needs the DMA API; cross-core ordering needs barriers.
- Measure with `perf stat` before optimising.

## 15. Knowledge check
- [ ] Explain in 3 sentences why most CPU time on a slow program is often spent "waiting".
- [ ] Record the cache sizes of 3 of your boards.
- [ ] Run exercise A and record the slowdown ratio on two boards.
