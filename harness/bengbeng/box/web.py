"""HTTP client that behaves like a browser, for admin sites (server-rendered HTML or JSON-backed single-page apps).

from web import *
p = get("/path?x=1")      p.text (compact text with links, tables, forms)  p.tables  p.forms  p.links  p.json  p.html
rows = crawl("/path")     rows of a paginated list as dicts (HTML table, or JSON {items, next...}); "_href" = row link; the rest of the page goes to stderr
recs = details(rows)      opens every row's page: each row dict plus "text", "fields", "tables", "files" (JSON API: details(rows, "/api/x/{id}"))
submit(p.forms[0], {"field": "value"}, button="Lưu")   sends every current field value plus your changes; dry=True sends nothing and returns the request
post_json("/api/x", {...})     download("/files/a.pdf", "/tmp/w/a.pdf")
"""
import concurrent.futures as cf, html.parser, http.client, json, os, pickle, re, sys, time, urllib.error, urllib.parse, urllib.request

STATE = "/tmp/.hx/web.json"
LEDGER = "/tmp/.hx/writes.jsonl"
VOID = {"input", "br", "img", "meta", "link", "hr", "col", "source", "wbr", "frame", "area"}
BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "tr", "table", "form", "section", "main", "header", "footer", "nav", "aside", "ul", "ol", "li",
         "pre", "blockquote", "dl", "dt", "fieldset", "article", "label", "option", "thead", "tbody"}
try:
    _S = json.load(open(STATE))
except Exception:
    _S = {"base": "", "cookie": ""}


def config(base, cookie=""):
    _S.update(base=base, cookie=cookie)
    os.makedirs("/tmp/w", exist_ok=True)
    json.dump(_S, open(STATE, "w"))
    if cookie:                                                                # curl trong container cũng dùng sẵn phiên này
        open(os.path.dirname(STATE) + "/.curlrc", "w").write(f'header = "Cookie: {cookie}"\n')


class Node:
    def __init__(self, tag, attrs=(), parent=None):
        self.tag, self.attrs, self.kids, self.parent = tag, {k: (v if v is not None else "") for k, v in attrs}, [], parent

    def walk(self):
        yield self
        for k in self.kids:
            if isinstance(k, Node):
                yield from k.walk()

    def find(self, *tags):
        return [n for n in self.walk() if n.tag in tags and n is not self]


