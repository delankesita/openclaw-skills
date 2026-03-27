#!/bin/bash
cd /workspace/projects/workspace/skills/hot-tracker/scripts
LOG_FILE="/workspace/projects/workspace/logs/hot_tracker.log"
mkdir -p "$(dirname $LOG_FILE)"
echo "========================================" >> "$LOG_FILE"
echo "$(date '+%Y-%m-%d %H:%M:%S') 开始执行" >> "$LOG_FILE"
/usr/bin/python3 /workspace/projects/workspace/skills/hot-tracker/scripts/daily_hot_task.py >> "$LOG_FILE" 2>&1
echo "$(date '+%Y-%m-%d %H:%M:%S') 执行完成" >> "$LOG_FILE"
