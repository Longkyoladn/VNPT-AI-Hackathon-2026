#!/bin/bash
# Chạy trong image nền của BTC, không mạng: chép helper vào đúng chỗ harness dùng rồi chạy box_test.py
mkdir -p /tmp/.hx /tmp/w /app/output && cp /h/bengbeng/box/* /tmp/.hx/
export PYTHONPATH=/tmp/.hx:/tmp/.hx/openpyxl.pyz PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
exec python3 -W ignore /h/tests/box_test.py "$@"