class _P(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("root")

    def handle_starttag(self, tag, attrs):
        if tag in ("tr", "td", "th", "li", "option", "dt", "dd"):           # thẻ có thể không đóng
            stop = {"tr": ("table", "tbody", "thead"), "td": ("tr",), "th": ("tr",), "li": ("ul", "ol"), "option": ("select",), "dt": ("dl",), "dd": ("dl",)}[tag]
            n = self.cur
            while n.parent and n.tag not in stop and n.tag not in ("table", "form", "div"):
                if n.tag == tag or (tag in ("td", "th") and n.tag in ("td", "th")) or (tag in ("dt", "dd") and n.tag in ("dt", "dd")):
                    self.cur = n.parent
                    break
                n = n.parent
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n and n.tag != tag:
            n = n.parent
        if n and n.parent:
            self.cur = n.parent

    def handle_data(self, d):
        self.cur.kids.append(d)


def _value(n):
    if n.tag == "select":
        o = n.find("option")
        s = [x for x in o if "selected" in x.attrs] or ([] if "multiple" in n.attrs else o[:1])
        return s[0].attrs.get("value", _plain(s[0])) if s else ""
    if n.tag == "textarea":
        return "".join(k for k in n.kids if isinstance(k, str)).removeprefix("\n")
    return n.attrs.get("value", "on" if n.attrs.get("type") in ("checkbox", "radio") else "")


def _render(n, show_links=True):
    if isinstance(n, str):
        return re.sub(r"\s+", " ", n)
    t = n.tag
    if t in ("script", "style", "title", "head", "noscript", "svg"):
        return ""
    if t == "br":
        return "\n"
    if t == "input":
        ty = n.attrs.get("type", "text")
        if ty == "hidden":
            return ""
        if ty in ("submit", "button"):
            return f"<{n.attrs.get('value', 'Submit')}>"
        if ty in ("checkbox", "radio"):
            return f"({'x' if 'checked' in n.attrs else ' '}){{{n.attrs.get('name', '')}={_value(n)}}}"
        return f"{{{n.attrs.get('name', '')}={_value(n)}}}"
    if t == "select":
        ops = [(o.attrs.get("value", _plain(o)), _plain(o)) for o in n.find("option")]
        lab = "/".join(v if v == l else f"{v}:{l}" for v, l in ops[:25])
        return f"{{{n.attrs.get('name', '')}={_value(n)} of {lab}}}"
    if t == "textarea":
        return f"{{{n.attrs.get('name', '')}={_value(n)}}}"
    if t == "pre":
        return "\n" + "".join(k if isinstance(k, str) else _render(k) for k in n.kids) + "\n"
    if t == "img":
        return f"[img {n.attrs.get('alt', '')}]({n.attrs.get('src', '')[:120]})"
    if t in ("frame", "iframe") and n.attrs.get("src") and show_links:       # trang kiểu cũ đặt cả nội dung trong khung
        return f"\n[frame {n.attrs.get('name', '')}]({n.attrs['src']})\n"
    body = "".join(_render(k, show_links) for k in n.kids)
    if t == "a":
        h = n.attrs.get("href", "")
        return f"[{body.strip()}]({h})" if show_links and h and not h.startswith("javascript") else body
    if t == "button":
        return f"<{body.strip()}>"
    if t in ("td", "th"):
        return body.strip().replace("\n", " ")
    if t == "tr":
        return "\n" + " | ".join(_render(k, show_links) for k in n.kids if isinstance(k, Node)) + "\n"
    if t == "dt":
        return "\n" + body.strip() + ": "
    if t == "dd":
        return body.strip() + "\n"
    if t in BLOCK:
        return "\n" + body + "\n"
    if t in ("span", "b", "strong", "em", "i", "small") and body and not body.endswith(" "):
        return body + ("" if t in ("b", "strong", "em", "i") else " ")
    return body


def _tidy(s):
    s = re.sub(r"[ \t\xa0]+", " ", s)
    s = re.sub(r" ?\n[ \n]*", "\n", s)
    return s.strip()


def _plain(n):
    s = "".join(_render(k, False) for k in n.kids) if n.tag in ("td", "th", "tr") else _render(n, False)
    return _tidy(s.replace("\n", " "))


def _cell(n):
    f = [x for x in n.find("input", "select", "textarea") if x.attrs.get("type") not in ("hidden", "submit", "button")]
    if f and not _tidy("".join(k for x in n.walk() for k in x.kids if isinstance(k, str) and x.tag not in ("option", "button", "textarea"))):
        return " ".join(_value(x) for x in f)
    return _plain(n)


class Form:
    def __init__(self, n, url):
        self.method = n.attrs.get("method", "get").lower()
        self.action = urllib.parse.urljoin(url, n.attrs.get("action") or url)
        self.enctype = n.attrs.get("enctype", "")
        self.fields, self.options, self.buttons, self.uploads, self.targets = {}, {}, [], [], {}
        for x in n.find("input", "select", "textarea", "button"):
            name, ty = x.attrs.get("name"), x.attrs.get("type", "submit" if x.tag == "button" else "text")
            if x.tag == "button" or ty in ("submit", "image"):
                if ty not in ("reset", "button"):
                    if x.attrs.get("formaction") or x.attrs.get("formmethod"):       # nút có địa chỉ gửi riêng
                        self.targets[len(self.buttons)] = (urllib.parse.urljoin(url, x.attrs.get("formaction") or self.action), x.attrs.get("formmethod", self.method).lower())
                    self.buttons.append((name, x.attrs.get("value", ""), _tidy("".join(_render(k, False) for k in x.kids)) if x.tag == "button" else x.attrs.get("value", "")))
                continue
            if not name or "disabled" in x.attrs:
                continue
            if ty == "file":
                self.uploads.append(name)
            if x.tag == "select":
                self.options[name] = [(o.attrs.get("value", _plain(o)), _plain(o)) for o in x.find("option")]
                if "multiple" in x.attrs:                                    # giữ mọi lựa chọn đang có, như trình duyệt; không chọn gì thì không gửi trường này
                    for o in x.find("option"):
                        if "selected" in o.attrs:
                            self._add(name, o.attrs.get("value", _plain(o)))
                    continue
            if ty in ("checkbox", "radio"):
                self.options.setdefault(name, []).append((_value(x), ""))
                if "checked" in x.attrs:
                    self._add(name, _value(x))
                continue
            self._add(name, _value(x))

    def _add(self, k, v):
        if k in self.fields:
            old = self.fields[k]
            self.fields[k] = (old if isinstance(old, list) else [old]) + [v]
        else:
            self.fields[k] = v

    def __repr__(self):
        f = {k: v for k, v in list(self.fields.items())[:30]}
        more = f" ... +{len(self.fields) - 30} fields" if len(self.fields) > 30 else ""
        o = {k: [v if v == l or not l else f"{v}:{l}" for v, l in x[:12]] for k, x in list(self.options.items())[:6]}
        up = f" file_fields={self.uploads}" if self.uploads else ""
        return f"Form({self.method.upper()} {self.action} fields={f}{more}{up} options={o} buttons={[b[2] or b[1] for b in self.buttons]})"


class Page:
    def __init__(self, status, url, ctype, body, reason=""):
        self.status, self.url, self.ctype, self.body, self.reason = status, url, ctype, body, reason
        self.json, self.root, self.paging = None, Node("root"), ""          # paging: header phân trang của máy chủ, nếu có
        self.html = body.decode("utf-8", "replace") if not re.search(r"pdf|image|octet|zip", ctype) else ""
        if "json" in ctype:
            self.json = json.loads(self.html or "null")
        elif "html" in ctype:
            p = _P()
            p.feed(self.html)
            self.root = p.root

    def __reduce__(self):
        return Page, (self.status, self.url, self.ctype, self.body, self.reason)

    @property
    def text(self):
        if self.json is not None:
            return json.dumps(self.json, ensure_ascii=False)
        return (_tidy(_render(self.root)) + (f"\n[this page forwards to]({self.forward})" if self.forward else "")) if self.root.kids else (self.html or f"<{self.ctype} {len(self.body)} bytes>")

    @property
    def main(self):
        """Text without the navigation bar."""
        if self.json is not None or not self.root.kids:
            return self.text
        nav = {id(n) for n in self.root.find("nav", "aside")}
        def strip(n):
            m = Node(n.tag, n.attrs.items())
            m.kids = [k if isinstance(k, str) else strip(k) for k in n.kids if isinstance(k, str) or id(k) not in nav]
            return m
        return _tidy(_render(strip(self.root)))

    @property
    def files(self):
        """Links to attachments and embedded pictures."""
        if self.json is not None:
            v = re.findall(r'"((?:https?://|/)[^"\s]+)"', self.html)
        else:
            v = [a.attrs.get("href", "") for a in self.root.find("a")] + [a.attrs.get("src", "") for a in self.root.find("img", "iframe", "embed")]
        return list(dict.fromkeys(x for x in v if FILE.search(x) and not x.startswith("data:")))

    @property
    def title(self):
        t = self.root.find("title")
        return _tidy("".join(k for k in t[0].kids if isinstance(k, str))) if t else ""

    @property
    def forward(self):
        """Địa chỉ mà trình duyệt tự chuyển tới (meta refresh), "" nếu không có."""
        for a in self.root.find("meta"):
            if a.attrs.get("http-equiv", "").lower() == "refresh" and (m := re.search(r"url\s*=\s*['\"]?([^'\"]+)", a.attrs.get("content", ""), re.I)):
                return urllib.parse.urljoin(self.url, m[1].strip())
        return ""

    @property
    def links(self):
        return [(_plain(a), a.attrs["href"]) for a in self.root.find("a") if a.attrs.get("href")] + [(f"frame {a.attrs.get('name', '')}".strip(), a.attrs["src"]) for a in self.root.find("frame", "iframe") if a.attrs.get("src")]

    @property
    def forms(self):
        return [Form(f, self.url) for f in self.root.find("form")]

    @property
    def tables(self):
        """List of tables, each a list of row dicts keyed by header text; "_href" is the first link of the row."""
        out = []
        for t in self.root.find("table"):
            rows = [r for r in t.find("tr") if [c for c in r.kids if isinstance(c, Node) and c.tag in ("td", "th")]]
            if not rows:
                continue
            cells = [[c for c in r.kids if isinstance(c, Node) and c.tag in ("td", "th")] for r in rows]
            if all(c.tag == "th" for c in cells[0]):
                head, data = [_plain(c) for c in cells[0]], list(zip(rows, cells))[1:]
            else:
                head, data = [], list(zip(rows, cells))
            res = []
            for r, cs in data:
                d = {}
                for i, c in enumerate(cs):
                    k = head[i] if i < len(head) and head[i] else f"c{i}"
                    d[k if k not in d else f"{k}_{i}"] = _cell(c)
                a = [x.attrs["href"] for x in r.find("a") if x.attrs.get("href")]
                if a:
                    d["_href"] = next((h for h in a if not _acts(h)), a[0])
                res.append(d)
            out.append(res)
        return out


ACTION = re.compile(r"/(approve|reject|delete|remove|cancel|confirm|send|lock|unlock|close|duyet|phe-duyet|tu-choi|xoa|huy|khoa|mo-khoa|gui|xac-nhan|dong)/?([?#]|$)|[?&](action|do|thao_tac|hanh_dong)=", re.I)       # link làm thay đổi dữ liệu
FILE = re.compile(r"\.(pdf|docx?|xlsx?|csv|txt|png|jpe?g|webp|gif|tiff?|zip|xml|eml)(\?|$)|/(files?|attachments?|tep|dinh-kem|download|tai-ve)/[^/]+", re.I)


def _keep(headers):
    """Giữ cookie máy chủ vừa đặt, để các lệnh sau đi cùng phiên như trình duyệt."""
    new = dict(x.split(";")[0].strip().split("=", 1) for x in headers.get_all("Set-Cookie") or [] if "=" in x.split(";")[0])
    if new:
        old = dict(x.strip().split("=", 1) for x in _S["cookie"].split(";") if "=" in x)
        if any(old.get(k) != v for k, v in new.items()):
            config(_S["base"], "; ".join(f"{k}={v}" for k, v in (old | new).items()))


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _keep(headers)
        a, b = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(newurl)
        if req.get_method() != "GET" and code in (307, 308):                 # máy chủ bảo gửi lại nguyên lệnh ghi ở địa chỉ khác: chỉ theo trong cùng máy chủ
            if (a.scheme, a.netloc) != (b.scheme, b.netloc):
                raise urllib.error.HTTPError(req.full_url, code, f"write NOT delivered: the server redirects it to another host ({newurl}); not followed", headers, fp)
            h = {k: v for k, v in req.header_items() if k.lower() not in ("host", "content-length", "cookie")}
            r = urllib.request.Request(newurl, data=req.data, method=req.get_method(), headers=h, origin_req_host=req.origin_req_host, unverifiable=True)
        else:
            r = super().redirect_request(req, fp, code, msg, headers, newurl)
            if r is not None:
                r.remove_header("Cookie")
        if r is not None and _S["cookie"] and b.netloc == urllib.parse.urlsplit(_S["base"]).netloc:
            r.add_header("Cookie", _S["cookie"])
        return r


_opener = urllib.request.build_opener(_Redirect)


_cap = [None]          # chỉ khi khảo sát: (giây tối đa cho mỗi trang, thời điểm phải dừng cả lượt)


def _read(r):
    """Đọc có trần: trang nhỏ giọt mãi không xong thì bỏ, trang đứt giữa chừng không được coi là đã đọc."""
    b, t = b"", time.time()
    while c := r.read1(65536):
        b += c
        if time.time() - t > _cap[0][0]:
            raise TimeoutError(f"still sending after {_cap[0][0]}s")
    if len(b) < int(r.headers.get("content-length") or 0):
        raise TimeoutError("cut before the end")
    return b


def _open(req, timeout=30):
    for i in range(3):
        if _cap[0]:
            timeout = min(_cap[0][0], _cap[0][1] - time.time())
            if timeout < 0.5:
                raise TimeoutError("survey time is up")
        try:
            r = _opener.open(req, timeout=timeout)
            _keep(r.headers)
            p = Page(r.status, r.url, r.headers.get("content-type", ""), _read(r) if _cap[0] else r.read())
            p.paging = "; ".join(f"{k}: {v}" for k, v in r.headers.items() if re.match(r"(link|content-range|x-.*(total|page|count|next).*)$", k, re.I))[:400]
            return p
        except urllib.error.HTTPError as e:
            return Page(e.code, e.url, e.headers.get("content-type", ""), e.read(), str(e.reason or ""))
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError):
            if req.get_method() != "GET" or i == 2 or _cap[0]:            # không tự gửi lại lệnh ghi
                raise
            time.sleep(0.5)


