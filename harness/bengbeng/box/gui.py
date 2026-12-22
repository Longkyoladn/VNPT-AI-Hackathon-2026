"""Chạy một chuỗi thao tác màn hình rồi chụp ảnh. Hai phần thực thi: X11 (xdotool) và desktop điều khiển qua HTTP.

Tọa độ x, y theo thang 0-1000 của ảnh chụp. Mỗi dòng in ra là một JSON: {"log": ...} hoặc {"shot": tên, w, h, b64}.
"""
import base64, hashlib, json, os, struct, subprocess as sp, sys, time, urllib.error, urllib.request

CFG = "/tmp/.hx/gui.json"
KEYS = {"enter": "Return", "return": "Return", "esc": "Escape", "escape": "Escape", "tab": "Tab", "backspace": "BackSpace", "delete": "Delete",
        "del": "Delete", "pagedown": "Next", "page_down": "Next", "pgdn": "Next", "pageup": "Prior", "page_up": "Prior", "pgup": "Prior", "home": "Home",
        "end": "End", "up": "Up", "down": "Down", "left": "Left", "right": "Right", "space": "space", "control": "ctrl", "cmd": "ctrl",
        "-": "minus", "+": "plus", "=": "equal", "/": "slash", ".": "period", ",": "comma", **{f"f{i}": f"F{i}" for i in range(1, 13)}}
PLAIN = {"next": "pagedown", "prior": "pageup", "return": "enter", "escape": "esc", "minus": "-", "equal": "=", "plus": "=", "slash": "/", "period": ".", "comma": ","}


