#!/bin/bash
# Chạy trong image nền của BTC, không mạng: chép helper vào đúng chỗ harness dùng rồi chạy box_test.py
mkdir -p /tmp/.hx /tmp/w /app/output && cp /h/bengbeng/box/*.* /tmp/.hx/
export PYTHONPATH=/tmp/.hx:/tmp/.hx/openpyxl.pyz PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
f=$(grep -lE "^class ${1%%.*}\b" /h/tests/box_test*.py 2>/dev/null | head -1)          # lớp kiểm thử nằm ở tệp nào thì chạy tệp đó
exec python3 -W ignore "${f:-/h/tests/box_test.py}" "$@"
