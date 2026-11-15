# 1.3 Processes and `task_struct`

!!! abstract "In one picture"
    To the kernel, every running thing (process, thread, even a kernel thread) is a **task**, described by one big structure, `struct task_struct`. A "thread" is just a task that *shares* things with other tasks.

**Time:** 40 min · **Track:** A/B · **Priority:** P0 · **LKD:** ch 3 "The Process", "Process Descriptor and the Task Structure", "Process Creation", "The Linux Implementation of Threads", "Process Termination" · **Prereqs:** [1.1](01-what-a-kernel-is.md)

## 1. The idea in one breath
<p class="analogy">A <b>program</b> is a recipe in a book. A <b>process</b> is someone actually cooking it: they have their own kitchen (memory), their own utensils (open files), and they're on step 7 (CPU registers). <b>Threads</b> are several cooks working in the <i>same</i> kitchen, each on a different step.</p>

## 2. Why it exists
The kernel needs to pause any cook at any moment, let someone else use the stove (the CPU), and later resume them *exactly* where they were. That requires writing down everything about them: the `task_struct`.

## 3. The problem it solves
- **Multitasking:** saving and restoring state per task (context switch).
- **Isolation:** each process has its own memory map (`mm_struct`).
- **Accounting and control:** who owns it (credentials), its priority, its CPU time, its limits (cgroups).
- **Relationships:** parent/child, so a parent can collect a child's exit status.

## 4. Architecture: what's in a `task_struct`
```mermaid
flowchart LR
  T["task_struct<br/>(one per thread)"]
  T --> ST["__state<br/>RUNNING / SLEEPING / STOPPED..."]
  T --> ID["pid (thread id)<br/>tgid (process id)"]
  T --> MM["mm → mm_struct<br/>(address space: VMAs, page tables)"]
  T --> FS["files → files_struct<br/>(fd table: 0,1,2,3...)"]
  T --> SIG["signal / sighand"]
  T --> CR["cred (uid, gid, capabilities)"]
  T --> SCH["scheduling: prio, sched_entity,<br/>cpus_mask"]
  T --> STK["stack (kernel stack)<br/>+ saved CPU context"]
  T --> REL["parent, children, sibling"]
  T --> CG["cgroups, namespaces (nsproxy)"]
```
Two threads of the same process point to the **same** `mm`, `files` and `sighand`. Two separate processes point to **different** ones.

