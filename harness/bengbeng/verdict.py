"""Đọc lời người soát độc lập thành một trong ba kết luận: "ok", "doubts", "unclear".

Người soát được dặn trả đúng chữ OK khi không chứng minh được lỗi nào, hoặc mỗi lỗi một dòng. Model không phải lúc nào cũng theo.
Chỉ nhận là sạch khi có tín hiệu sạch rõ ràng và không kèm điều gì trái lại; câu lạ thì là "unclear", không bao giờ thành sạch.
"unclear" không phải là một lỗi: lời của người soát được chuyển nguyên văn kèm dặn không sửa gì chỉ vì nó, và model tự soát lại đúng một lần.
"""
import re
import unicodedata

# Mọi mẫu chạy trên chữ thường đã bỏ dấu, nên câu có dấu và không dấu được đọc như nhau.
_BAD = (r"sai sot|sai lech|sai|loi|van de|thieu|thua|bi lap|lap lai|trung lap|nham|bo sot|khac biet|vi pham|bat thuong"
        r"|problems?|errors?|mistakes?|issues?|wrong|missing|incorrect|mismatch(?:es)?|discrepanc(?:y|ies)|duplicates?|omissions?|extra|violations?|inconsistenc(?:y|ies)|defects?|deviations?")
_NOT = re.compile(                                                            # "không thấy lỗi nào", "no provable errors", "nothing is wrong"
    rf"\b(?:khong|ko|chang|chua)\s+(?:(?:co|thay|phat hien|tim thay|tim ra|ghi nhan|con|bi|he|chung minh duoc|them|duoc|bat ky|bat cu|mot|diem|muc|dong|cho|dieu|gi)\s+)*(?:{_BAD}|gi (?:sai|bat thuong))(?:\s*(?:,|hay|hoac|va|/)\s*(?:khong\s+)?(?:{_BAD}))*(?:\s+(?:nao|gi|ca))*"
    rf"|\b(?:no|zero|0|without(?: any)?|free of|not any|nothing(?: (?:is|was|seems|looks|appears))?|none(?: of [\w ]{{1,30}}?)?(?: (?:is|are|was|were))?|(?:can ?not|can't|could not|couldn't|did not|didn't|do not|don't|unable to|failed to) (?:find|see|prove|identify|spot|detect|show)(?: any(?:thing)?| a)?)"
    rf"\s+(?:(?:provabl[ey]|obvious|clear|clearly|other|further|real|actual|material|such|that is|to be)\s+)*(?:{_BAD})(?:\s*(?:,|or|and|/|nor)\s*(?:no\s+)?(?:{_BAD}))*(?:\s+(?:records?|rows?|items?|entries|values?|fields?))?")
_STRONG = re.compile(r"\b(?:sai|nham|phai la|dang le|le ra|dung ra|nhung|tuy nhien|ngoai tru|khong (?:khop|dung|chinh xac|hop le|dat|giong)|chua (?:khop|dung|chinh xac|dat|ghi|luu|duyet|xu ly|lap|gui|cap nhat|sua)"
                     r"|wrong|incorrect|should|expected|but|however|except|instead|does not|doesn't|did not|didn't|is not|isn't|are not|aren't|was not|wasn't|were not|not (?:match|equal|correct|valid|updated|saved|sent)|differs?|fails?|failed|never)\b|!=|≠")
_WEAK = re.compile(rf"\b(?:{_BAD}|trung(?! (?:khop|binh|tam|uong|thuc|hoc|gian|quoc))|chi co|con lai|omitted|forgot(?:ten)?|absent|twice|hai lan|2 lan|only)\b")
_UNSURE = re.compile(r"\b(?:khong (?:du|co du|the|ro|chac|biet|xac dinh|xac minh|kiem tra|doi chieu|ket luan|nhin thay|thay (?:du lieu|nguon|tai lieu|bang))|chua (?:du|the|ro|chac|xac dinh|xac minh|kiem|ket luan|biet)|thieu (?:du lieu|thong tin|can cu|nguon|chung cu)|can (?:them|kiem tra|xem) "
                     r"|can ?not|can't|could not|couldn't|unable|insufficient|not enough|inconclusive|unclear|unsure|uncertain|unverified|unknown|not (?:visible|shown|provided|available|possible|sure)|impossible to|undetermined)\b")
_GOOD = re.compile(r"\b(?:ok(?:ay|e)?|correct(?:ly)?|match(?:es|ed)?|valid|consistent|accurate|holds?|agrees?|passe[sd]|fine|clean|no problem found)\b")
_GOOD_VI = re.compile(r"\b(?:đúng|chính xác|khớp|hợp lệ|đạt yêu cầu|ổn)\b")        # xét trên chữ có dấu: "dùng", "danh sách" bỏ dấu sẽ thành "đúng", "sạch"
_GOOD_BARE = re.compile(r"\b(?:dung|chinh xac|khop|hop le|dat yeu cau)\b")            # cả câu trả lời viết không dấu
_ITEM = re.compile(r"^\s*(?:[-*•–—+]|\(?\d{1,3}[.)])\s+|^\s*\|")


def _plain(s: str) -> str:
    s = unicodedata.normalize("NFD", unicodedata.normalize("NFC", s).lower().replace("đ", "d").replace("’", "'"))
    return re.sub(r"[*_`#>\"“”]", "", "".join(c for c in s if not unicodedata.combining(c)))


def read(out: str) -> str:
    out = out.strip()
    if re.fullmatch(r"\W*ok(?:ay)?\W*", out, re.I):
        return "ok"
    good = unsure = False
    out = unicodedata.normalize("NFC", out)
    accents = any(ord(c) > 0xBF and c.isalpha() for c in out)
    for raw in re.split(r"\n+|(?<=[.!?;])\s+(?=\S)", out):
        item, s = bool(_ITEM.match(raw)), _plain(raw)
        s = re.sub(r"^\s*(?:[-*•–—+]|\(?\d{1,3}[.)])\s+", "", s)
        if not re.search(r"\w", s) or re.fullmatch(r"[\s|:-]*", s):
            continue
        s, cleared = _NOT.subn(" ~ ", s)                                      # lời phủ định lỗi là tín hiệu sạch, bỏ ra trước khi dò lỗi
        lack = _UNSURE.search(s)
        rest = _UNSURE.sub(" ", s)
        ok = bool(cleared or _GOOD.search(s) or (_GOOD_VI.search(raw.lower()) if accents else _GOOD_BARE.search(s)))
        if _STRONG.search(rest) or _WEAK.search(rest) and not ok and not lack:
            return "doubts"
        if lack:
            unsure = True
        elif ok:
            good = True
        elif item and not raw.lstrip().startswith("|"):                       # một dòng trong danh sách mà không nói sạch: theo quy ước là một lỗi
            return "doubts"
        elif not s.rstrip().endswith(":"):                                    # câu không đọc ra được: có thể là một lỗi nói bằng lời lạ
            unsure = True
    return "unclear" if unsure or not good else "ok"
