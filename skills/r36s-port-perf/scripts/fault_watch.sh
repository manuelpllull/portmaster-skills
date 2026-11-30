#!/bin/sh
# Major page faults and swap activity of a running game, once a second (run on the R36S, over SSH).
#
#   sh fault_watch.sh            # finds nfsu2*/nfsmw* by name
#   sh fault_watch.sh <pid>
#
# Columns: time, major faults of the process in the last second, swap pages read in and written out
# system-wide in the last second (/proc/vmstat pswpin/pswpout), swap in use (MB), free memory (MB).
# Read: majflt and pswpin should stay at ~0 while driving. Non-zero during a race means pages come back
# from the SD card (swapfile or evicted file pages): hitches the frame profiler will not explain.
# Read-only: it changes nothing on the system.

pid="$1"
if [ -z "$pid" ]; then
  pid=$(pgrep -f 'nfsu2.*aarch64|nfsmw.*aarch64' | head -n 1)
fi
if [ -z "$pid" ] || [ ! -r "/proc/$pid/stat" ]; then
  echo "usage: $0 <pid>   (no running nfsu2/nfsmw process found)" >&2
  exit 1
fi

majflt() { sed 's/^.*) //' "/proc/$pid/stat" | awk '{print $10}'; }   # field 12 of stat, after the comm
vm() { awk -v k="$1" '$1 == k {print $2}' /proc/vmstat; }
mem() { awk -v k="$1:" '$1 == k {print int($2 / 1024)}' /proc/meminfo; }

echo "pid $pid: $(tr '\0' ' ' < "/proc/$pid/cmdline" | cut -c1-80)"
echo "time      majflt/s  swapin/s  swapout/s  swap_used_MB  free_MB"
m0=$(majflt); i0=$(vm pswpin); o0=$(vm pswpout)
while [ -r "/proc/$pid/stat" ]; do
  sleep 1
  [ -r "/proc/$pid/stat" ] || break
  m1=$(majflt); i1=$(vm pswpin); o1=$(vm pswpout)
  used=$(( $(mem SwapTotal) - $(mem SwapFree) ))
  printf '%s  %8d  %8d  %9d  %12d  %7d\n' "$(date +%H:%M:%S)" $((m1 - m0)) $((i1 - i0)) $((o1 - o0)) "$used" "$(mem MemAvailable)"
  m0=$m1; i0=$i1; o0=$o1
done
echo "process $pid ended"
