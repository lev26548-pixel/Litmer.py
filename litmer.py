import argparse
import base64
import gc
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.0.0"
MAX_MODELS = 3
MAX_BODY = 40 * 1024 * 1024
ICON_B64 = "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"

BANNER = r"""
  _     _ _
 | |   (_) |_ _ __ ___   ___ _ __
 | |   | | __| '_ ` _ \ / _ \ '__|
 | |___| | |_| | | | | |  __/ |
 |_____|_|\__|_| |_| |_|\___|_|  .py
"""


def parse_args():
    p = argparse.ArgumentParser(prog="litmer.py", description="Litmer.py: локальные GGUF-модели с веб-интерфейсом")
    p.add_argument("models", nargs="*", help="путь к .gguf, до 3 через &&")
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--local", action="store_true", help="слушать только 127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--ctx", type=int, default=4096)
    p.add_argument("--threads", type=int, default=0)
    p.add_argument("--gpu-layers", type=int, default=0)
    p.add_argument("--server-bin", default="")
    return p.parse_args()


def parse_paths(raw):
    out = []
    for part in " ".join(raw).split("&&"):
        part = part.strip().strip('"').strip("'").strip()
        if part:
            path = os.path.abspath(os.path.expanduser(part))
            if path not in out:
                out.append(path)
    return out


def check_paths(paths):
    if not paths:
        return "Путь не указан."
    if len(paths) > MAX_MODELS:
        return "Можно указать не больше %d моделей, а указано %d." % (MAX_MODELS, len(paths))
    for p in paths:
        if not os.path.isfile(p):
            return "Файл не найден: " + p
        if not p.lower().endswith(".gguf"):
            return "Это не GGUF-файл: " + p
    return ""


def ask_paths():
    while True:
        try:
            raw = input("Путь к GGUF-файлу (до 3 через &&): ")
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)
        paths = parse_paths([raw])
        err = check_paths(paths)
        if err:
            print(err)
            continue
        return paths


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Engine:
    name = ""

    def load(self, path):
        raise NotImplementedError

    def stream(self, messages, max_tokens, temperature, extra):
        raise NotImplementedError

    def close(self):
        pass


class PyEngine(Engine):
    name = "llama-cpp-python"

    def __init__(self, cfg):
        from llama_cpp import Llama
        self.Llama = Llama
        self.cfg = cfg
        self.llm = None

    def load(self, path):
        self.close()
        self.llm = self.Llama(
            model_path=path,
            n_ctx=self.cfg.ctx,
            n_threads=self.cfg.threads or None,
            n_gpu_layers=self.cfg.gpu_layers,
            verbose=False,
        )

    def stream(self, messages, max_tokens, temperature, extra):
        for chunk in self.llm.create_chat_completion(messages=messages, max_tokens=max_tokens, temperature=temperature, stream=True, **extra):
            delta = chunk["choices"][0].get("delta", {})
            text = delta.get("content")
            if text:
                yield text

    def close(self):
        self.llm = None
        gc.collect()


class ServerEngine(Engine):
    name = "llama-server"

    def __init__(self, cfg, binary):
        self.cfg = cfg
        self.binary = binary
        self.proc = None
        self.port = 0

    def load(self, path):
        self.close()
        self.port = free_port()
        cmd = [self.binary, "-m", path, "--host", "127.0.0.1", "--port", str(self.port), "-c", str(self.cfg.ctx)]
        if self.cfg.threads:
            cmd += ["-t", str(self.cfg.threads)]
        if self.cfg.gpu_layers:
            cmd += ["-ngl", str(self.cfg.gpu_layers)]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 600
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError("llama-server завершился при загрузке модели")
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/health" % self.port, timeout=2) as r:
                    if r.status == 200:
                        return
            except Exception:
                time.sleep(0.5)
        raise RuntimeError("модель не загрузилась за 10 минут")

    def stream(self, messages, max_tokens, temperature, extra):
        body = json.dumps(dict(extra, messages=messages, max_tokens=max_tokens, temperature=temperature, stream=True)).encode()
        req = urllib.request.Request("http://127.0.0.1:%d/v1/chat/completions" % self.port, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=3600) as r:
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    chunk = json.loads(data)
                except ValueError:
                    continue
                choices = chunk.get("choices") or [{}]
                text = (choices[0].get("delta") or {}).get("content")
                if text:
                    yield text

    def close(self):
        proc, self.proc = self.proc, None
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                proc.kill()


def make_engine(args):
    try:
        return PyEngine(args)
    except ImportError:
        pass
    binary = args.server_bin or os.environ.get("LITMER_LLAMA_SERVER") or shutil.which("llama-server")
    if binary:
        return ServerEngine(args, binary)
    print("Не найден движок для запуска моделей. Установи любой из двух:")
    print("  pip install llama-cpp-python")
    print("  Termux: pkg install llama-cpp   (даёт llama-server)")
    sys.exit(1)


class Manager:
    def __init__(self, engine, models, ctx):
        self.engine = engine
        self.models = models
        self.ctx = ctx
        self.loaded = None
        self.lock = threading.Lock()

    def ensure(self, mid):
        if self.loaded != mid:
            self.loaded = None
            self.engine.load(self.by_id(mid)["path"])
            self.loaded = mid

    def by_id(self, mid):
        for m in self.models:
            if m["id"] == mid:
                return m
        return self.models[0]


def fit(messages, max_tokens, ctx):
    budget = max(256, ctx - max_tokens - 64)

    def cost(m):
        return len(m["content"]) // 3 + 8

    system = [m for m in messages if m["role"] == "system"][:1]
    rest = [m for m in messages if m["role"] != "system"]
    total = sum(cost(m) for m in system)
    kept = []
    for m in reversed(rest):
        c = cost(m)
        if not kept and c > budget:
            m = {"role": m["role"], "content": m["content"][-budget * 3:]}
            c = budget
        if kept and total + c > budget:
            break
        kept.append(m)
        total += c
    return system + kept[::-1]


def clean_messages(raw):
    out = []
    for m in raw if isinstance(raw, list) else []:
        if isinstance(m, dict) and m.get("role") in ("system", "user", "assistant") and isinstance(m.get("content"), str):
            out.append({"role": m["role"], "content": m["content"]})
    return out


