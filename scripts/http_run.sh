#!/bin/bash

set -e
# 导出环境变量

WORK_DIR="${COZE_WORKSPACE_PATH:-.}"
PORT=${PORT:-5000}

# 将项目根目录添加到 PYTHONPATH
export PYTHONPATH="${WORK_DIR}:${WORK_DIR}/src:${PYTHONPATH}"

usage() {
  echo "用法: $0 -p <端口>"
  echo "示例: $0 -p 5000"
}

while getopts "p:h" opt; do
  case "$opt" in
    p)
      PORT="$OPTARG"
      ;;
    h)
      usage
      exit 0
      ;;
    \?)
      echo "无效选项: -$OPTARG"
      usage
      exit 1
      ;;
  esac
done

# 切换到工作目录
cd ${WORK_DIR}

# 启动FastAPI应用
python -m uvicorn src.api.sentiment.app:app --host 0.0.0.0 --port ${PORT}