def _url(path):
    u = urllib.parse.urljoin(_S["base"], path)
    p = urllib.parse.urlsplit(u)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, urllib.parse.quote(p.path, safe="/%:@+,;=~!$&'()*"),
                                    urllib.parse.quote(p.query, safe="=&%+/:,;@!$'()*?[]~"), ""))


def _headers(url, extra=()):
    h = {"User-Agent": "Mozilla/5.0"}
    if _S["cookie"] and urllib.parse.urlsplit(url).netloc == urllib.parse.urlsplit(_S["base"]).netloc:      # không gửi phiên sang máy khác
        h["Cookie"] = _S["cookie"]
    return h | dict(extra)


def get(path, params=None):
    if params:
        path += ("&" if "?" in path else "?") + urllib.parse.urlencode(params)
    u = _url(path)
    return _open(urllib.request.Request(u, headers=_headers(u)))


def download(path, dest):
    p = get(path)
    if p.status != 200:
        raise RuntimeError(f"HTTP {p.status} for {path}")
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    open(dest, "wb").write(p.body)
    return dest


def _ledger():
    try:
        return [json.loads(x) for x in open(LEDGER, encoding="utf-8")]
    except FileNotFoundError:
        return []


_said = [None]


def _log(url, shown, status, msg):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps({"url": url, "data": shown, "status": status, "msg": msg}, ensure_ascii=False) + "\n")


