#!/usr/bin/env bash
# Bật/tắt ba server Finora (database, backend, frontend).
#   ./run.sh --start [--refresh]   chạy nền, log ở var/services.log
#   ./run.sh --stop
# Đổi cổng bằng FINORA_DB_PORT, FINORA_API_PORT, FINORA_WEB_PORT.
set -u
cd "$(dirname "$0")" || exit 1

DB_PORT=${FINORA_DB_PORT:-8100}
API_PORT=${FINORA_API_PORT:-8000}
WEB_PORT=${FINORA_WEB_PORT:-8080}
LOG=var/services.log

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) WINDOWS=1 ;;
  *) WINDOWS=0 ;;
esac

# PID đang LISTEN trên cổng $1
listener() {
  if [ "$WINDOWS" = 1 ]; then
    netstat -ano | tr -d '\r' | awk -v port=":$1\$" '$1 == "TCP" && $2 ~ port && $4 == "LISTENING" { print $5 }' | sort -u
  else
    lsof -ti "tcp:$1" -sTCP:LISTEN 2>/dev/null
  fi
}

program() {
  if [ "$WINDOWS" = 1 ]; then
    tasklist //FI "PID eq $1" //FO CSV //NH 2>/dev/null | head -n 1 | cut -d'"' -f2
  else
    ps -o comm= -p "$1"
  fi
}

start() {
  local port
  for port in "$DB_PORT" "$API_PORT" "$WEB_PORT"; do
    if [ -n "$(listener "$port")" ]; then
      echo "Cổng $port đang có chương trình chạy. Tắt trước: ./run.sh --stop"
      exit 1
    fi
  done
  local python
  python=$(command -v python || command -v python3) || { echo "Không tìm thấy Python."; exit 1; }
  mkdir -p var
  nohup "$python" -B scripts/run_services.py "$@" >"$LOG" 2>&1 &
  local runner=$!
  echo "Đang khởi động (lần đầu có thể mất khoảng một phút)..."
  while kill -0 "$runner" 2>/dev/null; do
    if grep -q "Finora ready" "$LOG"; then
      echo "Đã chạy: http://127.0.0.1:$WEB_PORT/   (log: $LOG)"
      return 0
    fi
    sleep 1
  done
  echo "Khởi động thất bại. Log:"
  tail -n 20 "$LOG"
  exit 1
}

stop() {
  local port pid name found=0 failed=0
  for port in "$WEB_PORT" "$API_PORT" "$DB_PORT"; do
    for pid in $(listener "$port"); do
      name=$(program "$pid")
      # Chỉ tắt server của Finora (python, node), không đụng chương trình khác đang giữ cổng.
      case "${name,,}" in
        *python*|*node*) ;;
        *) echo "Cổng $port do '$name' (PID $pid) giữ, không tắt."; failed=1; continue ;;
      esac
      if [ "$WINDOWS" = 1 ]; then taskkill //PID "$pid" //F >/dev/null 2>&1; else kill "$pid"; fi
      echo "Đã tắt cổng $port (PID $pid)."
      found=1
    done
  done
  [ "$found" = 0 ] && [ "$failed" = 0 ] && echo "Không có server nào đang chạy."
  return "$failed"
}

case "${1:-}" in
  --start) shift; start "$@" ;;
  --stop) stop ;;
  *) echo "Cách dùng: ./run.sh --start [--refresh] | --stop"; exit 2 ;;
esac
