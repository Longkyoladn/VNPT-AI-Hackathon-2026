#!/bin/bash
# selftest: kiểm tra trong image, gateway giả, không cần mạng | track2 ...: lệnh của kit (gắn kit vào container) | lệnh khác: chạy nguyên văn
set -euo pipefail
case "${1:-selftest}" in
  selftest)
    python -c "import bengbeng, harbor, openai; from bengbeng.agent import HarnessAgent as A; print('harness', bengbeng.__version__, '| openai', openai.__version__, '|', A.name())"
    cd /opt/harness && exec python -W ignore -m unittest tests.test_llm tests.test_verdict tests.test_agent tests.test_v3 ;;
  track2)
    kit="${KIT_DIR:-$PWD}"
    [ -f "$kit/track2/cli.py" ] || { echo "Không thấy kit ở $kit: gắn thư mục kit của BTC vào container (xem docs/README.md) hoặc đặt KIT_DIR" >&2; exit 2; }
    shift; cd "$kit"; PYTHONPATH="/opt/harness:$kit" exec python -c "import sys; from track2.cli import main; sys.argv[0] = 'track2'; sys.exit(main())" "$@" ;;
  *) exec "$@" ;;
esac
