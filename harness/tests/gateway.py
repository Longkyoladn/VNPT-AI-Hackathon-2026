"""Gateway giả cho kiểm thử: trả lần lượt các tình huống đã xếp sẵn, không gọi mạng ngoài và không tốn token."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def reply(text="", calls=(), prompt=100, completion=10, finish=None, usage=True, reasoning=None):
    """Thân phản hồi 200. calls: [(tên tool, dict tham số)]."""
    m = {"role": "assistant", "content": text}
    if reasoning:
        m["reasoning_content"] = reasoning
    if calls:
        m["tool_calls"] = [{"id": f"c{i}-{time.monotonic_ns()}", "type": "function",
                            "function": {"name": n, "arguments": a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)}} for i, (n, a) in enumerate(calls)]
    d = {"id": f"r{time.monotonic_ns()}", "object": "chat.completion", "created": 0, "model": "mock/v-pro",
         "choices": [{"index": 0, "message": m, "finish_reason": finish or ("tool_calls" if calls else "stop")}]}
    if usage:
        d["usage"] = {"prompt_tokens": prompt, "completion_tokens": completion, "total_tokens": prompt + completion}
    return d


def error(status, message="mock", headers=None):
    return {"_status": status, "_headers": headers or {}, "error": {"message": message, "code": status}}


def raw(body, kind="application/json"):
    """Câu trả lời 200 có thân tùy ý: trang HTML của proxy, JSON cụt, null."""
    return {"_raw": body, "_type": kind}


class Gateway:
    """script: danh sách phản hồi (dict), "drop" để cắt kết nối, ("slow", giây, dict) để trả chậm, hoặc hàm (body) -> một trong các dạng đó.
    Hết danh sách thì lặp lại phần tử cuối."""

    def __init__(self, script):
        self.script, self.bodies, self.times, self.lock = list(script), [], [], threading.Lock()
        self.active = self.peak = 0
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                with outer.lock:
                    i = len(outer.bodies)
                    outer.bodies.append(body)
                    outer.times.append(time.monotonic())
                    outer.active += 1
                    outer.peak = max(outer.peak, outer.active)
                    x = outer.script[min(i, len(outer.script) - 1)]
                try:
                    x = x(body) if callable(x) else x
                    if isinstance(x, tuple):
                        time.sleep(x[1])
                        x = x[2]
                    if x == "drop":
                        self.connection.close()
                        return
                    x = dict(x)
                    status, headers = x.pop("_status", 200), x.pop("_headers", {})
                    kind = x.pop("_type", "application/json")
                    b = x["_raw"].encode() if "_raw" in x else json.dumps(x).encode()
                    self.send_response(status)
                    for k, v in headers.items():
                        self.send_header(k, v)
                    self.send_header("Content-Type", kind)
                    self.send_header("Content-Length", str(len(b)))
                    self.end_headers()
                    self.wfile.write(b)
                except (ConnectionError, ValueError, OSError):
                    pass
                finally:
                    with outer.lock:
                        outer.active -= 1

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.srv.server_port}/v1"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()
