#!/bin/bash
# Zeabur启动脚本
uvicorn server:app --host 0.0.0.0 --port ${PORT:-8000}
