# 1.4 System calls

!!! abstract "In one picture"
    A system call is the **one official doorway** from your program into the kernel. You put a request in registers, execute a special instruction, and the CPU itself carries you, safely, into kernel mode and back.

**Time:** 35 min · **Track:** A · **Priority:** P0 · **LKD:** ch 5 "Communicating with the Kernel", "APIs, POSIX, and the C Library", "Syscalls", "System Call Handler", "System Call Context" · **Prereqs:** [1.1](01-what-a-kernel-is.md), [1.3](03-processes-and-task-struct.md)

## 1. The idea in one breath
<p class="analogy">You can't walk into the bank vault. You fill in a slip at the counter, ring the bell, and a clerk who <i>is</i> allowed in does it for you, after checking your ID. The counter is the system call interface; the bell is the <code>svc</code> instruction.</p>

## 2. Why it exists
User programs run at EL0 and can't touch hardware or other processes' memory (lesson 1.1). But they *need* files, network, time and memory. Syscalls give them a **narrow, checked** entry point. The kernel validates every argument, because a user program might be buggy or hostile.

## 3. Interactive: follow one `read()`
<iframe src="../../../illustrations/A-linux/syscall-journey.html" class="illus" loading="lazy" title="Journey of a read() system call"></iframe>

[Open full screen](../../illustrations/A-linux/syscall-journey.html){ .md-button } [Open as Artifact](https://claude.ai/artifact/UXFaEBzkTQZBDGJNZSF4jB){ .md-button }

**Do this now:** play it in *Cached* mode, then *Not cached · SD card*. Compare the time meter at the end. Then switch to *Real detail* and read the register panel at each step.

## 4. Architecture: three layers people confuse
| Layer | Example | Who defines it |
|---|---|---|
| **API** (what you call) | `fopen()`, `printf()`, `read()` | C library + POSIX |
| **Syscall** (the kernel doorway) | `openat`, `write`, `read` (number 63 on arm64) | Linux kernel ABI (stable forever!) |
| **Kernel implementation** | `ksys_read()` → `vfs_read()` | kernel internals (change freely) |

`printf()` may make **zero** syscalls (it buffers) or one `write`. `fopen()` calls `openat`. Linux's golden rule is **"we do not break userspace"**: syscall numbers and behaviour stay stable, so a binary from 2005 still runs.

## 5. Step by step on arm64
1. glibc puts the args in `x0–x5` and the syscall number in `x8`.
2. `svc #0` causes a synchronous exception to **EL1**, entered at `VBAR_EL1 + 0x400`.
3. The kernel saves all registers into `pt_regs` on the task's kernel stack.
4. `el0_svc` → `invoke_syscall` → `sys_call_table[x8]`.
5. The handler runs **in process context**: `current` is your task, and it may sleep (e.g. waiting for disk).
6. The return value goes into `x0` (negative = `-errno`), then registers are restored and `eret` returns to EL0.

**vDSO shortcut:** some calls, like `clock_gettime()`, don't need the kernel at all. The kernel maps a tiny shared library (the vDSO) into every process, which reads the time from shared memory and avoids the ~100 ns+ round trip.

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| ABI | the binary contract: which register holds what, and the syscall numbers |
| `svc` / `syscall` | the trap instruction on arm64 / x86-64 |
| `pt_regs` | saved user registers on the kernel stack |
| `copy_from_user` / `copy_to_user` | the *only* safe ways to touch user memory from the kernel |
| errno | an error code; the kernel returns `-EBADF`, glibc sets `errno=EBADF` and returns -1 |
| vDSO | a kernel-provided shared library for syscalls that can skip the kernel |
| seccomp | a filter restricting which syscalls a process may make (snaps use this!) |

## 7. Picture it with strace
```bash
strace -c ls > /dev/null            # summary: which syscalls, how many, how long
strace -f -e trace=openat,read cat /etc/hostname
strace -T -e trace=read dd if=/dev/mmcblk0 of=/dev/null bs=4k count=10 2>&1 | tail   # -T = time in each
ltrace -c ls > /dev/null            # library calls, for comparison
```

## 8. In real embedded products
- **V4L2 cameras** are driven entirely through syscalls: `open("/dev/video0")`, a series of `ioctl(VIDIOC_*)`, `mmap` the buffers, then `poll` + `ioctl(VIDIOC_DQBUF)` per frame. `strace -f gst-launch-1.0 ...` shows your whole camera pipeline's conversation with the kernel. Try it on the i.MX95.
- **I2C from userspace:** `i2c-tools` uses `open("/dev/i2c-1")` + `ioctl(I2C_RDWR)`. That's how you'll prototype in P01 before writing the kernel driver in P02.
- **Snap confinement** = AppArmor + **seccomp**: a snap that calls a syscall outside its profile gets `EPERM` (week 4).
- **Optimisation:** too many small syscalls (e.g. reading 1 byte at a time) is a classic performance bug. `strace -c` finds it in seconds.

## 9. Do it :material-delete-alert: DISPOSABLE-VM (WSL)
**A. Raw syscall without glibc's wrapper:**
```c
#include <unistd.h>
#include <sys/syscall.h>
int main(void) {
    const char msg[] = "hello from a raw syscall\n";
    syscall(SYS_write, 1, msg, sizeof msg - 1);   /* SYS_write = 64 on arm64, 1 on x86-64 */
    return 0;
}
```
**B. The cost of a syscall:** time 1,000,000 calls of `getppid()` (a real syscall) vs `clock_gettime()` (vDSO). Expect roughly 100–300 ns vs ~20 ns.
**C. Bad syscall habits:** copy a 100 MB file with `bs=1` vs `bs=64k` using `dd`, and compare `strace -c` and the wall time.
**D. (Stretch, QEMU)** In the kernel from Lab 01, find `__arm64_sys_read` in `System.map`, and use `trace-cmd record -e syscalls:sys_enter_read` (enable `CONFIG_FTRACE_SYSCALLS`).

## 10. When it breaks
- **`EFAULT`**: you passed a bad pointer; `copy_*_user` caught it.
- **`EINTR`**: a signal interrupted a slow syscall. Robust code retries (or uses `SA_RESTART`).
- **`ENOSYS`**: the kernel doesn't implement it. You may have a new libc on an old kernel, or a seccomp filter returning ENOSYS.
- **App hangs**: `strace -p <pid>` shows the syscall it's stuck in. `cat /proc/<pid>/wchan` shows the kernel function it's sleeping in.

## 11. Common mistakes
- Dereferencing a user pointer directly in a driver (`*user_ptr`) instead of `copy_from_user()`. That's a security hole, and it crashes with PAN on arm64.
- Assuming syscall numbers are the same across architectures. They're not; use `SYS_*` macros.
- Thinking every libc call is a syscall (`strlen`, `printf` with buffering) or that a syscall is "free".

## 12. Interview questions
- 🟡 What happens when you call `read()`? *([model answer](../../interview/question-bank.md#linux-fundamentals))*
- 🟡 Why must kernel code use `copy_from_user()` rather than dereferencing a user pointer?
??? success "Model answer"
    The pointer is supplied by an untrusted program. It might point to kernel memory (an attack), be unmapped, or be swapped out. `copy_from_user` checks that the range is in user space (`access_ok`), handles page faults safely via the exception table (returning a short count, then `-EFAULT`), and on arm64 temporarily lifts PAN (Privileged Access Never), which otherwise makes accidental kernel accesses to user memory fault.
- 🟡 What is the vDSO and why does it exist?
- 🔴 How would you add a new syscall, and why does the kernel community prefer you don't?
??? success "Model answer"
    You'd add it to the generic syscall table (`include/uapi/asm-generic/unistd.h` and `scripts/syscall.tbl`) and each architecture's table, implement it with `SYSCALL_DEFINEn`, and add tests and a man page. The community resists because a syscall is ABI *forever*: it must be right the first time, and it must be designed for extensibility (flags arguments, extensible structs). For device-specific functions, drivers use `ioctl`, sysfs, netlink or configfs instead.

## 13. Going deeper
- `man 2 syscall`, `man 2 syscalls`, `man 7 vdso`
- arm64 entry code: `arch/arm64/kernel/entry.S`, `entry-common.c`, `syscall.c` on [Elixir](https://elixir.bootlin.com/linux/latest/source/arch/arm64/kernel/syscall.c)
!!! note "What changed since 2.6.34"
    arm64 didn't exist yet (merged in 3.7). Newer architectures use the **generic** syscall table, so there is no `open`, only `openat`. Since then we've gained seccomp-bpf (3.5), `io_uring` (5.1) for batched, asynchronous I/O without one syscall per operation, `clone3`, `openat2` and pidfd calls. Spectre mitigations made syscalls costlier on some CPUs.

## 14. Revision notes
- Syscall = a checked doorway: registers in, `svc #0`, EL1, table lookup, result in x0, `eret`.
- arm64: args in x0–x5, number in x8; `read` = 63.
- Kernel validates everything; user memory only via `copy_*_user`.
- Errors are negative errno, which glibc converts to -1 + `errno`.
- Measure with `strace -c` / `-T`; the vDSO avoids syscalls for time.

## 15. Knowledge check
- [ ] Explain in 3 sentences what happens on `read()`, naming two registers.
- [ ] Run exercise B and record your numbers in your journal.
- [ ] `strace` a GStreamer camera pipeline on a board and find the `VIDIOC_DQBUF` loop.
