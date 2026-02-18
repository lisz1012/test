#!/bin/bash
# 使用项目虚拟环境运行 nanobanana_image.py（已安装 requests）
cd "$(dirname "$0")"
.venv/bin/python nanobanana_image.py "$@"