def _write(url, data, ctype, shown, again):
    """Gửi một lệnh ghi đúng một lần. HTTP 200 chưa chứng tỏ dữ liệu đã đổi, nên câu trả lời của trang được in ra (stderr, để không lẫn vào tệp kết quả)."""
    old = [] if again else [w for w in _ledger() if w["url"] == url and w["data"] == shown and (w["status"] is None or w["status"] < 300)]
    if old and old[-1]["status"] is None:
        raise RuntimeError("This exact write was sent before but its answer was lost, so it may have been applied. Read the current state; pass again=True only if the change is not there.")
    if old:
        raise RuntimeError("This exact write was already accepted once. Read the current state first; pass again=True only if a second identical write is intended."
                           + (f" The answer then was: {old[-1]['msg'][:200]}" if old[-1].get("msg") else ""))
    try:
        p = _open(urllib.request.Request(url, data=data, method="POST", headers=_headers(url, {"Content-Type": ctype, "Referer": url})))
    except Exception as e:
        if not isinstance(getattr(e, "reason", e), ConnectionRefusedError):      # bị từ chối kết nối thì chắc chắn chưa gửi được gì
            _log(url, shown, None, f"answer lost: {type(e).__name__}")
            print("!! WRITE OUTCOME UNKNOWN: no answer came back. Read the current state before sending it again.", file=sys.stderr)
        raise
    msg = p.text if p.json is not None else " ".join(_plain(n) for n in p.root.walk() if re.search(r"loi|error|alert|thong-bao|flash|toast|msg", n.attrs.get("class", "") + n.attrs.get("role", "")))
    msg = (_tidy(msg) or _tidy(p.main))[:300]
    _log(url, shown, p.status, msg)
    if p.status >= 300:
        print(f"!! WRITE REJECTED: HTTP {p.status} {(p.reason if p.status < 400 else '') or _tidy(p.text)[:400]}")
    else:
        kind = (p.status, re.sub(r"\d+", "#", msg))
        if kind != _said[-1]:                                                    # vòng lặp nhiều lệnh: chỉ in khi câu trả lời đổi dạng
            _said.append(kind)
            print(f"[write answered HTTP {p.status}: {msg}]".replace("\n", " / "), file=sys.stderr)
    return p


def submit(form, data=None, button=None, again=False, dry=False, **kw):
    """Submit a form as a browser would. Unknown field names raise an error; select labels are accepted for values. dry=True only returns what would be sent."""
    changes = {**(data or {}), **kw}
    f = dict(form.fields)
    for k, v in changes.items():
        if k not in f and k not in form.options:
            raise ValueError(f"no field {k!r} in form; fields: {list(f)[:60]}, options: {list(form.options)[:20]}")
        if k in form.options:
            vals, many, picked = [a for a, _ in form.options[k]], isinstance(v, (list, tuple)), []
            for x in v if many else [v]:
                if str(x) not in vals:
                    hit = [a for a, l in form.options[k] if l == str(x)]
                    if not hit:
                        raise ValueError(f"{x!r} is not an option of {k!r}: {form.options[k]}")
                    x = hit[0]
                picked.append(x)
            v = picked if many else picked[0]
        f[k] = v
    b = [x for x in form.buttons if button is not None and button in (x[2], x[1], x[0])]
    if button is not None and not b:
        raise ValueError(f"no button {button!r}; buttons: {form.buttons}")
    if button is None and (len({x[:2] for x in form.buttons if x[0]}) > 1 or form.targets and len(form.buttons) > 1):
        raise ValueError(f"form has several submit buttons, pass button=...: {form.buttons}")
    b = b or form.buttons[:1]
    if b and b[0][0]:
        f[b[0][0]] = b[0][1]
    action, method = form.targets.get(form.buttons.index(b[0]), (form.action, form.method)) if b else (form.action, form.method)
    pairs = [(k, str(x)) for k, v in f.items() for x in (v if isinstance(v, list) else [v])]
    if dry:
        return {"method": method, "url": action, "fields": pairs}
    if method == "get":
        return get(action.split("?")[0] + "?" + urllib.parse.urlencode(pairs))
    shown = {k: v for k, v in f.items() if k in changes or len(f) <= 25}
    if "multipart" in form.enctype:
        bd, body = "----b7f3c1", b""
        for k, v in pairs:
            head, data = f'--{bd}\r\nContent-Disposition: form-data; name="{k}"', v.encode()
            if k in form.uploads:                                            # giá trị của ô chọn tệp là đường dẫn trong container
                head += f'; filename="{os.path.basename(v)}"\r\nContent-Type: application/octet-stream'
                data = open(v, "rb").read() if v else b""
            body += head.encode() + b"\r\n\r\n" + data + b"\r\n"
        return _write(action, body + f"--{bd}--\r\n".encode(), f"multipart/form-data; boundary={bd}", shown, again)
    return _write(action, urllib.parse.urlencode(pairs).encode(), "application/x-www-form-urlencoded", shown, again)


def post_json(path, obj, again=False):
    return _write(_url(path), json.dumps(obj, ensure_ascii=False).encode(), "application/json", obj, again)


def _crawl(path, limit=200, get=get):
    """HTML: rows of the largest table on each page. JSON: the list under any key."""
    p = get(path)
    if p.status != 200:
        raise RuntimeError(f"HTTP {p.status} for {path}: {p.text[:200]}")
    if p.json is not None:
        rows, seen = [], set()
        while True:
            j = p.json
            items = j if isinstance(j, list) else next((v for v in j.values() if isinstance(v, list)), [])
            rows += items
            nk = next((k for k in j if k.lower().startswith("next") and j[k] not in (None, "", False)), None) if isinstance(j, dict) else None
            if not nk or str(j[nk]) in seen or len(seen) > limit:
                return rows
            seen.add(str(j[nk]))
            if isinstance(j[nk], str) and "/" in j[nk]:
                p = get(j[nk])
            else:
                key = nk[4:].lstrip("_").lower() or "page"
                p = get(path, {key: j[nk]})
    base = urllib.parse.urlsplit(p.url)
    q0 = dict(urllib.parse.parse_qsl(base.query))
    todo, done, rows = [(1, p.url)], set(), []
    keys, head = set(), None
    pages = {p.url: p}
    while todo and len(done) < limit:
        todo.sort()
        num, u = todo.pop(0)
        if num in done:
            continue
        done.add(num)
        pg = pages.get(u) or get(u)
        t = next((x for x in pg.tables if x and head and set(x[0]) - {"_href"} == head), None) or max(pg.tables, key=len, default=[])      # trang cuối ít dòng: đừng lấy nhầm bảng khác
        head = head or (set(t[0]) - {"_href"} if t else None)
        for r in t:
            k = json.dumps(r, sort_keys=True, ensure_ascii=False)
            if k not in keys or "_href" not in r:
                keys.add(k)
                rows.append(r)
        for _, h in pg.links:
            x = urllib.parse.urlsplit(urllib.parse.urljoin(pg.url, h))
            if (x.netloc, x.path) != (base.netloc, base.path):
                continue
            q = dict(urllib.parse.parse_qsl(x.query))
            diff = {k: v for k, v in q.items() if q0.get(k) != v}
            if len(diff) == 1 and not (set(q0) - set(q)):
                k, v = next(iter(diff.items()))
                if v.isdigit() and re.fullmatch(r"(p|pg|page|trang|so_trang|start|offset|tr)", k, re.I) and int(v) not in done:
                    todo.append((int(v), urllib.parse.urlunsplit(x)))
    return rows


