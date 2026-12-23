"""Chặn sớm lệnh cài thư viện OCR và học máy nặng: mất nhiều phút trong 600 giây, trong khi harness đã có `view` và `read_pages`.

Đây là cách tiết kiệm thời gian của đội, không phải ranh giới bảo mật: chỉ nhìn các lệnh đứng ở vị trí lệnh, không dò chữ trong chuỗi hay trong tệp.
"""
import re

HEAVY = {"easyocr", "pytesseract", "tesseract", "tesseract-ocr", "tesserocr", "ocrmypdf", "paddleocr", "paddlepaddle", "paddlepaddle-gpu", "rapidocr", "rapidocr-onnxruntime", "python-doctr", "surya-ocr", "keras-ocr", "vietocr",
         "torch", "torchvision", "torchaudio", "tensorflow", "tensorflow-cpu", "keras", "transformers", "ultralytics", "detectron2", "jax", "onnxruntime", "onnxruntime-gpu", "sentence-transformers", "docling", "marker-pdf", "unstructured"}
_PRE = r"(?:(?:sudo|exec|nohup|time|command|env|nice|then|do|else|if|!)\s+|timeout\s+(?:-\S+\s+)*\S+\s+|[A-Za-z_]\w*=\S*\s+)*"
_PIP = re.compile(rf"^\W*{_PRE}(?:(?:\S*/)?python[\d.]*\s+-m\s+)?(?:\S*/)?(?:pip[\d.]*|pipx|uv(?:\s+pip)?)\s+(?:-\S+\s+)*(?:install|add|download)\s+(.*)$")
_APT = re.compile(rf"^\W*{_PRE}(?:\S*/)?(?:apt|apt-get|aptitude|conda|mamba)\s+(?:-\S+\s+)*install\s+(.*)$")
_PY = re.compile(r"""["'](?:pip[\d.]*|apt|apt-get)["']\s*,\s*(?:["']-[^"']*["']\s*,\s*)*["']install["']\s*,([^\])]*)""")          # subprocess.run([... "pip", "install", "torch"])


def heavy_install(script: str) -> str:
    """Trả lời nhắn cho model nếu lệnh cài một gói nặng, chuỗi rỗng nếu không. Khi chặn thì cả đoạn lệnh chưa chạy gì."""
    s, found = re.sub(r"\\\n", " ", script), []
    for line in s.split("\n"):
        for part in re.split(r"&&|\|\||[;|&(){}]|\$\(|`", line):
            m = _PIP.match(part) or _APT.match(part)
            if m:
                found += m[1].split()
    for m in _PY.finditer(s):
        found += re.findall(r"""["']([^"']+)["']""", m[1])
    hit = sorted({n for n in (re.split(r"[<>=!~\[;@]", w.strip("\"'"))[0].lower().replace("_", "-") for w in found) if n in HEAVY or n.startswith("tesseract-ocr")})
    if not hit:
        return ""
    return (f"[not run: installing {', '.join(hit)} takes minutes of the 600 seconds, so the harness refuses it; nothing in this script was executed. "
            "To read pictures or scanned pages use the read_pages tool (many pages, returns text) or view (look yourself, crop to enlarge). Run the rest of the script without that installation.]")