def pdf_text(data):
    try:
        from pypdf import PdfReader
    except ImportError:
        return None
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def make_handler(manager):
    icon = base64.b64decode(ICON_B64)
    page = PAGE.replace("__ICON_B64__", ICON_B64).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        server_version = "Litmer/" + VERSION

        def log_message(self, *a):
            pass

        def reply(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def reply_json(self, code, obj):
            self.reply(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                self.reply(200, page, "text/html; charset=utf-8")
            elif path in ("/icon.png", "/favicon.ico"):
                self.reply(200, icon, "image/png")
            elif path == "/api/info":
                try:
                    import pypdf
                    pdf = True
                except ImportError:
                    pdf = False
                self.reply_json(200, {
                    "version": VERSION,
                    "engine": manager.engine.name,
                    "ctx": manager.ctx,
                    "pdf": pdf,
                    "active": manager.loaded or manager.models[0]["id"],
                    "models": [{"id": m["id"], "name": m["name"], "size": m["size"]} for m in manager.models],
                })
            else:
                self.reply(404, b"not found", "text/plain")

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                self.reply_json(413, {"error": "слишком большой запрос"})
                return
            raw = self.rfile.read(length) if length else b""
            path = self.path.split("?")[0]
            if path == "/api/pdf":
                try:
                    text = pdf_text(raw)
                except Exception:
                    self.reply_json(400, {"error": "не удалось прочитать PDF"})
                    return
                if text is None:
                    self.reply_json(501, {"error": "для PDF установи: pip install pypdf"})
                else:
                    self.reply_json(200, {"text": text})
                return
            try:
                req = json.loads(raw.decode("utf-8") or "{}")
            except ValueError:
                self.reply_json(400, {"error": "неверный JSON"})
                return
            if path == "/api/select":
                try:
                    with manager.lock:
                        manager.ensure(manager.by_id(req.get("id"))["id"])
                    self.reply_json(200, {"ok": True, "active": manager.loaded})
                except Exception as e:
                    self.reply_json(500, {"error": str(e)})
            elif path == "/api/chat":
                self.chat(req)
            else:
                self.reply(404, b"not found", "text/plain")

        def chat(self, req):
            mid = manager.by_id(req.get("model"))["id"]
            try:
                max_tokens = max(16, min(int(req.get("max_tokens") or 1024), manager.ctx // 2))
                temperature = max(0.0, min(float(req.get("temperature", 0.7)), 2.0))
                extra = {
                    "top_p": max(0.05, min(float(req.get("top_p", 0.95)), 1.0)),
                    "top_k": max(0, min(int(req.get("top_k", 40)), 200)),
                    "repeat_penalty": max(0.8, min(float(req.get("repeat_penalty", 1.1)), 2.0)),
                }
            except (TypeError, ValueError):
                self.reply_json(400, {"error": "неверные параметры"})
                return
            messages = fit(clean_messages(req.get("messages")), max_tokens, manager.ctx)
            if not messages:
                self.reply_json(400, {"error": "пустой запрос"})
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()

            def emit(obj):
                self.wfile.write(("data: " + json.dumps(obj, ensure_ascii=False) + "\n\n").encode("utf-8"))
                self.wfile.flush()

            try:
                with manager.lock:
                    if manager.loaded != mid:
                        emit({"status": "loading"})
                    manager.ensure(mid)
                    count = 0
                    first = last = 0.0
                    gen = manager.engine.stream(messages, max_tokens, temperature, extra)
                    try:
                        for tok in gen:
                            now = time.time()
                            if not count:
                                first = now
                            last = now
                            count += 1
                            emit({"t": tok})
                    finally:
                        gen.close()
                span = last - first
                tps = (count - 1) / span if count > 1 and span > 0.01 else 0.0
                emit({"done": True, "tokens": count, "tps": round(tps, 1)})
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception as e:
                try:
                    emit({"error": str(e)})
                except Exception:
                    pass

    return Handler


def main():
    args = parse_args()
    print(BANNER)
    paths = parse_paths(args.models) if args.models else ask_paths()
    err = check_paths(paths)
    if err:
        print(err)
        sys.exit(1)
    engine = make_engine(args)
    models = []
    for i, p in enumerate(paths):
        name = os.path.basename(p)
        models.append({"id": "m%d" % (i + 1), "name": name[:-5] if name.lower().endswith(".gguf") else name, "path": p, "size": os.path.getsize(p)})
    manager = Manager(engine, models, args.ctx)
    print("Движок: %s. Загружаю %s ..." % (engine.name, models[0]["name"]))
    try:
        manager.ensure(models[0]["id"])
    except Exception as e:
        print("Не удалось загрузить модель: %s" % e)
        engine.close()
        sys.exit(1)
    host = "127.0.0.1" if args.local else args.host
    handler = make_handler(manager)
    server = None
    for port in range(args.port, args.port + 20):
        try:
            server = ThreadingHTTPServer((host, port), handler)
            break
        except OSError:
            continue
    if server is None:
        print("Нет свободного порта рядом с %d." % args.port)
        engine.close()
        sys.exit(1)
    server.daemon_threads = True
    print("\nГотово. Открой в браузере:")
    print("  на этом устройстве:  http://127.0.0.1:%d" % port)
    if host != "127.0.0.1":
        print("  с других устройств:  http://%s:%d" % (lan_ip(), port))
        print("  Внимание: любой в твоей сети сможет пользоваться моделью. Для доступа только отсюда: --local")
    print("Остановить: Ctrl+C\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        engine.close()


PAGE = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0d0d0d">
<title>Litmer.py</title>
<link rel="icon" href="/icon.png">
<style>
:root{--bg:#0d0d0d;--s1:#171717;--s2:#222;--s3:#2e2e2e;--bd:#2a2a2a;--tx:#ececec;--mut:#8a8a8a;--acc:#fff;--accx:#000;--sh:0 18px 50px rgba(0,0,0,.55);--ease:cubic-bezier(.2,.8,.2,1);--inv:0}
:root[data-theme=light]{--bg:#f5f5f5;--s1:#fff;--s2:#ececec;--s3:#dcdcdc;--bd:#e0e0e0;--tx:#171717;--mut:#777;--acc:#111;--accx:#fff;--sh:0 18px 50px rgba(0,0,0,.16);--inv:1}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%;background:var(--bg);color:var(--tx);font-family:-apple-system,"Segoe UI",Inter,Roboto,"Helvetica Neue",system-ui,sans-serif;font-weight:500;overflow:hidden}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
svg{display:block;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
::selection{background:var(--acc);color:var(--accx)}
::-webkit-scrollbar{width:8px;height:8px}::-webkit-scrollbar-thumb{background:var(--s3);border-radius:8px}

#logo{position:fixed;left:14px;top:14px;width:44px;height:44px;border-radius:50%;background:var(--s1);border:1px solid var(--bd);display:grid;place-items:center;z-index:60;transition:transform .3s var(--ease),background .2s}
#logo img{width:26px;height:26px;display:block;filter:invert(var(--inv))}
#logo:hover{transform:rotate(-8deg) scale(1.06);background:var(--s2)}

#side{position:fixed;left:8px;top:8px;bottom:8px;width:296px;background:var(--s1);border:1px solid var(--bd);border-radius:22px;padding:66px 10px 10px;display:flex;flex-direction:column;transform:translateX(calc(-100% - 20px));transition:transform .4s var(--ease);z-index:50;min-height:0}
body.side #side{transform:none}
.row{display:flex;align-items:center;gap:10px;width:100%;height:40px;padding:0 12px;border-radius:14px;font-size:14.5px;text-align:left;transition:background .15s;flex:none}
.row:hover{background:var(--s2)}
.row svg{width:18px;height:18px;flex:none;opacity:.85}
.row.pill{background:linear-gradient(115deg,#fff,#d9d9d9);color:#000;font-weight:700;justify-content:center;border-radius:999px;margin-bottom:6px}
.row.pill:hover{filter:brightness(1.05);background:linear-gradient(115deg,#fff,#d9d9d9)}
:root[data-theme=light] .row.pill{background:#111;color:#fff}
#sq{display:none;width:100%;height:40px;background:var(--s2);border:0;outline:0;color:var(--tx);font:inherit;font-size:14.5px;border-radius:14px;padding:0 14px}
#sq.show{display:block;animation:fade .2s}
#sqRow.hide{display:none}
.lbl{font-size:11.5px;color:var(--mut);padding:14px 12px 6px;letter-spacing:.04em;text-transform:uppercase;flex:none}
#hist{list-style:none;overflow:auto;flex:1;min-height:0;padding:0;margin:0}
#hist li{display:flex;align-items:center;gap:6px;height:38px;padding:0 6px 0 12px;border-radius:12px;font-size:14px;cursor:pointer;transition:background .15s}
#hist li:hover{background:var(--s2)}#hist li.act{background:var(--s3)}
#hist li.grp{height:auto;padding:12px 12px 4px;font-size:11.5px;color:var(--mut);cursor:default;background:none!important}
#hist li.none{color:var(--mut);cursor:default;background:none!important}
#hist li span{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#hist li .dots{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;opacity:0;flex:none;transition:opacity .15s,background .15s}
#hist li .dots svg{width:16px;height:16px}
#hist li:hover .dots,#hist li.act .dots{opacity:.85}#hist li .dots:hover{background:var(--s3)}
@media (hover:none){#hist li .dots{opacity:.85}}
.foot{padding-top:8px;border-top:1px solid var(--bd);flex:none;margin-top:6px}

#app{height:100%;height:100dvh;display:flex;flex-direction:column;transition:margin-left .4s var(--ease)}
@media (min-width:821px){body.side #app{margin-left:312px}}
#top{height:70px;flex:none;display:flex;align-items:center;justify-content:center;pointer-events:none}
#inc{display:none;align-items:center;gap:8px;background:var(--s1);border:1px solid var(--bd);border-radius:999px;padding:7px 14px;font-size:13px;color:var(--mut);pointer-events:auto}
#inc svg{width:16px;height:16px}
body.incog #inc{display:flex}
#feed{flex:1;min-height:0;overflow:auto;scroll-behavior:smooth}
.col{max-width:800px;margin:0 auto;padding:6px 18px 24px}
#greetBox{display:none;text-align:center;margin-bottom:22px;padding:0 18px}
#greetBox h1{font-size:clamp(24px,3vw,34px);font-weight:700;letter-spacing:-.01em;animation:rise .6s var(--ease)}
#greetBox p{color:var(--mut);font-size:14.5px;margin-top:8px}
#dock{width:100%;max-width:836px;margin:0 auto;padding:0 18px 16px;flex:none}
.empty #feed{display:none}.empty #app{justify-content:center}.empty #greetBox{display:block}.empty #top{flex:none;height:0;min-height:0}.empty #dock{padding-bottom:0}
.empty #app::after{content:"";height:12vh;flex:none}
.chatting #greetBox{display:none}

#box{background:var(--s1);border:1px solid var(--bd);border-radius:26px;padding:6px;transition:border-color .2s,box-shadow .2s;position:relative}
#box:focus-within{border-color:var(--s3);box-shadow:0 0 0 4px rgba(127,127,127,.08)}
#files{display:flex;flex-wrap:wrap;gap:6px;padding:6px 8px 0}
#files:empty{display:none}
.fchip{background:var(--s2);border-radius:999px;padding:5px 6px 5px 12px;font-size:12.5px;display:flex;align-items:center;gap:6px;animation:fade .2s}
.fchip b{width:20px;height:20px;display:grid;place-items:center;border-radius:50%;background:var(--s3);font-size:11px;cursor:pointer;font-weight:600}
#ta{display:block;width:100%;background:none;border:0;outline:0;color:var(--tx);font:inherit;font-size:16px;resize:none;padding:10px 40px 6px 14px;line-height:1.45;max-height:220px;min-height:44px}
#ta::placeholder{color:var(--mut)}
#exp{position:absolute;right:10px;top:10px;width:28px;height:28px;border-radius:50%;display:none;place-items:center;color:var(--mut);transition:background .15s}
#exp:hover{background:var(--s2);color:var(--tx)}#exp svg{width:16px;height:16px}
#box.tall #exp,.full #exp{display:grid}
#bar{display:flex;align-items:center;gap:6px;padding:2px 2px 2px}
.sp{flex:1}
.pw{position:relative}
.rb{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:var(--s2);transition:background .15s,transform .15s,opacity .15s;flex:none}
.rb:hover{background:var(--s3)}.rb:active{transform:scale(.94)}
.rb svg{width:18px;height:18px}
.chip{display:flex;align-items:center;gap:6px;height:34px;padding:0 10px 0 13px;border-radius:999px;background:var(--s2);font-size:13px;white-space:nowrap;max-width:190px;transition:background .15s}
.chip span{overflow:hidden;text-overflow:ellipsis}
.chip svg{width:13px;height:13px;opacity:.6;flex:none}
.chip:hover{background:var(--s3)}
#send{background:var(--s3);color:var(--mut);cursor:default}
#send.ready,#send.stop{background:var(--acc);color:var(--accx);cursor:pointer}
#send.ready:hover,#send.stop:hover{filter:brightness(.92)}

.pop{position:absolute;bottom:calc(100% + 10px);left:0;min-width:230px;background:var(--s1);border:1px solid var(--bd);border-radius:18px;padding:6px;box-shadow:var(--sh);opacity:0;visibility:hidden;transform:translateY(6px) scale(.98);transform-origin:bottom left;transition:.18s var(--ease);z-index:30}
.pop.r{left:auto;right:0;transform-origin:bottom right}
.pop.show{opacity:1;visibility:visible;transform:none}
.pop .ph{display:none}
.pop button{display:flex;align-items:center;gap:10px;width:100%;text-align:left;padding:10px 12px;border-radius:12px;font-size:14px;transition:background .15s;white-space:nowrap}
.pop button:hover{background:var(--s2)}
.pop button svg{width:17px;height:17px;flex:none;opacity:.85}
.pop button .s{margin-left:auto;font-size:12px;color:var(--mut);padding-left:14px}
.pop button .ok{margin-left:auto;width:16px;height:16px}
#scrim{position:fixed;inset:0;background:rgba(0,0,0,.55);opacity:0;visibility:hidden;transition:.25s;z-index:25}

.u{background:var(--s2);border-radius:22px;padding:11px 18px;font-size:15.5px;line-height:1.5;max-width:78%;margin:18px 0 18px auto;width:fit-content;white-space:pre-wrap;word-break:break-word;animation:rise .3s var(--ease)}
.u small{display:block;font-size:12px;color:var(--mut);margin-bottom:3px}
.a{font-size:15.5px;line-height:1.65;word-break:break-word;animation:fade .25s}
.a p{margin:0 0 .75em}.a p:last-child{margin-bottom:0}
.a h4{font-size:16.5px;font-weight:700;margin:1em 0 .4em}
.a ul,.a ol{margin:0 0 .75em;padding-left:1.4em}.a li{margin:.15em 0}
.a pre{background:var(--s1);border:1px solid var(--bd);border-radius:14px;padding:14px 16px;overflow:auto;font:500 13px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;margin:.8em 0;position:relative;white-space:pre}
.a pre .cp{position:absolute;top:8px;right:8px;font-size:11px;background:var(--s2);border-radius:999px;padding:3px 10px;opacity:.75}
.a pre .cp:hover{opacity:1}
.a code.i{background:var(--s2);padding:1px 6px;border-radius:6px;font:500 .86em ui-monospace,Menlo,Consolas,monospace}
.a.err{color:#ff8f8f}
.think{border-left:2px solid var(--bd);padding:2px 0 2px 14px;margin:0 0 .9em;color:var(--mut);font-size:14px}
.think summary{cursor:pointer;list-style:none;font-size:13px;user-select:none}
.think summary::-webkit-details-marker{display:none}
.think summary::before{content:"▸ "}.think[open] summary::before{content:"▾ "}
.think div{margin-top:6px}
.wait{display:inline-flex;gap:5px;padding:8px 0}.wait i{width:7px;height:7px;border-radius:50%;background:var(--mut);animation:pulse 1s infinite}
.wait i:nth-child(2){animation-delay:.15s}.wait i:nth-child(3){animation-delay:.3s}
.note{color:var(--mut);font-size:13px}
.acts{display:flex;align-items:center;gap:2px;color:var(--mut);font-size:12px;margin:4px 0 22px -6px}
.acts button{width:30px;height:30px;display:grid;place-items:center;border-radius:50%;transition:color .15s,background .15s}
.acts button:hover{color:var(--tx);background:var(--s2)}.acts svg{width:16px;height:16px}
.acts span{margin-left:6px}

#toast{position:fixed;top:18px;left:50%;transform:translate(-50%,-30px);background:var(--acc);color:var(--accx);border-radius:999px;padding:10px 20px;font-size:13.5px;opacity:0;pointer-events:none;transition:.3s var(--ease);z-index:200;max-width:90vw}
#toast.show{opacity:1;transform:translate(-50%,0)}
#ctx{position:fixed;background:var(--s1);border:1px solid var(--bd);border-radius:16px;padding:5px;z-index:90;display:none;box-shadow:var(--sh);min-width:170px}
#ctx button{display:block;width:100%;text-align:left;padding:9px 12px;border-radius:10px;font-size:14px}
#ctx button:hover{background:var(--s2)}
#drop{position:fixed;inset:12px;border:2px dashed var(--mut);border-radius:26px;background:rgba(13,13,13,.82);display:none;place-items:center;font-size:18px;z-index:150;pointer-events:none}
:root[data-theme=light] #drop{background:rgba(245,245,245,.85)}
body.drag #drop{display:grid}

#modal{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:100;padding:16px}
#modal.show{display:flex;animation:fade .18s}
#mbox{background:var(--s1);border:1px solid var(--bd);border-radius:26px;width:min(780px,100%);height:min(580px,90dvh);display:grid;grid-template-columns:190px 1fr;overflow:hidden;box-shadow:var(--sh)}
#mbox.small{grid-template-columns:1fr;height:auto;width:min(440px,100%);padding:22px}
#mbox.small h3{font-size:17px;margin-bottom:14px}
#mnav{padding:18px 10px;border-right:1px solid var(--bd);display:flex;flex-direction:column;gap:2px;overflow:auto}
#mnav h3{font-size:16px;padding:2px 12px 14px;font-weight:700}
#mnav button{height:38px;border-radius:12px;padding:0 12px;text-align:left;font-size:14px;color:var(--mut);transition:background .15s,color .15s;flex:none}
#mnav button:hover{background:var(--s2);color:var(--tx)}
#mnav button.on{background:var(--s2);color:var(--tx)}
#mbody{padding:22px 24px;overflow:auto;position:relative}
#mx{position:absolute;right:12px;top:12px;width:32px;height:32px;border-radius:50%;display:grid;place-items:center}
#mx:hover{background:var(--s2)}#mx svg{width:16px;height:16px}
.fld{margin-bottom:20px}
.fld>label{display:flex;justify-content:space-between;font-size:13.5px;margin-bottom:8px}
.fld>label b{font-weight:600;color:var(--mut)}
.fld>label.chk{justify-content:flex-start}
.fld small{display:block;color:var(--mut);font-size:12.5px;margin-top:6px;line-height:1.5}
.inp,.fld textarea,#mbox.small input{width:100%;background:var(--s2);border:1px solid transparent;outline:0;color:var(--tx);font:inherit;font-size:14.5px;border-radius:14px;padding:11px 14px;transition:border-color .15s}
.inp:focus,.fld textarea:focus,#mbox.small input:focus{border-color:var(--s3)}
.fld textarea{resize:vertical;min-height:110px;line-height:1.5}
input[type=range]{width:100%;accent-color:var(--acc)}
.seg{display:flex;gap:6px;flex-wrap:wrap}
.seg button{height:36px;padding:0 16px;border-radius:999px;background:var(--s2);font-size:13.5px;transition:background .15s}
.seg button.on{background:var(--acc);color:var(--accx)}
.chk{display:flex;align-items:center;gap:10px;font-size:14px;cursor:pointer}
.chk input{width:18px;height:18px;accent-color:var(--acc)}
.btn{height:38px;padding:0 18px;border-radius:999px;background:var(--s2);font-size:13.5px;transition:background .15s}
.btn:hover{background:var(--s3)}
.btn.main{background:var(--acc);color:var(--accx)}.btn.main:hover{filter:brightness(.92);background:var(--acc)}
.btn.red{color:#ff8f8f}
.btns{display:flex;gap:8px;flex-wrap:wrap}
#mbox.small .btns{margin-top:18px}
.kv{font-size:13.5px;line-height:1.9;color:var(--mut)}.kv b{color:var(--tx);font-weight:600}

.full #dockwrap{position:fixed;inset:0;background:var(--bg);z-index:70;padding:14px;display:flex}
#dockwrap{display:contents}
.full #dock{max-width:none;padding:0;display:flex;flex:1}
.full #box{flex:1;display:flex;flex-direction:column}
.full #ta{flex:1;max-height:none;font-size:17px}

@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:.25;transform:scale(.8)}50%{opacity:1;transform:scale(1)}}

@media (max-width:820px){
  #side{left:0;top:0;bottom:0;width:100%;border-radius:0;border:0;padding-top:72px;transform:translateX(-100%)}
  .u{max-width:88%}
  #dock{padding:0 12px 12px}
  .col{padding:6px 14px 20px}
  .pop{position:fixed;left:0;right:0;bottom:0;border-radius:24px 24px 0 0;padding:6px 14px calc(18px + env(safe-area-inset-bottom));transform:translateY(100%);border-bottom:0;transform-origin:bottom}
  .pop,.pop.r{left:0;right:0;width:auto}
  .pop.show{transform:none}
  .pop .ph{display:block;text-align:center;font-weight:700;font-size:15.5px;padding:14px 0 10px}
  .pop button{height:52px;font-size:15.5px;background:var(--s2);margin-bottom:8px;border-radius:16px}
  .sheet #scrim{opacity:1;visibility:visible}
  #mbox{grid-template-columns:1fr;grid-template-rows:auto 1fr;height:92dvh;align-self:flex-end;border-radius:26px 26px 0 0}
  #modal{padding:0;align-items:flex-end}
  #mnav{flex-direction:row;border-right:0;border-bottom:1px solid var(--bd);padding:10px 12px;overflow-x:auto}
  #mnav h3{display:none}
  #mnav button{padding:0 14px}
  #mbox.small{border-radius:26px;align-self:center;margin:0 16px;height:auto}
  #modal:has(#mbox.small){align-items:center;padding:16px}
  .chip{max-width:130px}
}
</style>
</head>
<body class="empty">
<button id="logo" aria-label="Меню"><img src="data:image/png;base64,__ICON_B64__" alt="Litmer"></button>

<aside id="side">
  <button class="row pill" id="newChat"><svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>Новый чат</button>
  <button class="row" id="sqRow"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>Поиск</button>
  <input id="sq" type="text" placeholder="поиск по заголовкам" autocomplete="off">
  <div class="lbl">История</div>
  <ul id="hist"></ul>
  <div class="foot"><button class="row" id="setBtn"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z"/></svg>Настройки</button></div>
</aside>

<div id="app">
  <div id="top"><div id="inc"><svg viewBox="0 0 24 24"><path d="M5 20V10a7 7 0 0114 0v10l-2.5-2-2 2-2.5-2-2.5 2-2-2z"/><circle cx="9.5" cy="11" r=".8"/><circle cx="14.5" cy="11" r=".8"/></svg>Инкогнито</div></div>
  <div id="feed"><div class="col" id="msgs"></div></div>
  <div id="greetBox"><h1 id="greet"></h1><p id="sub">Напиши сообщение или перетащи файл</p></div>
  <div id="dockwrap"><div id="dock">
    <div id="box">
      <div id="files"></div>
      <textarea id="ta" rows="1" placeholder="Напиши сообщение…" autocomplete="off"></textarea>
      <button id="exp" aria-label="Развернуть"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
      <div id="bar">
        <div class="pw"><button class="rb" id="plus" aria-label="Добавить"><svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg></button><div class="pop" id="popPlus"></div></div>
        <div class="sp"></div>
        <div class="pw"><button class="chip" id="chipLen"><span id="lenLabel"></span><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></button><div class="pop r" id="popLen"></div></div>
        <div class="pw"><button class="chip" id="chipModel"><span id="modelLabel"></span><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></button><div class="pop r" id="popModel"></div></div>
        <button class="rb" id="send" aria-label="Отправить"></button>
      </div>
    </div>
  </div></div>
</div>

<div id="scrim"></div>
<div id="drop">Бросить файл сюда</div>
<input type="file" id="filePick" multiple accept=".txt,.md,.py,.js,.json,.csv,.log,.html,.css,.xml,.yml,.yaml,.c,.cpp,.h,.java,.kt,.rs,.go,.sh,.pdf,text/*" hidden>
<input type="file" id="importPick" accept=".json,application/json" hidden>
<div id="toast"></div>
<div id="ctx"></div>
<div id="modal"><div id="mbox"></div></div>

<script>
const $=s=>document.querySelector(s);
const ICO={
  copy:'<svg viewBox="0 0 24 24"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6.5A2.5 2.5 0 017.5 4H15"/></svg>',
  redo:'<svg viewBox="0 0 24 24"><path d="M20 12a8 8 0 11-2.6-5.9M20 4v5h-5"/></svg>',
  check:'<svg class="ok" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  up:'<svg viewBox="0 0 24 24"><path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/></svg>',
  stop:'<svg viewBox="0 0 24 24"><rect x="6.5" y="6.5" width="11" height="11" rx="2.5" fill="currentColor"/></svg>',
  dots:'<svg viewBox="0 0 24 24"><circle cx="12" cy="5" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="12" cy="19" r="1.2"/></svg>',
  file:'<svg viewBox="0 0 24 24"><path d="M14 3H7a2 2 0 00-2 2v14a2 2 0 002 2h10a2 2 0 002-2V8z"/><path d="M14 3v5h5"/></svg>',
  msg:'<svg viewBox="0 0 24 24"><path d="M5 5h14a1 1 0 011 1v9a1 1 0 01-1 1H10l-4 3.5V16H5a1 1 0 01-1-1V6a1 1 0 011-1z"/></svg>',
  ghost:'<svg viewBox="0 0 24 24"><path d="M5 20V10a7 7 0 0114 0v10l-2.5-2-2 2-2.5-2-2.5 2-2-2z"/><circle cx="9.5" cy="11" r=".8"/><circle cx="14.5" cy="11" r=".8"/></svg>',
  x:'<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>'
};
const LEN={short:{n:'Короткая',t:256,d:'до 256 ток.'},mid:{n:'Средняя',t:1024,d:'до 1024 ток.'},long:{n:'Длинная',t:4096,d:'до 4096 ток.'}};
const DEF={len:'mid',sys:'',temp:0.7,top_p:0.95,top_k:40,rep:1.1,theme:'dark',enter:true,model:null};
function lsGet(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}}
function lsSet(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
let info=null,chats=lsGet('litmer.chats',[]),cur=null,incog=false,busy=false,ctrl=null,files=[];
let cfg=Object.assign({},DEF,lsGet('litmer.cfg',{}));
const coarse=matchMedia('(pointer:coarse)').matches;
const mob=()=>matchMedia('(max-width:820px)').matches;

function esc(s){return s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
function inl(s){return esc(s).replace(/`([^`\n]+)`/g,'<code class="i">$1</code>').replace(/\*\*([^*\n]+)\*\*/g,'<b>$1</b>').replace(/(^|[\s(])\*([^*\s][^*\n]*)\*/g,'$1<i>$2</i>')}
function blk(p){
  let out='',list='',para=[];
  const eL=()=>{if(list){out+='</'+list+'>';list=''}};
  const eP=()=>{if(para.length){out+='<p>'+para.join('<br>')+'</p>';para=[]}};
  p.split('\n').forEach(line=>{
    let m;
    if(m=line.match(/^#{1,4}\s+(.*)/)){eP();eL();out+='<h4>'+inl(m[1])+'</h4>'}
    else if(m=line.match(/^\s*[-*]\s+(.*)/)){eP();if(list!=='ul'){eL();out+='<ul>';list='ul'}out+='<li>'+inl(m[1])+'</li>'}
    else if(m=line.match(/^\s*\d+[.)]\s+(.*)/)){eP();if(list!=='ol'){eL();out+='<ol>';list='ol'}out+='<li>'+inl(m[1])+'</li>'}
    else if(!line.trim()){eP();eL()}
    else{eL();para.push(inl(line))}
  });
  eP();eL();return out;
}
function md(t){
  return t.split('```').map((p,i)=>{
    if(i%2){const nl=p.indexOf('\n');const body=nl>=0?p.slice(nl+1):p;return '<pre><button class="cp" data-cp>copy</button><code>'+esc(body.replace(/\n$/,''))+'</code></pre>'}
    return blk(p);
  }).join('');
}
function renderMsg(t){
  const m=t.match(/^\s*<think>([\s\S]*?)(<\/think>|$)/);
  if(!m)return md(t);
  const done=!!m[2];
  return '<details class="think"'+(done?'':' open')+'><summary>'+(done?'Размышления':'Думаю…')+'</summary><div>'+md(m[1].trim())+'</div></details>'+md(t.slice(m[0].length));
}
function copyText(t){
  if(navigator.clipboard&&window.isSecureContext){return navigator.clipboard.writeText(t).then(()=>true,()=>false)}
  const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();
  let ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return Promise.resolve(ok);
}
let toastT;
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('show');clearTimeout(toastT);toastT=setTimeout(()=>e.classList.remove('show'),2300)}
function greet(){const h=new Date().getHours();const w=h>=5&&h<12?'утром':h<18&&h>=12?'днём':h>=18&&h<23?'вечером':'ночью';$('#greet').textContent='Привет! Поболтаем '+w+'?'}
function save(){if(!incog)lsSet('litmer.chats',chats.slice(0,300))}
function cfgSave(){lsSet('litmer.cfg',cfg)}
function applyTheme(){
  const t=cfg.theme==='auto'?(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'):cfg.theme;
  document.documentElement.setAttribute('data-theme',t);
  document.querySelector('meta[name=theme-color]').content=t==='light'?'#f5f5f5':'#0d0d0d';
}

function setMode(){document.body.classList.toggle('empty',!(cur&&cur.msgs.length));document.body.classList.toggle('chatting',!!(cur&&cur.msgs.length))}
function sideOpen(v){document.body.classList.toggle('side',v)}

function grpOf(ts){
  const d=new Date();d.setHours(0,0,0,0);const t0=d.getTime();
  if(ts>=t0)return 'Сегодня';if(ts>=t0-864e5)return 'Вчера';if(ts>=t0-6*864e5)return 'Неделя';return 'Раньше';
}
function renderHist(){
  const q=$('#sq').value.trim().toLowerCase();const ul=$('#hist');ul.innerHTML='';
  const list=chats.filter(c=>!q||c.title.toLowerCase().includes(q));
  if(!list.length){const li=document.createElement('li');li.className='none';li.textContent=q?'ничего не найдено':'пока пусто';ul.appendChild(li);return}
  let g='';
  list.forEach(c=>{
    const gg=grpOf(c.ts||0);
    if(gg!==g){g=gg;const h=document.createElement('li');h.className='grp';h.textContent=g;ul.appendChild(h)}
    const li=document.createElement('li');if(cur&&cur.id===c.id)li.className='act';
    li.innerHTML='<span></span><div class="dots">'+ICO.dots+'</div>';
    li.firstChild.textContent=c.title;
    li.onclick=e=>{if(e.target.closest('.dots')){e.stopPropagation();openCtx(e,c);return}openChat(c.id)};
    ul.appendChild(li);
  });
}
function openCtx(e,c){
  const m=$('#ctx');m.innerHTML='<button data-a="r">Переименовать</button><button data-a="d">Удалить</button>';
  const r=e.target.closest('.dots').getBoundingClientRect();m.style.display='block';
  m.style.left=Math.max(8,Math.min(r.left,innerWidth-190))+'px';m.style.top=Math.min(r.bottom+4,innerHeight-110)+'px';
  m.onclick=ev=>{const a=ev.target.dataset.a;m.style.display='none';
    if(a==='r')askText('Название чата',c.title,v=>{c.title=v||c.title;save();renderHist()});
    if(a==='d'){chats=chats.filter(x=>x.id!==c.id);if(cur&&cur.id===c.id)newChat(true);save();renderHist()}};
}
function closePops(){document.querySelectorAll('.pop').forEach(p=>p.classList.remove('show'));document.body.classList.remove('sheet')}
document.addEventListener('click',e=>{
  if(!e.target.closest('#ctx')&&!e.target.closest('.dots'))$('#ctx').style.display='none';
  if(!e.target.closest('.pw'))closePops();
  const cp=e.target.closest('[data-cp]');
  if(cp){copyText(cp.parentElement.querySelector('code').textContent).then(ok=>toast(ok?'Скопировано':'Не удалось скопировать'))}
});
$('#scrim').onclick=closePops;

function openModal(small){$('#mbox').className=small?'small':'';$('#modal').classList.add('show')}
function closeModal(){$('#modal').classList.remove('show')}
function askText(title,val,cb){
  openModal(true);
  $('#mbox').innerHTML='<h3></h3><input type="text" id="mIn"><div class="btns"><button class="btn main" id="mOk">Сохранить</button><button class="btn" id="mNo">Отмена</button></div>';
  $('#mbox h3').textContent=title;const i=$('#mIn');i.value=val||'';setTimeout(()=>{i.focus();i.select()},30);
  const done=ok=>{closeModal();if(ok)cb(i.value.trim())};
  $('#mOk').onclick=()=>done(true);$('#mNo').onclick=()=>done(false);i.onkeydown=e=>{if(e.key==='Enter')done(true);if(e.key==='Escape')done(false)};
}
$('#modal').addEventListener('mousedown',e=>{if(e.target.id==='modal')closeModal()});

function newChat(keep){
  if(busy&&ctrl)ctrl.abort();
  cur=null;files=[];renderFiles();$('#msgs').innerHTML='';setMode();renderHist();if(mob()&&!keep)sideOpen(false);$('#ta').focus();
}
function openChat(id){
  if(busy&&ctrl)ctrl.abort();
  cur=chats.find(c=>c.id===id)||null;renderFeed();setMode();renderHist();if(mob())sideOpen(false);
}
function actsFor(m,last){
  const d=document.createElement('div');d.className='acts';
  const st=m.tps?(m.tps+' t/s'+(m.tok?' · '+m.tok+' ток.':'')):'';
  d.innerHTML='<button data-k="c" title="Копировать">'+ICO.copy+'</button>'+(last?'<button data-k="r" title="Ещё раз">'+ICO.redo+'</button>':'')+(st?'<span>'+st+'</span>':'');
  d.onclick=e=>{const b=e.target.closest('button');if(!b)return;
    if(b.dataset.k==='c')copyText(m.content).then(ok=>toast(ok?'Скопировано':'Не удалось скопировать'));
    if(b.dataset.k==='r')regen()};
  return d;
}
function renderFeed(){
  const f=$('#msgs');f.innerHTML='';if(!cur)return;
  cur.msgs.forEach((m,i)=>{
    if(m.role==='user'){const d=document.createElement('div');d.className='u';
      if(m.names&&m.names.length){const s=document.createElement('small');s.textContent=m.names.join(', ');d.appendChild(s)}
      d.appendChild(document.createTextNode(m.shown!==undefined?m.shown:m.content));f.appendChild(d)}
    else{const a=document.createElement('div');a.className='a'+(m.err?' err':'');a.innerHTML=renderMsg(m.content);f.appendChild(a);f.appendChild(actsFor(m,i===cur.msgs.length-1))}
  });
  scrollEnd(true);
}
function scrollEnd(force){const f=$('#feed');if(force||f.scrollHeight-f.scrollTop-f.clientHeight<140)f.scrollTop=f.scrollHeight}
function renderFiles(){
  const b=$('#files');b.innerHTML='';
  files.forEach((fl,i)=>{const c=document.createElement('div');c.className='fchip';c.innerHTML='<span></span><b>✕</b>';c.firstChild.textContent=fl.name;c.lastChild.onclick=()=>{files.splice(i,1);renderFiles();ready()};b.appendChild(c)});
  ready();
}
async function addFiles(list){
  for(const f of list){
    try{
      let text;
      if(/\.pdf$/i.test(f.name)){
        if(info&&!info.pdf){toast('Для PDF: pip install pypdf');continue}
        const r=await fetch('/api/pdf',{method:'POST',body:await f.arrayBuffer()});const j=await r.json();
        if(!r.ok){toast(j.error||'Не удалось прочитать PDF');continue}text=j.text;
      }else text=await f.text();
      if(text.length>300000){text=text.slice(0,300000);toast('Файл обрезан до 300 тыс. символов')}
      files.push({name:f.name,text});
    }catch(e){toast('Не удалось прочитать '+f.name)}
  }
  renderFiles();
}

function ready(){const b=$('#send');if(busy){b.className='rb stop';return}b.className='rb'+(($('#ta').value.trim()||files.length)?' ready':'')}
function autosize(){
  const t=$('#ta');t.style.height='auto';t.style.height=Math.min(t.scrollHeight,220)+'px';
  $('#box').classList.toggle('tall',t.scrollHeight>96);ready();
}
$('#ta').addEventListener('input',autosize);
$('#ta').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!coarse&&cfg.enter){e.preventDefault();send()}});
$('#exp').onclick=()=>{document.body.classList.toggle('full');$('#ta').focus()};

function setBusy(b){busy=b;$('#send').innerHTML=b?ICO.stop:ICO.up;$('#send').setAttribute('aria-label',b?'Остановить':'Отправить');ready()}
$('#send').onclick=()=>{if(busy){if(ctrl)ctrl.abort();return}send()};

async function send(){
  if(busy)return;
  const text=$('#ta').value.trim();if(!text&&!files.length)return;
  if(!cur){cur={id:Date.now().toString(36),title:(text||files[0].name).slice(0,40),ts:Date.now(),msgs:[]};if(!incog)chats.unshift(cur)}
  cur.ts=Date.now();
  let content=text;
  files.slice().reverse().forEach(f=>{content='Файл «'+f.name+'»:\n```\n'+f.text+'\n```\n\n'+content});
  cur.msgs.push({role:'user',content,shown:text,names:files.map(f=>f.name)});
  $('#ta').value='';files=[];renderFiles();autosize();
  document.body.classList.remove('full');
  setMode();renderFeed();save();renderHist();
  await generate();
}
async function regen(){
  if(busy||!cur)return;
  while(cur.msgs.length&&cur.msgs[cur.msgs.length-1].role==='assistant')cur.msgs.pop();
  if(!cur.msgs.length)return;renderFeed();await generate();
}
async function generate(){
  const f=$('#msgs');const a=document.createElement('div');a.className='a';a.innerHTML='<div class="wait"><i></i><i></i><i></i></div>';f.appendChild(a);scrollEnd(true);
  const m={role:'assistant',content:''};setBusy(true);ctrl=new AbortController();
  const payload=[];if(cfg.sys.trim())payload.push({role:'system',content:cfg.sys.trim()});cur.msgs.forEach(x=>payload.push({role:x.role,content:x.content}));
  let raf=0;const draw=()=>{raf=0;a.innerHTML=renderMsg(m.content);scrollEnd(false)};
  try{
    const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},signal:ctrl.signal,body:JSON.stringify({model:cfg.model,messages:payload,max_tokens:LEN[cfg.len].t,temperature:cfg.temp,top_p:cfg.top_p,top_k:cfg.top_k,repeat_penalty:cfg.rep})});
    if(!r.ok){const j=await r.json().catch(()=>({}));throw new Error(j.error||('HTTP '+r.status))}
    const rd=r.body.getReader(),dec=new TextDecoder();let buf='';
    for(;;){
      const {value,done}=await rd.read();if(done)break;buf+=dec.decode(value,{stream:true});
      let i;while((i=buf.indexOf('\n\n'))>=0){
        const line=buf.slice(0,i);buf=buf.slice(i+2);if(!line.startsWith('data:'))continue;
        const o=JSON.parse(line.slice(5));
        if(o.status==='loading')a.innerHTML='<div class="wait"><i></i><i></i><i></i></div><div class="note">загружаю модель…</div>';
        if(o.t){m.content+=o.t;if(!raf)raf=requestAnimationFrame(draw)}
        if(o.done){m.tps=o.tps||0;m.tok=o.tokens||0}
        if(o.error){throw new Error(o.error)}
      }
    }
  }catch(e){
    if(e.name!=='AbortError'){m.err=true;m.content=(m.content?m.content+'\n\n':'')+'Ошибка: '+e.message}
  }
  if(raf)cancelAnimationFrame(raf);
  setBusy(false);ctrl=null;
  if(m.content){cur.msgs.push(m);save()}
  renderFeed();renderHist();
}

function fillPop(id,title,items,onPick){
  const p=$(id);p.innerHTML='<div class="ph"></div>';p.firstChild.textContent=title;
  items.forEach(it=>{
    const b=document.createElement('button');b.innerHTML=(it.ico||'')+'<span></span>'+(it.s?'<em class="s" style="font-style:normal"></em>':'')+(it.on?ICO.check:'');
    b.querySelector('span').textContent=it.label;if(it.s)b.querySelector('.s').textContent=it.s;
    b.onclick=e=>{e.stopPropagation();closePops();onPick(it.id)};p.appendChild(b);
  });
}
function togglePop(id,e){
  e.stopPropagation();
  const p=$(id);const open=p.classList.contains('show');closePops();
  if(!open){p.classList.add('show');if(mob())document.body.classList.add('sheet')}
}
function fmtSize(b){return b>=1e9?(b/1e9).toFixed(1)+' ГБ':Math.round(b/1e6)+' МБ'}
function renderChips(){
  $('#lenLabel').textContent=LEN[cfg.len].n;
  fillPop('#popLen','Длина ответа',Object.keys(LEN).map(k=>({id:k,label:LEN[k].n,s:LEN[k].d,on:k===cfg.len})),k=>{cfg.len=k;cfgSave();renderChips()});
  if(info){
    const mm=info.models.find(x=>x.id===cfg.model)||info.models[0];cfg.model=mm.id;
    $('#modelLabel').textContent=mm.name;
    fillPop('#popModel','Модель',info.models.map(x=>({id:x.id,label:x.name,s:fmtSize(x.size),on:x.id===cfg.model})),pickModel);
    $('#sub').textContent=info.models.length>1?'Модель: '+mm.name+' · Напиши сообщение или перетащи файл':'Напиши сообщение или перетащи файл';
  }else $('#modelLabel').textContent='модель';
  fillPop('#popPlus','Добавить',[
    {id:'file',label:'Прикрепить файл',ico:ICO.file},
    {id:'sys',label:'Системное сообщение',ico:ICO.msg},
    {id:'inc',label:'Режим инкогнито',ico:ICO.ghost,on:incog}
  ],k=>{
    if(k==='file')$('#filePick').click();
    if(k==='sys')openSettings('gen');
    if(k==='inc'){incog=!incog;document.body.classList.toggle('incog',incog);newChat(true);renderChips();toast(incog?'Инкогнито: чаты не сохраняются':'Инкогнито выключен')}
  });
}
async function pickModel(id){
  if(id===cfg.model)return;cfg.model=id;cfgSave();renderChips();
  toast('Загружаю модель…');
  try{const r=await fetch('/api/select',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id})});const j=await r.json();toast(r.ok?'Модель готова':(j.error||'Не удалось загрузить'))}catch(e){toast('Нет связи с сервером')}
}
$('#plus').onclick=e=>togglePop('#popPlus',e);
$('#chipLen').onclick=e=>togglePop('#popLen',e);
$('#chipModel').onclick=e=>togglePop('#popModel',e);
$('#filePick').onchange=e=>{addFiles([...e.target.files]);e.target.value=''};

let dragN=0;
addEventListener('dragenter',e=>{e.preventDefault();dragN++;document.body.classList.add('drag')});
addEventListener('dragleave',e=>{dragN=Math.max(0,dragN-1);if(!dragN)document.body.classList.remove('drag')});
addEventListener('dragover',e=>e.preventDefault());
addEventListener('drop',e=>{e.preventDefault();dragN=0;document.body.classList.remove('drag');if(e.dataTransfer.files.length)addFiles([...e.dataTransfer.files])});

$('#logo').onclick=()=>sideOpen(!document.body.classList.contains('side'));
$('#newChat').onclick=()=>newChat();
$('#sqRow').onclick=()=>{$('#sqRow').classList.add('hide');const s=$('#sq');s.classList.add('show');s.focus()};
$('#sq').oninput=renderHist;
$('#sq').onblur=()=>{if(!$('#sq').value){$('#sq').classList.remove('show');$('#sqRow').classList.remove('hide')}};
$('#setBtn').onclick=()=>openSettings('gen');

function fld(label,html,hint,val){return '<div class="fld"><label><span>'+label+'</span>'+(val!==undefined?'<b id="v_'+val+'"></b>':'')+'</label>'+html+(hint?'<small>'+hint+'</small>':'')+'</div>'}
function rng(label,key,min,max,step,hint){return fld(label,'<input type="range" data-k="'+key+'" min="'+min+'" max="'+max+'" step="'+step+'">',hint,key)}
function seg(items,sel){return '<div class="seg">'+items.map(i=>'<button data-v="'+i[0]+'"'+(i[0]===sel?' class="on"':'')+'>'+i[1]+'</button>').join('')+'</div>'}
const TABS=[['gen','Общие'],['smp','Генерация'],['dat','Данные'],['abt','О программе']];
function openSettings(tab){
  openModal(false);closePops();
  $('#mbox').innerHTML='<div id="mnav"><h3>Настройки</h3>'+TABS.map(t=>'<button data-t="'+t[0]+'">'+t[1]+'</button>').join('')+'</div><div id="mbody"><button id="mx" aria-label="Закрыть">'+ICO.x+'</button><div id="mc"></div></div>';
  $('#mnav').onclick=e=>{const b=e.target.closest('button');if(b)tabTo(b.dataset.t)};
  $('#mx').onclick=closeModal;
  tabTo(tab||'gen');
}
function tabTo(t){
  document.querySelectorAll('#mnav button').forEach(b=>b.classList.toggle('on',b.dataset.t===t));
  const c=$('#mc');
  if(t==='gen'){
    c.innerHTML=fld('Тема',seg([['dark','Тёмная'],['light','Светлая'],['auto','Системная']],cfg.theme))+
      fld('Системное сообщение','<textarea id="sSys" placeholder="Например: отвечай кратко и по делу"></textarea>','Добавляется в начало каждого диалога.')+
      '<div class="fld"><label class="chk"><input type="checkbox" id="sEnter"><span>Enter отправляет сообщение</span></label><small>На сенсорных экранах Enter всегда переносит строку.</small></div>';
    $('#sSys').value=cfg.sys;$('#sSys').oninput=e=>{cfg.sys=e.target.value;cfgSave()};
    $('#sEnter').checked=cfg.enter;$('#sEnter').onchange=e=>{cfg.enter=e.target.checked;cfgSave()};
    c.querySelector('.seg').onclick=e=>{const b=e.target.closest('button');if(!b)return;cfg.theme=b.dataset.v;cfgSave();applyTheme();c.querySelectorAll('.seg button').forEach(x=>x.classList.toggle('on',x===b))};
  }
  if(t==='smp'){
    c.innerHTML=rng('Температура','temp',0,1.5,0.05,'Ниже — точнее и суше, выше — разнообразнее.')+rng('Top-P','top_p',0.1,1,0.05)+rng('Top-K','top_k',0,100,1,'0 — отключить.')+rng('Штраф повторов','rep',1,1.6,0.01)+
      '<div class="btns"><button class="btn" id="sRst">Сбросить</button></div>';
    const sync=()=>c.querySelectorAll('input[type=range]').forEach(r=>{r.value=cfg[r.dataset.k];$('#v_'+r.dataset.k).textContent=cfg[r.dataset.k]});
    c.oninput=e=>{const r=e.target.closest('input[type=range]');if(!r)return;cfg[r.dataset.k]=parseFloat(r.value);$('#v_'+r.dataset.k).textContent=r.value;cfgSave()};
    $('#sRst').onclick=()=>{['temp','top_p','top_k','rep'].forEach(k=>cfg[k]=DEF[k]);cfgSave();sync()};
    sync();
  }
  if(t==='dat'){
    c.innerHTML='<div class="fld"><div class="btns"><button class="btn" id="dEx">Экспорт чатов</button><button class="btn" id="dIm">Импорт чатов</button></div><small>Чаты хранятся только в этом браузере.</small></div><div class="fld"><div class="btns"><button class="btn red" id="dClr">Очистить историю</button></div></div>';
    $('#dEx').onclick=()=>{const b=new Blob([JSON.stringify(chats)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='litmer-chats.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)};
    $('#dIm').onclick=()=>$('#importPick').click();
    $('#dClr').onclick=()=>{if(confirm('Удалить всю историю чатов в этом браузере?')){chats=[];save();newChat(true);toast('История очищена')}};
  }
  if(t==='abt'){
    const mm=info?info.models.find(x=>x.id===cfg.model):null;
    c.innerHTML=info?'<div class="kv">Litmer.py <b>'+esc(info.version)+'</b><br>Движок: <b>'+esc(info.engine)+'</b><br>Контекст: <b>'+info.ctx+'</b> ток.<br>Модель: <b>'+esc(mm?mm.name:'—')+'</b><br>Загружено моделей: <b>'+info.models.length+'</b><br>PDF: <b>'+(info.pdf?'да':'нет (pip install pypdf)')+'</b><br>Лицензия: <b>личное использование</b></div>':'<div class="kv">Сервер недоступен</div>';
  }
}
$('#importPick').onchange=async e=>{
  const f=e.target.files[0];e.target.value='';if(!f)return;
  try{
    const arr=JSON.parse(await f.text());if(!Array.isArray(arr))throw 0;
    const ids=new Set(chats.map(c=>c.id));let n=0;
    arr.forEach(c=>{if(c&&c.id&&Array.isArray(c.msgs)&&!ids.has(c.id)){chats.push({id:String(c.id),title:String(c.title||'Чат').slice(0,80),ts:+c.ts||Date.now(),msgs:c.msgs.filter(m=>m&&typeof m.content==='string'&&(m.role==='user'||m.role==='assistant'))});n++}});
    chats.sort((a,b)=>(b.ts||0)-(a.ts||0));save();renderHist();toast('Импортировано чатов: '+n);
  }catch(x){toast('Не удалось прочитать файл')}
};
addEventListener('keydown',e=>{if(e.key==='Escape'){closeModal();closePops();document.body.classList.remove('full');if(mob())sideOpen(false)}});

(async function init(){
  applyTheme();greet();setMode();renderHist();renderChips();setBusy(false);autosize();
  try{const r=await fetch('/api/info');info=await r.json();renderChips()}catch(e){toast('Сервер недоступен')}
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
