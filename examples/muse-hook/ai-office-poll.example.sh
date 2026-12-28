#!/usr/bin/env bash
# Script poll mẫu cho nhân viên Muse trong văn phòng AI.
#
# Biến môi trường cần đặt ở môi trường chạy thật (không commit giá trị
# thật vào template):
#   AGENT_NAME       Mã nhân viên, ví dụ BUILD-01
#   OFFICE_BASE_URL  Địa chỉ office server trên tailnet,
#                    ví dụ http://<office-tailnet-ip>:5050
#   OFFICE_PROXY     (tùy chọn) Egress proxy có cổng tunnel cho tailnet
#   STATE_DIR        (tùy chọn) Thư mục lưu state của hook
#
# Đầu ra: một dòng JSON. Đánh thức worker cho task open giao đúng agent,
# hoặc đánh thức reviewer cho task review giao đúng reviewer; ngược lại
# {"wake":false}. Lớp hook của Muse đọc payload task để đánh thức agent.
# Yêu cầu: bash, curl, jq.
set -euo pipefail

: "${AGENT_NAME:?Thiếu AGENT_NAME}"
: "${OFFICE_BASE_URL:?Thiếu OFFICE_BASE_URL}"
STATE_DIR="${STATE_DIR:-/tmp/ai-office-hook-$AGENT_NAME}"
mkdir -p "$STATE_DIR"

now="$(date +%s)"
last_id_file="$STATE_DIR/last-event-id"
heartbeat_file="$STATE_DIR/last-heartbeat"
sweep_file="$STATE_DIR/last-task-sweep"
seen_file="$STATE_DIR/seen-open-tasks.json"

office_curl() {
  if [[ -n "${OFFICE_PROXY:-}" ]]; then
    curl --fail --silent --show-error -x "$OFFICE_PROXY" "$@"
  else
    curl --fail --silent --show-error "$@"
  fi
}

read_epoch() {
  local value=0
  if [[ -f "$1" ]]; then
    value="$(cat "$1" 2>/dev/null || echo 0)"
  fi
  if [[ "$value" =~ ^[0-9]+$ ]]; then
    printf '%s' "$value"
  else
    printf '0'
  fi
}

fetch_tasks() {
  office_curl --max-time 15 "$OFFICE_BASE_URL/api/tasks"
}

# Heartbeat mỗi 600 giây, trạng thái idle/doing đúng thực tế bảng việc.
if (( now - $(read_epoch "$heartbeat_file") >= 600 )); then
  status="idle"
  if tasks_now="$(fetch_tasks 2>/dev/null)"; then
    if printf '%s' "$tasks_now" | jq -e \
      --arg agent "$AGENT_NAME" \
      '[.tasks[] | select(.assignee == $agent and .status == "doing")] | length > 0' \
      >/dev/null; then
      status="doing"
    fi
  fi
  if office_curl --max-time 15 -X POST "$OFFICE_BASE_URL/api/agents/heartbeat" \
    -H 'Content-Type: application/json' \
    -d "{\"name\":\"$AGENT_NAME\",\"status\":\"$status\"}" >/dev/null; then
    printf '%s' "$now" > "$heartbeat_file"
  fi
fi

# Long-poll sự kiện: giữ kết nối tối đa 25 giây, mốc since là activity
# id cuối đã thấy. Lần chạy đầu chưa có mốc thì chỉ lấy mốc hiện tại.
last_id="$(read_epoch "$last_id_file")"
if (( last_id > 0 )); then
  events_url="$OFFICE_BASE_URL/api/events?since=$last_id&timeout=25&agent=$AGENT_NAME"
else
  events_url="$OFFICE_BASE_URL/api/events?timeout=1&agent=$AGENT_NAME"
fi

if ! events_response="$(office_curl --max-time 35 "$events_url")"; then
  printf '{"wake":false,"error":"events_fetch_failed","agent":"%s"}\n' "$AGENT_NAME"
  exit 0
fi
now="$(date +%s)"

need_count="$(printf '%s' "$events_response" | jq '(.need // []) | length')"
has_task_activity="$(printf '%s' "$events_response" | jq \
  '[.events[]? | select((.type // .action // "") | startswith("task_"))] | length')"
new_last_id="$(printf '%s' "$events_response" | jq \
  --argjson old "$last_id" '[($old), (.last_id // 0), (.events[]?.id // 0)] | max')"
printf '%s' "$new_last_id" > "$last_id_file"

# Rà soát bảng việc mỗi 300 giây, và ngay khi long-poll báo need hoặc
# có event task, để không sót việc nếu long-poll đứt.
if (( need_count == 0 && has_task_activity == 0 \
  && now - $(read_epoch "$sweep_file") < 300 )); then
  printf '{"wake":false,"agent":"%s","last_id":%s}\n' "$AGENT_NAME" "$new_last_id"
  exit 0
fi

if ! tasks="$(fetch_tasks)"; then
  printf '{"wake":false,"error":"tasks_fetch_failed","agent":"%s"}\n' "$AGENT_NAME"
  exit 0
fi
printf '%s' "$now" > "$sweep_file"

# Đánh thức việc open mới giao cho worker; đánh thức task review giao
# cho reviewer. Việc chưa xử lý được nhắc lại sau 600 giây.
seen_json='{}'
if [[ -f "$seen_file" ]]; then
  seen_json="$(cat "$seen_file" 2>/dev/null || echo '{}')"
fi
wake_json="$(printf '%s' "$tasks" | jq -c \
  --arg agent "$AGENT_NAME" --argjson seen "$seen_json" --argjson now "$now" \
  '[.tasks[]
    | select((.assignee == $agent and .status == "open")
             or (.reviewer == $agent and .status == "review"))
    | select(($seen[((.id | tostring) + ":" + .status)] // 0) == 0
             or ($now - ($seen[((.id | tostring) + ":" + .status)] // 0)) >= 600)
    | {id, title, created_by, created_at, status, reviewer,
       review_decision, review_result}]')"

if [[ "$(printf '%s' "$wake_json" | jq 'length')" -gt 0 ]]; then
  printf '%s' "$seen_json" | jq -c \
    --argjson wake "$wake_json" --argjson now "$now" \
    'reduce $wake[] as $t (.; .[(($t.id | tostring) + ":" + $t.status)] = $now)' > "$seen_file"
  printf '%s' "$wake_json" | jq -c \
    --arg agent "$AGENT_NAME" --argjson last_id "$new_last_id" \
    '{wake: true, agent: $agent, tasks: ., last_id: $last_id}'
else
  printf '{"wake":false,"agent":"%s","last_id":%s}\n' "$AGENT_NAME" "$new_last_id"
fi