class X11:
    name = "x11"

    def __init__(self):
        os.environ.setdefault("DISPLAY", ":99")

    def x(self, *a, **k):
        r = sp.run(["xdotool", *map(str, a)], capture_output=True, timeout=30, **k)
        if r.returncode:
            raise RuntimeError(r.stderr.decode()[:200])
        return r.stdout.decode()

    def shot(self):
        r = sp.run(["import", "-window", "root", "png:-"], capture_output=True, timeout=30)
        if not r.stdout:
            raise RuntimeError(r.stderr.decode()[:200] or "no display")
        return r.stdout

    def click(self, x, y, button=1, n=1):
        self.x("mousemove", x, y)
        time.sleep(0.05)
        self.x("click", "--repeat", n, "--delay", 90, button)

    def drag(self, x, y, x2, y2):
        self.x("mousemove", x, y, "mousedown", 1)
        time.sleep(0.1)
        self.x("mousemove", x2, y2)
        time.sleep(0.1)
        self.x("mouseup", 1)

    def scroll(self, x, y, dy):
        self.x("mousemove", x, y, "click", "--repeat", max(1, abs(int(dy))), "--delay", 40, 5 if dy > 0 else 4)

    def key(self, keys):
        self.x("key", "--clearmodifiers", "+".join(keys))

    def type(self, text):
        for i, line in enumerate(text.split("\n")):
            if i:
                self.key(["Return"])
            if line.isascii():
                if line:
                    self.x("type", "--delay", "15", "--", line)
                continue
            p = sp.Popen(["xclip", "-selection", "clipboard", "-loops", "0"], stdin=sp.PIPE, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
            p.stdin.write(line.encode())
            p.stdin.close()
            for _ in range(20):                                    # chờ clipboard thật sự giữ đúng chữ rồi mới dán
                time.sleep(0.1)
                r = sp.run(["timeout", "1", "xclip", "-selection", "clipboard", "-o"], capture_output=True)
                if r.stdout == line.encode():
                    break
            self.key(["ctrl", "v"])
            time.sleep(0.4)

    def clear(self, x, y):
        self.click(x, y, n=3)
        self.key(["ctrl", "a"])
        self.click(x, y, n=3)
        self.key(["BackSpace"])


class Http:
    name = "http"

    def __init__(self, base, token):
        self.base, self.token = base, token

    def call(self, m, path, body=None):
        r = urllib.request.Request(self.base + path, method=m, data=json.dumps(body).encode() if body is not None else None,
                                   headers={"Authorization": "Bearer " + self.token, "Content-Type": "application/json"})
        try:
            return urllib.request.urlopen(r, timeout=30).read()
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf8', 'replace')[:300]}")

    def act(self, **b):
        self.call("POST", "/v1/action", b)

    def shot(self):
        return self.call("GET", "/v1/screenshot")

    def click(self, x, y, button=1, n=1):
        if n == 1:
            self.act(type="click", x=x, y=y, **({} if button == 1 else {"button": {2: "middle", 3: "right"}[button]}))
        else:
            self.act(type="double_click", x=x, y=y)
            if n == 3:
                self.act(type="click", x=x, y=y)

    def drag(self, x, y, x2, y2):
        self.act(type="drag", x=x, y=y, to_x=x2, to_y=y2)

    def scroll(self, x, y, dy):
        dy = int(dy) or (1 if dy > 0 else -1)
        while dy:
            d = max(-10, min(10, dy))
            self.act(type="scroll", x=x, y=y, dy=d)
            dy -= d

    def key(self, keys):
        keys = [k.lower() for k in keys]                                     # dịch vụ này dùng tên phím thường, không dùng tên của X11
        if keys[-1] == "plus" and "shift" not in keys and "ctrl" not in keys:
            keys.insert(0, "shift")
        self.act(type="key", keys=[PLAIN.get(k, k) for k in keys])

    def type(self, text):
        for i in range(0, len(text), 1900):
            self.act(type="type", text=text[i:i + 1900])

    def clear(self, x, y):
        self.click(x, y)
        self.key(["ctrl", "a"])
        self.key(["BackSpace"])


def backend():
    c = json.load(open(CFG))
    return Http(c["base"], open(c["token_file"]).read().strip()) if c["kind"] == "http" else X11()


def size(png):
    return struct.unpack(">II", png[16:24])


def emit(name, png):
    w, h = size(png)
    print(json.dumps({"shot": name, "w": w, "h": h, "b64": base64.b64encode(png).decode()}), flush=True)


def digest(png):
    return hashlib.md5(png).digest()


def settle(b, before=None):
    """Chờ màn hình khác `before` (tối đa ~1,8 giây), rồi chờ hai ảnh liên tiếp giống nhau."""
    time.sleep(0.25)
    t, a = time.time(), b.shot()
    while before is not None and digest(a) == before and time.time() - t < 1.8:
        time.sleep(0.2)
        a = b.shot()
    c = a
    for _ in range(6):
        time.sleep(0.3)
        c = b.shot()
        if digest(a) == digest(c):
            break
        a = c
    return c


def main(acts):
    b = backend()
    seen = b.shot()
    W, H = size(seen)
    before, acted = digest(seen), False
    px = lambda a, k="x", l="y": (max(0, min(W - 1, round(float(a[k]) * W / 1000))), max(0, min(H - 1, round(float(a[l]) * H / 1000))))
    shots, last = 0, None
    for i, a in enumerate(acts):
        t = str(a.get("type") or a.get("action") or "").lower()
        try:
            if t in ("click", "left_click", "double_click", "triple_click", "right_click"):
                n = {"double_click": 2, "triple_click": 3}.get(t, int(a.get("clicks", 1)))
                b.click(*px(a), button=3 if t == "right_click" or a.get("button") == "right" else 1, n=n)
            elif t == "fill":
                b.clear(*px(a))
                b.type(str(a["text"]))
            elif t == "type":
                b.type(str(a["text"]))
            elif t == "key":
                ks = a.get("keys") or a.get("key")
                ks = ks if isinstance(ks, list) else str(ks).split("+")
                for _ in range(int(a.get("repeat", 1))):
                    b.key([KEYS.get(str(k).lower(), str(k)) for k in ks])
            elif t == "scroll":
                b.scroll(*(px(a) if "x" in a else (W // 2, H // 2)), float(a.get("dy", 5)))
            elif t == "drag":
                b.drag(*px(a), *px(a, "to_x", "to_y"))
            elif t == "goto":
                b.key(["ctrl", "l"])
                b.type(str(a["url"]))
                b.key(["Return"])
                time.sleep(0.8)
            elif t == "wait":
                time.sleep(min(float(a.get("seconds", 1)), 10))
            elif t in ("shot", "screenshot"):
                if i < len(acts) - 1:
                    shots += 1
                    last = settle(b, before if acted else None)
                    before, acted = digest(last), False
                    emit(f"shot{shots}", last)
            else:
                raise RuntimeError("unknown type; use click, double_click, right_click, fill, type, key, scroll, drag, goto, wait, shot")
            if t not in ("wait", "shot", "screenshot"):
                acted = True
                time.sleep(0.15)
        except Exception as e:
            print(json.dumps({"log": f"action {i + 1} ({t}) FAILED: {e}; remaining actions skipped"}), flush=True)
            break
    end = settle(b, before if acted else None)
    if acts and digest(end) == before and acted and last is None:
        print(json.dumps({"log": "the screen did not change after these actions"}))
    if last is not None and digest(last) == digest(end):
        print(json.dumps({"log": "screen unchanged since the last shot"}))
    else:
        emit("final", end)


if __name__ == "__main__":
    main(json.load(open(sys.argv[1], encoding="utf-8")))