## 5. Step by step: the life of a process
```mermaid
stateDiagram-v2
  [*] --> Running: fork()/clone()
  Running --> Sleeping: wait for I/O, lock, sleep()
  Sleeping --> Running: woken up (IRQ, data ready)
  Running --> Stopped: SIGSTOP / debugger
  Stopped --> Running: SIGCONT
  Running --> Zombie: exit()
  Zombie --> [*]: parent calls wait()
```
1. **`fork()`** creates a child as a copy of the parent. It's cheap because of **copy-on-write**: parent and child share the same physical pages, marked read-only, and a page is copied only when someone writes to it.
2. **`exec()`** replaces the program in the current process: new code, new memory map, *same PID*, same open files (unless they're marked close-on-exec).
3. **`clone(flags)`** is the general version. `fork` = clone with nothing shared; a **thread** = clone with `CLONE_VM | CLONE_FS | CLONE_FILES | CLONE_SIGHAND | CLONE_THREAD`.
4. **`exit()`** frees most resources, but the task lingers as a **zombie** until the parent reads its exit status with `wait()`. If the parent dies first, the orphan is re-parented to PID 1 (or a "subreaper"), which reaps it.

## 6. Words you'll hear
| Term | Plain meaning |
|---|---|
| PID / TID / TGID | Kernel `pid` = thread ID; `tgid` = the process ID you see in `ps` |
| Copy-on-write (COW) | share pages until someone writes, then copy |
| Zombie | finished task waiting for its parent to collect its exit code |
| Kernel thread | a task with no user address space (`mm == NULL`), e.g. `kworker`, `ksoftirqd` |
| `current` | kernel macro: the `task_struct` of the task running on this CPU right now |
| Context switch | saving one task's CPU registers and loading another's |

## 7. Picture it
```bash
ps -eLo pid,tid,ppid,stat,comm | head -20   # L = show threads; STAT: R S D Z T
cat /proc/self/status | head -15            # your shell's task, as text
ls /proc/$$/task                            # thread IDs of this process
pstree -p | head                            # family tree from PID 1
```
`STAT` letters: **R** running/runnable, **S** sleeping (interruptible), **D** uninterruptible sleep (usually waiting for I/O, see lesson 1.4), **Z** zombie, **T** stopped. Brackets like `[kworker/0:1]` are kernel threads.

## 8. In real embedded products
- **GStreamer** pipelines are one process with many threads (one per queue/streaming thread). `top -H` shows which thread is burning CPU. That's your first optimisation clue in week 5.
- **Zombie leaks** in a long-running daemon (it forks helpers but never `wait()`s) eventually exhaust PIDs on a device that runs for months.
- On your **Jetson**, ROS 2 nodes are processes. Composable nodes put several in one process (threads), trading isolation for less IPC overhead.

## 9. Do it :material-delete-alert: DISPOSABLE-VM (WSL is fine)
**A. Fork, COW and zombies in C** (`fork_demo.c`):
```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>

int counter = 100;

int main(void) {
    pid_t pid = fork();
    if (pid == 0) {                       /* child */
        counter++;                        /* COW: child gets its own copy of this page */
        printf("child  pid=%d ppid=%d counter=%d\n", getpid(), getppid(), counter);
        exit(42);
    }
    sleep(10);                            /* during this, run: ps -o pid,stat,comm --ppid <parent> */
    int status;
    waitpid(pid, &status, 0);             /* reap the zombie */
    printf("parent pid=%d counter=%d child exit=%d\n", getpid(), counter, WEXITSTATUS(status));
    return 0;
}
```
`gcc fork_demo.c -o fork_demo && ./fork_demo &`. In the 10 seconds, find the child in state **Z**. Explain why the counters differ.

**B. Threads are tasks:** write a pthread program with 3 threads and compare `ls /proc/<pid>/task` with `ps -L`.

**C. (Stretch, week 3 preview) Walk the task list from a kernel module.** :material-delete-alert: QEMU only:
```c
#include <linux/module.h>
#include <linux/sched/signal.h>
static int __init walk_init(void) {
    struct task_struct *p;
    rcu_read_lock();
    for_each_process(p)
        pr_info("%-16s pid=%d state=%u\n", p->comm, p->pid, READ_ONCE(p->__state));
    rcu_read_unlock();
    return 0;
}
static void __exit walk_exit(void) {}
module_init(walk_init); module_exit(walk_exit);
MODULE_LICENSE("GPL");
```

## 10. When it breaks
- **"fork: Resource temporarily unavailable"**: hitting `pids.max` (cgroup) or `ulimit -u`. Check for zombie/thread leaks.
- **A process stuck in D state and unkillable**: it's waiting inside the kernel, usually on I/O (dead NFS, a stuck USB or eMMC). Check `cat /proc/<pid>/stack` (as root) or `echo w > /proc/sysrq-trigger`.
- **Zombies piling up**: the parent isn't calling `wait()`. Fix the parent, or handle `SIGCHLD`.

## 11. Common mistakes
- "Linux has threads *and* processes as different kernel objects." No: it's one object (`task_struct`) with sharing flags.
- "`kill -9` always works." Not for D-state tasks (it's delivered only when they return from the kernel), and not for zombies (they're already dead).
- Forgetting that `exec()` keeps file descriptors open unless `O_CLOEXEC` is set, which leaks fds into child programs.

## 12. Interview questions
- 🟢 Process vs thread in Linux? *([model answer](../../interview/question-bank.md#linux-fundamentals))*
- 🟡 What is copy-on-write and why does it make `fork()` fast?
??? success "Model answer"
    On `fork`, the kernel copies the page tables, not the pages. Both processes map the same physical pages, marked read-only. When either writes, the CPU takes a page fault, and the kernel allocates a new page, copies the contents, and maps it writable for the writer only. Since most forks are followed by `exec` (which throws the address space away), most pages are never copied. `vfork`/`posix_spawn` avoid even the page-table copy.
- 🟡 What's a zombie process, and how do you get rid of one?
- 🔴 What happens to a multi-threaded process when one thread calls `fork()`?
??? success "Model answer"
    The child gets a copy of the address space but only **one** thread, the one that called fork. Locks held by other threads in the parent are copied in their locked state, with no owner in the child, so the child can deadlock (classically on a malloc lock). POSIX therefore says that after fork in a multithreaded program, the child should only call async-signal-safe functions until `exec`. `pthread_atfork` exists to manage this.

## 13. Going deeper
- LKD ch 3 in full; then `include/linux/sched.h` on [Elixir](https://elixir.bootlin.com/linux/latest/source/include/linux/sched.h) (search for `struct task_struct {`).
!!! note "What changed since 2.6.34"
    `p->state` was renamed `p->__state` (5.14) and should be read with `READ_ONCE`. `clone3()` (5.3) and **pidfd** (5.3+) give race-free process handles. On arm64, `thread_info` now lives *inside* `task_struct` (`THREAD_INFO_IN_TASK`), not at the bottom of the kernel stack as the book describes. The `pids` cgroup controller limits fork bombs.

## 14. Revision notes
- Everything schedulable is a `task_struct`; threads share `mm`, `files` and `sighand`.
- `pid` in the kernel = thread ID; `tgid` = process ID.
- fork = COW copy; exec = replace the program; clone = choose what to share.
- Zombie = exited but not reaped; D state = stuck in the kernel waiting.
- `current` = the task running on this CPU.

## 15. Knowledge check
- [ ] Explain in 3 sentences how Linux implements threads.
- [ ] Run exercise A and screenshot the Z state.
- [ ] In `ps` output on your Pi, find one kernel thread and guess its job.