def _left(p, rows, cap=700):
    """Nguyên văn phần của trang không nằm trong các dòng đã trả: tổng, ghi chú, bảng khác, nút, link."""
    if p.json is not None:
        short = lambda x: {k: short(v) for k, v in x.items()} if isinstance(x, dict) else f"<{len(x)} items>" if isinstance(x, list) and len(x) > 3 else x
        s = json.dumps(short(p.json), ensure_ascii=False)
    else:
        key = lambda r: json.dumps(r, sort_keys=True, ensure_ascii=False)
        mine = {key(r) for r in rows}
        tabs = [t for t in p.root.find("table") if [r for r in t.find("tr") if [c for c in r.kids if isinstance(c, Node) and c.tag in ("td", "th")]]]
        drop = {id(n) for n in p.root.find("nav", "aside", "script", "style", "head")} | {id(r) for t, x in zip(tabs, p.tables) if x and not t.find("table") and all(key(r) in mine for r in x) for r in t.find("tr")}

        def strip(n):
            m = Node(n.tag, n.attrs.items())
            m.kids = [k if isinstance(k, str) else strip(k) for k in n.kids if isinstance(k, str) or id(k) not in drop]
            return m
        s = _tidy(_render(strip(p.root)))
    return s if len(s) <= cap else s[:cap // 2] + " ...[cut]... " + s[-(cap // 2):]


REST = "/tmp/w/crawl.txt"
_notes = [0, 0]        # số ký tự, số dòng đã in ra stderr trong tiến trình này


def _note(path, pages, rows):
    """Nói phần nào của trang không có trong các dòng trả về. Vòng lặp gọi crawl nhiều lần thì chỉ vài lần đầu in đủ, sau đó in một dòng; bản đủ luôn ở REST, để không đẩy kết quả thật ra khỏi đầu ra."""
    head = f"crawl {path}: {len(rows)} rows from {len(pages)} page(s)"
    try:
        first, last = [_left(p, rows) for p in (pages[0], pages[-1])]
        more = last if pages[0].json is not None else first
        if more is first and len(pages) > 1:
            new = [l for l in last.split("\n") if l not in first]
            more += ("\nonly on the last page: " + " / ".join(new)[:200]) if new else ""
        more += f"\nresponse headers: {pages[-1].paging}" if pages[-1].paging else ""
        more += "\nNo table rows were found, but the page has scripts: the data may be inside p.html or be loaded by them." if not rows and pages[0].root.find("script") else ""
        text = f"[{head}. Also on that page, not in the rows:\n{more}]"
    except Exception as ex:
        text = f"[{head}. The rest of the page could not be shown ({type(ex).__name__}).]"
    with open(REST, "a", encoding="utf-8") as f:
        f.write(text + "\n")
    if _notes[0] + len(text) > 2200:
        text = f"[{head}; rest of the page in {REST}]" if _notes[1] < 12 else f"[later crawl notes are only in {REST}]" if _notes[1] == 12 else ""
        _notes[1] += 1
    else:
        _notes[0] += len(text)
    if text:
        print(text, file=sys.stderr)


def crawl(path, limit=200):
    """Rows of a paginated list, as far as this function can follow it. What else the page says (totals, other tables, buttons, links) is printed to stderr: read it to see whether rows are missing."""
    pages = []
    rows = _crawl(path, limit, lambda p, params=None: pages.append(get(p, params)) or pages[-1])
    _note(path, pages, rows)
    return rows


def details(rows, path=None, limit=500, soft=None):
    """Open the page of every row (or path string) and return one dict per record: the row plus path, text, fields {label: value}, tables, files."""
    def safe(r):
        if soft is None:
            return one(r)
        try:
            return one(r)
        except Exception as ex:                                              # khảo sát: một trang hỏng không làm mất các trang khác
            soft.append(f"{r.get('_href') or path.format(**r)}: {type(ex).__name__} {str(ex)[:80]}")
            return {}

    def one(r):
        u = path.format(**r) if path else r if isinstance(r, str) else r.get("_href", "")
        d = dict(r) if isinstance(r, dict) else {}
        if not u:
            return d
        p = get(u)
        d.update(path=u, status=p.status, text=p.main, files=p.files, forms=[repr(f)[:700] for f in p.forms])
        if p.json is not None:
            d["json"] = p.json
        else:
            f = {}
            for l in d["text"].split("\n"):
                for part in ([] if " | " in l else re.split(r" [·•] ", l)):
                    m = re.match(r"([^:|\[{]{2,45}):\s+(.+)$", part)
                    if m:
                        v = re.fullmatch(r"\{[^{}=]+=(.*?)(?: of [^{}]*)?\}", m[2].strip())
                        f.setdefault(m[1].strip(), v[1] if v else m[2].strip())
            for t in p.root.find("table"):                                   # bảng dọc: ô tiêu đề bên trái, giá trị bên phải
                for tr in t.find("tr"):
                    c = [x for x in tr.kids if isinstance(x, Node) and x.tag in ("th", "td")]
                    if len(c) == 2 and c[0].tag == "th" and c[1].tag == "td":
                        f.setdefault(_plain(c[0]).rstrip(":"), _cell(c[1]))
            d.update(fields=f, tables=p.tables)
        return d
    with cf.ThreadPoolExecutor(6) as ex:
        out = list(ex.map(safe, rows[:limit]))
    texts = [set(d["text"].split("\n")) for d in out if d.get("status") == 200]
    if len(texts) > 2:                                                       # thanh điều hướng lặp ở mọi trang: bỏ
        nav = {l for l in set.intersection(*texts) if re.fullmatch(r"(\s*\[[^\]]*\]\([^)]*\)[\s|·•-]*)+", l)}
        for d in out:
            if d.get("status") == 200:
                d["text"] = "\n".join(l for l in d["text"].split("\n") if l not in nav)
    return out


def _brief(p, cap):
    s = re.sub(r"(\n[^\n]*\|[^\n]*){7,}", lambda m: "\n".join(m[0].split("\n")[:5]) + f"\n... ({m[0].count(chr(10)) - 4} more rows)", p.text)
    return s if len(s) <= cap + 250 else s[:cap] + " ...[cut]... " + s[-200:]          # cuối trang hay có tổng số và phân trang


FEW = 45          # danh sách ngắn hơn mức này thì cho model xem các trang chi tiết đã mở
MID = 420         # danh sách cỡ này được tải vào SITE, chỉ cho xem một mẫu
SITE = "/tmp/w/site.json"
TOUR = "/tmp/.hx/tour.pkl"
PAGE_S, TOUR_S, PAGES = 6, 40, 14


def _show(recs, cap):
    """Các trang chi tiết đã mở, gọn trong `cap` ký tự; bản đầy đủ nằm ở SITE."""
    out, used, lists = [], 0, set()
    for d in recs:
        t = re.sub(r"\n<[^<>\n]{1,40}>", "", (d.get("text") or "").strip())
        t = t if len(t) <= 1500 else t[:1500] + " ...[cut]"
        if used + len(t) > cap:
            out.append(f"... {len(recs) - len(out)} more detail pages, not shown here; read them from {SITE}")
            break
        if d.get("forms") and d.get("list") not in lists:
            t += "\n" + "\n".join(f"p.forms[{i}] = {f}" for i, f in enumerate(d["forms"][:5]))
        lists.add(d.get("list"))
        used += len(t) + 30
        out.append(f"== {d['path']}\n{t}")
    return out


def _acts(u):
    """Link làm thay đổi một bản ghi cụ thể ("/don/5/duyet"); trang liệt kê tên giống thế ("/phe-duyet") thì không phải."""
    return bool(ACTION.search(u)) and bool(re.search(r"\d|[?&]\w+=", u.split("//")[-1].partition("/")[2]))


PAGED = re.compile(r"[?&](?:p|pg|page|trang|so_trang)=(\d+)")


class Tour:
    """Khảo sát chỉ đọc theo lượt. Mã chỉ tự mở trang gốc mà đề cho; từ đó nó liệt kê những gì có thể mở tiếp, model chọn, mã mở đúng những mục được chọn.

    GET hay link trong menu không chứng minh là an toàn, nên không có gì được mở chỉ vì nó trông giống một link điều hướng. Mỗi trang có trần thời gian riêng,
    trang hỏng được ghi vào `notes` và không làm mất phần đã đọc."""

    def __init__(self):
        self.used, self.recs, self.rest, self.notes, self.asked, self.offer = 0.0, [], [], [], set(), []
        self.said, self.took = {}, set()                                # mọi mục đã đưa ra để chọn, và những mục được chọn
        self.js, self.api, self.items, self.lists = "", {}, {}, {}      # items: các dòng của mỗi endpoint dạng danh sách; lists: ghi chú về danh sách đã mở
        p, hops = get(_S["base"]), 0                                         # trang gốc: chờ và gửi lại như bình thường
        while p.forward and hops < 3 and urllib.parse.urlsplit(p.forward).netloc == urllib.parse.urlsplit(p.url).netloc and p.forward != p.url:
            p, hops = get(p.forward), hops + 1                               # trang chỉ để chuyển tiếp: đi theo như trình duyệt
        self.base = urllib.parse.urldefrag(p.url)[0]
        self.pages = [(self.base, p)]
        self.bad = f"GET {_S['base']} -> HTTP {p.status} {p.text[:200]}" if p.status != 200 else ""
        src = [n.attrs["src"] for n in p.root.find("script") if n.attrs.get("src")]
        inline = ["".join(k for k in n.kids if isinstance(k, str)) for n in p.root.find("script") if not n.attrs.get("src")]
        away = [h for _, h in p.links if not h.lower().startswith("javascript:") and urllib.parse.urldefrag(urllib.parse.urljoin(p.url, h))[0] != self.base and self.may(h)]
        self.spa = not self.bad and len(re.sub(r"\[[^\]]*\]\([^)]*\)", "", p.text)) < 120 and bool(src or "".join(inline).strip()) and not away      # menu của ứng dụng chỉ là neo trong trang
        if self.spa:                                                         # mã phía khách mà trình duyệt cũng phải tải để hiện trang
            got = [self.read(x) for x in src]
            self.js = "\n".join([g.html for g in got if g] + inline)
            open("/tmp/w/app.js", "w", encoding="utf-8").write(self.js)

    def timed(f):
        def g(self, *a):
            t0, _cap[0] = time.time(), (PAGE_S, time.time() + TOUR_S - self.used)
            try:
                return f(self, *a)
            finally:
                _cap[0], self.used = None, self.used + time.time() - t0
        return g

    def read(self, u):
        own = _cap[0] is None
        _cap[0] = _cap[0] or (PAGE_S, time.time() + TOUR_S)
        try:
            p = get(u)
            if p.status == 200:
                return p
            self.notes.append(f"{u}: HTTP {p.status}")
        except Exception as ex:
            self.notes.append(f"{u}: {type(ex).__name__} {str(ex)[:80]}")
        finally:
            _cap[0] = None if own else _cap[0]

    # ---- liệt kê
    def choices(self):
        """Những gì có thể mở tiếp và chưa được hỏi. Chỉ đọc các trang đã có, không gửi gì."""
        self.offer = []
        if not self.bad and self.used < TOUR_S - 3:
            (self._api if self.spa else self._links)()
        self.offer = self.offer[:60]
        self.asked |= {o["key"] for o in self.offer} | {u for o in self.offer for u in o.get("urls", ())}      # địa chỉ đã được hỏi một lần thì không hỏi lại qua trang khác
        self.said |= {o["key"]: o["say"] for o in self.offer}
        return [o["say"] for o in self.offer]

    def add(self, key, say, **kw):
        if key not in self.asked and all(o["key"] != key for o in self.offer):
            self.offer.append({"key": key, "say": say[:330], **kw})

    def _links(self):
        host, one = urllib.parse.urlsplit(self.base).netloc, lambda v: v if urllib.parse.urlsplit(v).path else v + "/"
        have = {one(u) for u, _ in self.pages} | {one(q.url) for _, q in self.pages} | {urllib.parse.urljoin(self.base, d["path"]) for d in self.recs + self.rest}
        short = lambda v: v.split(host, 1)[-1] or "/"
        for u, q in self.pages:
            rows = [r for t in q.tables for r in t if "_href" in r and self.may(r["_href"]) and one(urllib.parse.urljoin(q.url, r["_href"])) not in have | self.asked]
            body = q.text

            def near(h):
                """Chữ đứng ngay trước link trên cùng dòng: nhãn hay câu dẫn cho biết link làm gì."""
                i = body.find(f"]({h})")
                x = re.sub(r"\[[^\]]*\]\([^)]*\)", "", body[body.rfind("\n", 0, max(i, 0)) + 1:max(i, 0)])
                x = re.sub(r"\s+", " ", x[:x.rfind("[")] if "[" in x else x).strip(" |·•-")[-70:].strip()
                return f' (after the words "{x}")' if len(x) > 2 else ""
            mine, names, alike = {urllib.parse.urljoin(q.url, r["_href"]) for t in q.tables for r in t if "_href" in r}, {}, {}
            for text, h in q.links:
                v = one(urllib.parse.urldefrag(urllib.parse.urljoin(q.url, h))[0])
                names.setdefault(v, text)
                if urllib.parse.urlsplit(v).netloc == host and v not in have | self.asked and v not in mine and self.may(v) and not re.search(r"[?&](p|pg|page|trang|so_trang|sort|sap_xep)=", v):
                    alike.setdefault(re.sub(r"\d+", "#", v), {}).setdefault(v, (text, near(h)))
            for k, g in alike.items():
                if len(g) > 3:                                               # danh sách không nằm trong bảng
                    self.add(f"{u} {k}", f"the {len(g)} addresses of the same form linked from {short(u)}, all of them: " + ", ".join(f'"{t[:40]}" {short(v)}' for v, (t, _) in list(g.items())[:3]) + next(iter(g.values()))[1], rows=[{"link": t, "_href": v} for v, (t, _) in g.items()], page=u, urls=list(g))
                elif len(self.pages) < PAGES:
                    for v, (t, x) in g.items():
                        self.add(v, f'the page "{t[:60]}" {short(v)}{x}', url=v)
            if rows:
                more = max([int(m[1]) for _, h in q.links if (m := PAGED.search(h))] or [1])
                eg = [f'"{names.get(v, "")[:40]}" {short(v)}' for v in list(dict.fromkeys(urllib.parse.urljoin(q.url, r["_href"]) for r in rows))[:3]]
                self.add(f"{u} rows", f"the row links of the table on {short(u)}{f' and of its other pages, about {more} in all' if more > 1 else ''}, {len(rows)} on this page: " + ", ".join(eg), rows=rows, page=u, more=more, urls=[urllib.parse.urljoin(q.url, r["_href"]) for r in rows])

    @staticmethod
    def may(u):
        return not re.search(r"logout|dang-xuat|thoat", u, re.I) and not FILE.search(u) and not _acts(u)

    def _api(self):
        code = lambda x, n=2: " ... ".join(re.sub(r"\s+", " ", self.js[max(0, m.start() - 50):m.start()].split("\n")[-1] + self.js[m.start():m.end() + 40].split("\n")[0]).strip() for m in list(re.finditer(re.escape(x), self.js))[:n])
        for m in re.finditer(r"""["'`](/[\w./-]*api[\w./-]*?/[\w-]+)["'`]""", self.js):
            if m[1] not in self.api:
                self.add(m[1], f"GET {m[1]} , in the client code: {code(m[1])}", url=m[1])
        for e, rows in self.items.items():
            if "id" in rows[0]:
                self.add(e + "/<id>", f"GET {e}/<id> for each of the {len(rows)} items of {e}; in the client code: {code(e + '/', 2) or '(this address does not appear)'}", rows=rows, page=e)

    # ---- mở
    @timed
    def open(self, nums):
        for o in [self.offer[i] for i in nums if 0 <= i < len(self.offer)]:
            self.took.add(o["key"])
            if "rows" in o:
                self._records(o)
            elif self.spa:
                g = self.read(o["url"])
                self.api[o["url"]] = g
                j = g.json if g else None
                items = next((v for v in j.values() if isinstance(v, list) and v and isinstance(v[0], dict)), None) if isinstance(j, dict) else j
                if items and isinstance(items, list) and isinstance(items[0], dict):
                    total = next((v for k, v in j.items() if re.search(r"total|count", k, re.I) and isinstance(v, int)), None) if isinstance(j, dict) else None
                    if isinstance(j, dict) and any(k.lower().startswith("next") and j[k] for k in j) and (total or 9999) <= MID:
                        items = self._all(o["url"]) or items
                    self.items[o["url"]] = items
            elif len(self.pages) < PAGES and (g := self.read(o["url"])) and "html" in g.ctype:
                self.pages.append((o["url"], g))

    def _all(self, u):
        try:
            return _crawl(u)
        except Exception as ex:
            self.notes.append(f"{u}, its other pages: {type(ex).__name__} {str(ex)[:80]}")

    def _records(self, o):
        """Mở trang chi tiết của một danh sách được chọn; danh sách quá dài thì chỉ mở một mẫu."""
        u, rows, more = o["page"], o["rows"], o.get("more", 1)
        if more > 1 and more * len(rows) <= MID:
            rows = [r for r in self._all(u) or rows if "_href" in r and self.may(r["_href"])]
        have, whole = {urllib.parse.urljoin(self.base, d["path"]) for d in self.recs + self.rest}, len(rows)
        rows = [r for r in rows if self.spa or urllib.parse.urljoin(u, r["_href"]) not in have]
        small = more * len(rows) <= MID if more > 1 and rows is o["rows"] else len(rows) <= MID
        lost = []
        got = [{**d, "list": u} for d in details([r if self.spa else {**r, "_href": urllib.parse.urljoin(u, r["_href"])} for r in rows][:MID if small else 1], u + "/{id}" if self.spa else None, soft=lost) if d.get("status") == 200]
        for d in got:
            d["path"] = d["path"].split(urllib.parse.urlsplit(self.base).netloc, 1)[-1]
        if lost:
            self.notes.append(f"{len(lost)} of the {len(rows)} records of {u}: {lost[0]}")
        if len(rows) > FEW or not small:
            self.lists[u + " "] = f"({f'{whole} rows in total, {len(got)} detail pages saved in {SITE}' if small else f'long list, about {more * len(rows)} rows'}; one sample shown)"
            self.rest += got[1:]
            got = got[:1]
        self.recs += got

    # ---- văn bản cho model
    def card(self, cap=5500, detail_cap=9000):
        if self.bad:
            return self.bad, []
        out = self._api_text() if self.spa else []
        for u, q in [] if self.spa else self.pages:
            t = f"== {u} '{q.title}'\n{_brief(q, 1100 if u == self.base else 800)}"
            if u != self.base:
                t = t.replace(_tidy("".join(_render(n) for n in q.root.find("nav", "aside"))) + "\n", "")
            out.append((u, t + ("\n" + self.lists[u + " "] if u + " " in self.lists else "")))
        text, hid = "", []
        for u, t in out:                                                     # cắt theo trang, trang nào không hiện thì nói tên
            if len(text) + len(t) <= cap or not text:
                text += t[:cap] + "\n"
            else:
                hid.append(u)
        text = text.rstrip() + ("\nRead but not shown here for lack of room (open them with get): " + ", ".join(hid) if hid else "")
        if self.spa:
            text += self._posts()
        if self.recs:
            json.dump(self.recs + self.rest, open(SITE, "w", encoding="utf-8"), ensure_ascii=False)
            text += (f"\n\nDETAIL {'RECORDS ALREADY FETCHED' if self.spa else 'PAGES ALREADY OPENED'} ({len(self.recs) + len(self.rest)}; saved in {SITE} as a list of dicts with path, list, "
                     + ("full record under 'json'" if self.spa else "fields, tables, text, files") + "):\n" + "\n".join(_show(self.recs, detail_cap)))
        if left := [s if len(s) <= 130 else s[:130] + "..." for k, s in self.said.items() if k not in self.took]:
            text += ("\n\nNOT OPENED BY THIS SURVEY (opening one of these may do something, not only show something; open it only if the task needs it):\n- "
                     + "\n- ".join(left[:12]) + (f"\n- and {len(left) - 12} more" if len(left) > 12 else ""))
        if self.notes:
            text += "\n\nNOT READ BY THIS SURVEY:\n- " + "\n- ".join(x[:200] for x in self.notes[:12]) + (f"\n- and {len(self.notes) - 12} more" if len(self.notes) > 12 else "")
        return text, self.recs

    def _api_text(self):
        out = [("", 'This site is a single-page app backed by a JSON API; its client code is saved in /tmp/w/app.js. Use get(...).json, crawl(...), details(rows, "/api/.../{id}"), post_json(...).' + (f"\nThe page itself: {self.pages[0][1].text[:300]}" if self.pages[0][1].text.strip() else ""))]
        for e, g in self.api.items():
            if not g or g.json is None:
                continue
            j, rows = g.json, self.items.get(e)
            if rows is None:
                out.append((e, f"GET {e} -> {json.dumps(j, ensure_ascii=False)[:900]}"))
                continue
            first = next((v for v in j.values() if isinstance(v, list) and v and isinstance(v[0], dict)), j) if isinstance(j, dict) else j
            meta = {k: v for k, v in j.items() if v is not first} if isinstance(j, dict) else {}
            whole = len(rows) > len(first) or not any(k.lower().startswith("next") and v for k, v in meta.items())
            x = f"GET {e} -> {json.dumps(meta, ensure_ascii=False)[:400]}, "
            x += f"all {len(rows)} items:\n" + "\n".join(json.dumps(i, ensure_ascii=False)[:260] for i in rows[:12]) + ("\n..." if len(rows) > 12 else "") if len(rows) <= FEW and whole \
                else f"{'' if whole else 'first '}{len(rows)} items, items[0]={json.dumps(rows[0], ensure_ascii=False)[:450]}"
            out.append((e, x + ("\n" + self.lists[e + " "] if e + " " in self.lists else "")))
        return out

    def _posts(self):
        """Lệnh ghi thấy trong mã phía khách: đường dẫn và tên trường của hộp thoại gần nhất."""
        lines, posts, live = self.js.splitlines(), {}, [e for e, g in self.api.items() if g]
        for i, l in enumerate(lines):
            for m in re.finditer(r"""api\(([`"'])(/[^`"']+)\1\s*,""", l):
                res = re.sub(r"\$\{[^}]*\}+", "<id>", m[2])
                if not any(res == e or res.startswith(e + "/") for e in live):
                    continue
                near = "\n".join(lines[max(0, i - 9):i + 1])
                near = near[max(near.rfind("dialog("), near.rfind("confirmAction("), 0):]
                posts.setdefault(res, list(dict.fromkeys(re.findall(r'name: "(\w+)"', near))))
        return ("\nWrite calls in the client code (POST JSON; check field names and options in app.js before use):\n" + "\n".join(f"POST {k} fields={v}" for k, v in posts.items())) if posts else ""

    def save(self):
        with open(TOUR, "wb") as f:
            pickle.dump(self, f)
        return self


def fetch_files(recs, folder="/tmp/w/dl", limit=120, seconds=30):
    """Tải các tệp đính kèm của những trang đã mở. Trả {đường dẫn cục bộ: đường dẫn trên web} và các tệp không tải được."""
    os.makedirs(folder, exist_ok=True)
    out, urls, lost, end = {}, list(dict.fromkeys(f for d in recs for f in d.get("files", []))), [], time.time() + seconds
    urls, lost = urls[:limit], urls[limit:]
    for u in urls:
        name = re.sub(r"[^\w.-]", "_", urllib.parse.unquote(urllib.parse.urlsplit(u).path.rstrip("/").split("/")[-1])) or "file"
        dest = f"{folder}/{name}"
        if dest in out:
            dest = f"{folder}/{len(out)}_{name}"
        _cap[0] = (15, end)
        try:
            p = get(u)
            if p.status == 200 and "html" not in p.ctype:
                open(dest, "wb").write(p.body)
                out[dest] = u
            else:
                lost.append(u)
        except Exception:
            lost.append(u)
        finally:
            _cap[0] = None
    return out, lost


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(get(a).text)
