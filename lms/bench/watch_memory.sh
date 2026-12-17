#!/bin/sh
# Every 2 s: the llm container's memory, the server's available memory and swap use (one line each). Stop with kill.
# usage: watch_memory.sh agentic-se-llm-1 /root/bench/memory.log
C=${1:-agentic-se-llm-1}; OUT=${2:-/root/bench/memory.log}
while true; do
  M=$(docker stats --no-stream --format '{{.MemUsage}}' "$C" 2>/dev/null | cut -d/ -f1 | tr -d ' ')
  A=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo); S=$(awk '/SwapTotal/ {t=$2} /SwapFree/ {f=$2} END {print int((t-f)/1024)}' /proc/meminfo)
  O=$(docker inspect -f '{{.State.OOMKilled}} {{.RestartCount}}' "$C" 2>/dev/null)
  echo "$(date +%T) llm=$M avail_mib=$A swap_used_mib=$S oom_restarts=$O" >> "$OUT"
  sleep 2
done
