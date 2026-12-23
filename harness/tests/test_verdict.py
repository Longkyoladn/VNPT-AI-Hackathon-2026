"""Đọc lời người soát và chặn cài gói nặng."""
import unittest

from bengbeng import guard, verdict

OK = ["OK", "ok.", "**OK**", "Okay", "OK\n", "Không có lỗi nào.", "Không phát hiện sai sót.", "Khong co loi nao", "No provable errors found.", "Nothing is provably wrong.", "OK. All records match the source rows.",
      "Tất cả giá trị đều đúng.", "Mọi dòng trùng khớp với nguồn.", "I could not find any mistakes. OK", "OK - không thiếu, không thừa.", "Everything is correct.", "Tat ca deu dung.", "- DM-1: đúng\n- DM-2: đúng\nOK"]
DOUBTS = ["Sai số tiền.", "Đã ghi trùng hai lần.", "Sai so tien.", "Da ghi trung hai lan.", "- KH-1: is 5, should be 6, because Điều 2", "1. DM-5 thiếu mã lý do", "OK, nhưng DM-7 phải là TH02", "OK overall, but the total is wrong.",
          "| Mã | Có | Đúng |\n|---|---|---|\n| KH-2 | 5 | sai, phải là 6 |", "Không khớp với Điều 4.", "The value for HD-3 should be 1200.", "Thiếu bản ghi HD-9.", "Tổng tiền chưa đúng.", "HD-3 không đúng ngày.",
          "Không có lỗi định dạng. Tuy nhiên KH-3 bị ghi nhầm ngày.", "There is a duplicate row for B-12.", "- Phiếu 7: ngày 12/03", "No errors in the dates. The amount of row 4 is incorrect.", "Báo cáo ghi thừa một dòng."]
UNCLEAR = ["Không đủ dữ liệu để kết luận.", "Khong du du lieu de ket luan", "", "   ", "I cannot verify the totals from the material.", "Chưa thể xác minh các giá trị.", "Tôi đã xem trạng thái cuối.", "Material is insufficient.",
           "OK cho phần đã thấy, không thể kiểm tra phần còn thiếu ảnh.", "Let me check each record", "Tệp có 31 dòng, danh sách nguồn 30.", "Dòng 4 dùng mức cũ.", "OK for most rows. Row 8 uses the old rate."]


class VerdictTest(unittest.TestCase):
    def test_samples(self):
        for want, group in (("ok", OK), ("doubts", DOUBTS), ("unclear", UNCLEAR)):
            for s in group:
                with self.subTest(s):
                    self.assertEqual(verdict.read(s), want)


class GuardTest(unittest.TestCase):
    def test_refused(self):
        for s in ("pip install easyocr", "cd /tmp && pip3 install -q torch==2.1 --index-url x", "apt-get update; apt-get install -y tesseract-ocr tesseract-ocr-vie", "python3 -m pip install 'transformers[torch]'", "sudo apt install -y tesseract-ocr",
                  "PIP_NO_CACHE_DIR=1 pip install pytesseract", "timeout 60 pip install paddleocr || true", "if ! which x; then pip install easyocr; fi", "pip install \\\n  openpyxl \\\n  torch",
                  "python3 - <<'E'\nimport subprocess,sys\nsubprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'easyocr'])\nE", "(pip install torch) &"):
            with self.subTest(s):
                self.assertIn("not run", guard.heavy_install(s))

    def test_allowed(self):
        for s in ("pip list | grep torch", "pip show easyocr", "grep -rn 'pip install torch' /app/files", "which tesseract; tesseract --version", "echo 'cần pip install torch'", "cat torch.md", "pip install python-docx", "apt-get install -y poppler-utils",
                  "python3 -c \"import torch\"", "ls /app/files/tesseract-ocr", "apt-cache policy tesseract-ocr", "cat > note.txt <<'E'\nKhông được cài easyocr\nE", "pip install -r requirements.txt", "git log --grep=torch"):
            with self.subTest(s):
                self.assertEqual(guard.heavy_install(s), "")


if __name__ == "__main__":
    unittest.main()
