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

    def stream(self, messages, max_tokens, temperature):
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

    def stream(self, messages, max_tokens, temperature):
        for chunk in self.llm.create_chat_completion(messages=messages, max_tokens=max_tokens, temperature=temperature, stream=True):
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

    def stream(self, messages, max_tokens, temperature):
        body = json.dumps({"messages": messages, "max_tokens": max_tokens, "temperature": temperature, "stream": True}).encode()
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
                    gen = manager.engine.stream(messages, max_tokens, temperature)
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
<meta name="theme-color" content="#000000">
<title>Litmer.py</title>
<link rel="icon" href="/icon.png">
<style>
:root{--bg:#000;--panel:#3b3b3b;--panel2:#4a4a4a;--chip:#3a3a3a;--mut:#8b8b8b;--ease:cubic-bezier(.2,.8,.2,1)}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}
html,body{height:100%;background:var(--bg);color:#fff;font-family:"Montserrat Alternates","Nunito","Segoe UI Rounded","Segoe UI",system-ui,-apple-system,sans-serif;font-weight:700;overflow:hidden}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
svg{display:block;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
::selection{background:#fff;color:#000}
::-webkit-scrollbar{width:8px;height:8px}::-webkit-scrollbar-thumb{background:#4a4a4a;border-radius:8px}

#app{height:100%;height:100dvh;display:grid;grid-template-columns:clamp(300px,30vw,420px) 1fr;grid-template-rows:92px 1fr}
header{grid-column:1/3;grid-row:1;display:flex;align-items:center;justify-content:space-between;padding:0 30px;z-index:5}
#logo{width:50px;height:50px;padding:0;transition:transform .3s var(--ease)}
#logo img{width:100%;height:100%;display:block}
#logo:hover{transform:rotate(-6deg) scale(1.05)}
.top-actions{display:flex;gap:26px;font-size:15px;align-items:center}
.top-actions button{opacity:.92;transition:opacity .2s,background .2s,color .2s;border-radius:999px;padding:7px 14px}
.top-actions button:hover{opacity:1;background:#1c1c1c}
.top-actions button.on{background:#fff;color:#000}
#moreBtn{display:none}

aside{grid-column:1;grid-row:2;position:relative;background:var(--panel);border-top-right-radius:120px;padding:34px 22px 18px;display:flex;flex-direction:column;min-height:0;z-index:4}
.pill-white{background:linear-gradient(115deg,#fff 0%,#ececec 45%,#c6c6c6 100%);color:#000;border-radius:999px;padding:15px 28px;font-size:19px;align-self:flex-start;transition:transform .25s var(--ease),filter .2s}
.pill-white:hover{filter:brightness(1.06)}.pill-white:active{transform:scale(.97)}
.side-h{display:flex;align-items:center;justify-content:space-between;margin:24px 8px 8px;font-size:17px;height:36px}
.side-h .ic{width:34px;height:34px;display:grid;place-items:center;border-radius:50%;opacity:.85;transition:background .2s}
.side-h .ic:hover{background:#4a4a4a;opacity:1}
.side-h .ic svg{width:19px;height:19px}
#search{display:none;width:100%;background:#2f2f2f;border:0;outline:0;color:#fff;font:inherit;font-size:16px;border-radius:999px;padding:11px 18px;margin:0 0 8px}
#search.show{display:block;animation:fade .25s var(--ease)}
#hist{list-style:none;overflow:auto;flex:1;display:flex;flex-direction:column;gap:5px;padding:0 0 10px;margin:0}
#hist li{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:13px 10px 13px 20px;border-radius:999px;font-size:17px;cursor:pointer;transition:background .2s;flex:none}
#hist li:hover{background:#444}#hist li.act{background:var(--panel2)}
#hist li span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#hist li .dots{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;opacity:0;transition:opacity .2s,background .2s;flex:none}
#hist li:hover .dots,#hist li.act .dots{opacity:.9}#hist li .dots:hover{background:#5a5a5a}
@media (hover:none){#hist li .dots{opacity:.9}}
#hist .none{color:var(--mut);font-size:15px;padding:10px 20px;cursor:default}
#hist .none:hover{background:none}
.side-foot{display:flex;align-items:center}
#settingsBtn{display:flex;align-items:center;gap:10px;font-size:19px;padding:10px 8px;border-radius:999px;transition:opacity .2s}
#settingsBtn svg{display:none;width:30px;height:30px}
#back{display:none}

main{grid-column:2;grid-row:2;position:relative;min-height:0;min-width:0}
#stage{height:100%;display:flex;flex-direction:column;align-items:center;padding:0 24px 20px}
#greetBox{text-align:center;margin-bottom:26px}
#greetBox h1{font-size:clamp(22px,2.6vw,34px);line-height:1.2;animation:rise .6s var(--ease)}
#greetBox p{color:var(--mut);font-size:15px;margin-top:8px}
.empty #stage{justify-content:center}.empty #feed{display:none}.chatting #greetBox{display:none}
#feed{flex:1;min-height:0;width:100%;max-width:860px;overflow:auto;padding:10px 6px 22px;scroll-behavior:smooth}
#composer{width:100%;max-width:880px;position:relative}
.hint{display:none;text-align:right;font-size:14px;margin:0 22px 8px;color:#e8e8e8;cursor:pointer}
.box{background:var(--chip);border-radius:999px;display:flex;align-items:flex-end;gap:10px;padding:9px 9px 9px 28px;transition:border-radius .25s var(--ease)}
.box.multi{border-radius:32px}
.box textarea{flex:1;background:none;border:0;outline:0;color:#fff;font:inherit;font-size:19px;resize:none;max-height:210px;padding:13px 0 12px;line-height:1.3}
.box textarea::placeholder{color:#777}
.btns{display:flex;background:#585858;border-radius:999px;position:relative;flex:none}
.btns button{width:60px;height:50px;display:grid;place-items:center;transition:background .2s,transform .2s}
#plus{border-radius:999px 0 0 999px}#send{border-radius:0 999px 999px 0}
.btns button+button{border-left:2px solid #3a3a3a}
.btns button:hover{background:#666}.btns button:active{transform:scale(.95)}
.btns svg{width:24px;height:24px}
.files{display:flex;flex-wrap:wrap;gap:8px;margin:0 8px 10px}
.fchip{background:#2b2b2b;border-radius:999px;padding:7px 8px 7px 16px;font-size:13px;display:flex;align-items:center;gap:8px;animation:fade .25s}
.fchip b{width:22px;height:22px;display:grid;place-items:center;border-radius:50%;background:#444;font-size:12px;cursor:pointer}
.chips{display:flex;gap:10px;justify-content:center;margin-top:12px;flex-wrap:wrap}
.chip{background:var(--chip);border-radius:999px;padding:9px 18px;font-size:15px;position:relative;transition:background .2s;cursor:pointer;user-select:none}
.chip:hover{background:#444}
.pop{position:absolute;top:calc(100% + 8px);left:0;background:var(--chip);border-radius:22px;padding:8px;min-width:210px;opacity:0;visibility:hidden;transform:translateY(-6px);transition:.2s var(--ease);z-index:30;text-align:left;box-shadow:0 18px 50px rgba(0,0,0,.6)}
.pop.up{top:auto;bottom:calc(100% + 8px);transform:translateY(6px)}
.pop.show{opacity:1;visibility:visible;transform:none}
.pop button{display:flex;align-items:center;justify-content:space-between;gap:16px;width:100%;text-align:left;padding:10px 14px;border-radius:14px;font-size:15px;transition:background .15s;white-space:nowrap}
.pop button:hover{background:#4a4a4a}
.pop .small{font-size:12px;color:var(--mut);padding:6px 14px 4px}
.pop svg{width:18px;height:18px}
#fileBubble{position:absolute;bottom:calc(100% + 16px);right:6px;background:var(--chip);border-radius:22px;padding:14px 14px 12px;width:240px;opacity:0;visibility:hidden;transform:translateY(8px) scale(.97);transform-origin:bottom right;transition:.25s var(--ease);z-index:30;box-shadow:0 18px 50px rgba(0,0,0,.6)}
#fileBubble.show{opacity:1;visibility:visible;transform:none}
#fileBubble::before,#fileBubble::after{content:"";position:absolute;background:var(--chip);border-radius:50%}
#fileBubble::before{width:14px;height:14px;left:-14px;bottom:-14px}
#fileBubble::after{width:8px;height:8px;left:-26px;bottom:-22px}
#fileBubble h4{font-size:15px;margin:0 4px 10px}
#dropz{background:#4f4f4f;border-radius:12px;padding:14px 10px;text-align:center;font-size:13px;transition:background .2s,outline-color .2s;outline:2px dashed transparent;outline-offset:-6px}
.drag #dropz{background:#5d5d5d;outline-color:#aaa}
#fileBubble a{display:block;text-align:center;font-size:13px;margin-top:9px;cursor:pointer;opacity:.9}
#fileBubble a:hover{text-decoration:underline}

.u{background:var(--chip);border-radius:30px;padding:15px 26px;font-size:21px;max-width:72%;margin:14px 0 26px auto;width:fit-content;white-space:pre-wrap;word-break:break-word;animation:rise .35s var(--ease)}
.u small{display:block;font-size:12px;color:#aaa;margin-bottom:4px}
.a{font-size:21px;line-height:1.5;font-weight:600;word-break:break-word;animation:fade .3s}
.a pre{background:#1d1d1d;border-radius:18px;padding:16px 18px;overflow:auto;font:600 14px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;margin:12px 0;position:relative;white-space:pre}
.a pre .cp{position:absolute;top:8px;right:10px;font-size:11px;background:#333;border-radius:999px;padding:4px 10px;opacity:.8}
.a pre .cp:hover{opacity:1}
.a code.i{background:#2a2a2a;padding:2px 8px;border-radius:8px;font:600 .82em ui-monospace,Menlo,Consolas,monospace}
.a.err{color:#ff9b9b}
.wait{display:inline-flex;gap:6px;padding:10px 0}.wait i{width:9px;height:9px;border-radius:50%;background:#fff;animation:pulse 1s infinite}
.wait i:nth-child(2){animation-delay:.15s}.wait i:nth-child(3){animation-delay:.3s}
.acts{display:flex;align-items:center;gap:6px;color:#777;font-size:12px;margin:6px 0 28px}
.acts button{width:32px;height:32px;display:grid;place-items:center;border-radius:50%;color:#8a8a8a;transition:color .2s,background .2s}
.acts button:hover{color:#fff;background:#262626}.acts svg{width:17px;height:17px}
.acts span{margin-left:6px}

#toast{position:fixed;top:22px;left:50%;transform:translate(-50%,-30px);background:#fff;color:#000;border-radius:999px;padding:11px 22px;font-size:14px;opacity:0;pointer-events:none;transition:.3s var(--ease);z-index:100}
#toast.show{opacity:1;transform:translate(-50%,0)}
#ctx{position:fixed;background:var(--chip);border-radius:18px;padding:6px;z-index:60;display:none;box-shadow:0 18px 50px rgba(0,0,0,.6);min-width:170px}
#ctx button{display:block;width:100%;text-align:left;padding:10px 14px;border-radius:12px;font-size:15px}
#ctx button:hover{background:#4a4a4a}
#modal{position:fixed;inset:0;background:rgba(0,0,0,.72);display:none;align-items:center;justify-content:center;z-index:80;padding:20px}
#modal.show{display:flex;animation:fade .2s}
#mbox{background:#2b2b2b;border-radius:30px;padding:26px;width:min(480px,100%);max-height:88dvh;overflow:auto}
#mbox h3{font-size:20px;margin-bottom:16px}
#mbox label{display:block;font-size:13px;color:var(--mut);margin:14px 4px 6px}
#mbox input[type=text],#mbox textarea{width:100%;background:#3a3a3a;border:0;outline:0;color:#fff;font:inherit;font-size:16px;border-radius:18px;padding:13px 18px}
#mbox textarea{resize:vertical;min-height:90px}
#mbox input[type=range]{width:100%;accent-color:#fff}
#mbox .row{display:flex;gap:10px;margin-top:20px;flex-wrap:wrap}
#mbox .row button{border-radius:999px;padding:12px 22px;font-size:15px;background:#444}
#mbox .row button.main{background:#fff;color:#000}
#mbox .meta{font-size:13px;color:#a0a0a0;line-height:1.6;margin-top:6px}

#composer.full{position:fixed;inset:0;max-width:none;background:#000;z-index:50;padding:18px 16px;display:flex;flex-direction:column}
#composer.full .hint{display:block}
#composer.full .box{flex:1;border-radius:30px;align-items:stretch;flex-direction:column;padding:16px}
#composer.full .box textarea{flex:1;max-height:none}
#composer.full .btns{align-self:flex-end}
#composer.full .chips{display:none}

@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:.25;transform:scale(.8)}50%{opacity:1;transform:scale(1)}}

@media (max-width:820px){
  #app{grid-template-columns:minmax(0,1fr);grid-template-rows:84px 1fr}
  header{grid-column:1;padding:0 20px}
  main{grid-column:1}
  .chips{gap:8px}.chip{font-size:13px;padding:9px 14px}
  .top-actions{display:none;position:absolute;right:16px;top:70px;flex-direction:column;align-items:stretch;gap:2px;background:var(--chip);border-radius:20px;padding:8px;z-index:30;box-shadow:0 18px 50px rgba(0,0,0,.6)}
  .top-actions.show{display:flex;animation:fade .2s}
  .top-actions button{text-align:left;font-size:16px;padding:11px 16px}
  #moreBtn{display:grid;position:absolute;right:16px;top:26px;width:34px;height:34px;place-items:center;border-radius:50%}
  #moreBtn svg{width:22px;height:22px}
  aside{position:fixed;inset:0;grid-column:auto;background:#000;border-radius:0;padding:112px 22px 20px;transform:translateX(-102%);transition:transform .35s var(--ease);z-index:40}
  aside::before{content:"";position:absolute;left:0;right:0;top:84px;bottom:0;background:var(--panel);border-top-right-radius:110px;z-index:0}
  aside>*{position:relative;z-index:1}
  aside.open{transform:none}
  #back{display:grid;position:absolute;top:22px;right:20px;width:42px;height:42px;place-items:center;z-index:2}
  #back svg{width:30px;height:30px}
  #sideLogo{position:absolute;top:17px;left:20px;width:50px;height:50px;z-index:2}
  #sideLogo img{width:100%;height:100%}
  aside .side-h{font-size:20px;margin-top:8px}
  #newChat{position:absolute;right:20px;bottom:24px;font-size:20px;padding:18px 34px;z-index:3}
  .side-foot{position:absolute;left:20px;bottom:30px;z-index:3}
  #settingsBtn span{display:none}#settingsBtn svg{display:block}
  #hist{padding-bottom:110px}
  .hint{display:block}
  #stage{padding:0 14px 14px}
  .u{max-width:86%;font-size:19px}.a{font-size:19px}
  .box textarea{font-size:18px}
  .btns button{width:54px;height:46px}
  #fileBubble{right:0}
}
@media (min-width:821px){#sideLogo{display:none}}
</style>
</head>
<body>
<div id="app" class="empty">
  <header>
    <button id="logo" aria-label="Меню"><img src="data:image/png;base64,__ICON_B64__" alt="Litmer"></button>
    <button id="moreBtn" aria-label="Ещё"><svg viewBox="0 0 24 24"><circle cx="12" cy="5" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="12" cy="19" r="1.2"/></svg></button>
    <div class="top-actions" id="topActions"><button id="btnTitle">Задать заголовок</button><button id="btnIncog">Режим инкогнито</button></div>
  </header>

  <aside id="side">
    <button id="sideLogo" aria-label="Закрыть"><img src="data:image/png;base64,__ICON_B64__" alt=""></button>
    <button id="back" aria-label="Назад"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
    <button id="newChat" class="pill-white">+ новый чат</button>
    <div class="side-h"><span>история:</span><button class="ic" id="searchBtn" aria-label="Поиск по заголовкам"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg></button></div>
    <input id="search" type="text" placeholder="поиск по заголовкам" autocomplete="off">
    <ul id="hist"></ul>
    <div class="side-foot"><button id="settingsBtn"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z"/></svg><span>Настройки</span></button></div>
  </aside>

  <main>
    <div id="stage">
      <div id="greetBox"><h1 id="greet"></h1><p>Напиши сообщение для старта</p></div>
      <div id="feed"></div>
      <div id="composer">
        <div class="hint" id="hint">Раскрыть на весь экран</div>
        <div id="files" class="files"></div>
        <div class="box" id="box">
          <textarea id="ta" rows="1" placeholder="печатать.." autocomplete="off"></textarea>
          <div class="btns">
            <div id="fileBubble"><h4>txt files/pdf</h4><div id="dropz">Бросить файл сюда</div><a id="pickFile">или файлы</a></div>
            <button id="plus" aria-label="Прикрепить файл"><svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg></button>
            <button id="send" aria-label="Отправить"><svg viewBox="0 0 24 24"><path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/></svg></button>
          </div>
        </div>
        <div class="chips">
          <div class="chip" id="chipLen" role="button" tabindex="0"><span id="lenLabel"></span><div class="pop" id="popLen"></div></div>
          <div class="chip" id="chipModel" role="button" tabindex="0"><span id="modelLabel"></span><div class="pop" id="popModel"></div></div>
        </div>
      </div>
    </div>
  </main>
</div>
<input type="file" id="filePick" multiple accept=".txt,.md,.py,.js,.json,.csv,.log,.html,.css,.xml,.yml,.yaml,.c,.cpp,.h,.java,.kt,.rs,.go,.sh,.pdf,text/*" hidden>
<div id="toast"></div>
<div id="ctx"></div>
<div id="modal"><div id="mbox"></div></div>

<script>
const $=s=>document.querySelector(s);
const ICO={
  copy:'<svg viewBox="0 0 24 24"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6.5A2.5 2.5 0 017.5 4H15"/></svg>',
  redo:'<svg viewBox="0 0 24 24"><path d="M20 12a8 8 0 11-2.6-5.9M20 4v5h-5"/></svg>',
  check:'<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
  up:'<svg viewBox="0 0 24 24"><path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/></svg>',
  stop:'<svg viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2.5" fill="currentColor"/></svg>',
  dots:'<svg viewBox="0 0 24 24"><circle cx="12" cy="5" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="12" cy="19" r="1.2"/></svg>'
};
const LEN={long:{n:'Длинная',t:4096,d:'до 4096 ток.'},mid:{n:'Средняя',t:1024,d:'до 1024 ток.'},short:{n:'Короткая',t:256,d:'до 256 ток.'}};
function lsGet(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}}
function lsSet(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
let info=null,chats=lsGet('litmer.chats',[]),cur=null,incog=false,busy=false,ctrl=null,files=[];
let cfg=Object.assign({len:'mid',sys:'',temp:0.7,model:null},lsGet('litmer.cfg',{}));
const coarse=matchMedia('(pointer:coarse)').matches;

function esc(s){return s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
function md(t){
  return t.split('```').map((p,i)=>{
    if(i%2){const nl=p.indexOf('\n');const body=nl>=0?p.slice(nl+1):p;return '<pre><button class="cp" data-cp>copy</button><code>'+esc(body.replace(/\n$/,''))+'</code></pre>'}
    return esc(p).replace(/`([^`\n]+)`/g,'<code class="i">$1</code>').replace(/\*\*([^*\n]+)\*\*/g,'<b>$1</b>').replace(/\n/g,'<br>');
  }).join('');
}
function copyText(t){
  if(navigator.clipboard&&window.isSecureContext){return navigator.clipboard.writeText(t).then(()=>true,()=>false)}
  const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();
  let ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return Promise.resolve(ok);
}
let toastT;
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('show');clearTimeout(toastT);toastT=setTimeout(()=>e.classList.remove('show'),2200)}
function greet(){const h=new Date().getHours();const w=h>=5&&h<12?'утром':h<18&&h>=12?'днём':h>=18&&h<23?'вечером':'ночью';$('#greet').textContent='Привет! Поболтаем '+w+'?'}
function save(){if(!incog)lsSet('litmer.chats',chats.slice(0,200))}
function cfgSave(){lsSet('litmer.cfg',cfg)}

function renderHist(){
  const q=$('#search').value.trim().toLowerCase();const ul=$('#hist');ul.innerHTML='';
  const list=chats.filter(c=>!q||c.title.toLowerCase().includes(q));
  if(!list.length){const li=document.createElement('li');li.className='none';li.textContent=q?'ничего не найдено':'пока пусто';ul.appendChild(li);return}
  list.forEach(c=>{
    const li=document.createElement('li');if(cur&&cur.id===c.id)li.className='act';
    li.innerHTML='<span></span><div class="dots">'+ICO.dots.replace('<svg','<svg width="18" height="18"')+'</div>';
    li.firstChild.textContent=c.title;
    li.onclick=e=>{if(e.target.closest('.dots')){e.stopPropagation();openCtx(e,c);return}openChat(c.id)};
    ul.appendChild(li);
  });
}
function openCtx(e,c){
  const m=$('#ctx');m.innerHTML='<button data-a="r">Переименовать</button><button data-a="d">Удалить</button>';
  const r=e.target.closest('.dots').getBoundingClientRect();m.style.display='block';
  m.style.left=Math.min(r.left,innerWidth-190)+'px';m.style.top=Math.min(r.bottom+4,innerHeight-120)+'px';
  m.onclick=ev=>{const a=ev.target.dataset.a;m.style.display='none';
    if(a==='r')askText('Название чата',c.title,v=>{c.title=v||c.title;save();renderHist()});
    if(a==='d'){chats=chats.filter(x=>x.id!==c.id);if(cur&&cur.id===c.id)newChat();save();renderHist()}};
}
document.addEventListener('click',e=>{
  if(!e.target.closest('#ctx')&&!e.target.closest('.dots'))$('#ctx').style.display='none';
  if(!e.target.closest('.chip'))document.querySelectorAll('.pop').forEach(p=>p.classList.remove('show'));
  if(!e.target.closest('#fileBubble')&&!e.target.closest('#plus'))$('#fileBubble').classList.remove('show');
  if(!e.target.closest('#moreBtn')&&!e.target.closest('#topActions'))$('#topActions').classList.remove('show');
  const cp=e.target.closest('[data-cp]');
  if(cp){copyText(cp.parentElement.querySelector('code').textContent).then(ok=>toast(ok?'Скопировано':'Не удалось скопировать'))}
});
function askText(title,val,cb){
  $('#mbox').innerHTML='<h3></h3><input type="text" id="mIn"><div class="row"><button class="main" id="mOk">Сохранить</button><button id="mNo">Отмена</button></div>';
  $('#mbox h3').textContent=title;const i=$('#mIn');i.value=val||'';$('#modal').classList.add('show');setTimeout(()=>{i.focus();i.select()},30);
  const done=ok=>{$('#modal').classList.remove('show');if(ok)cb(i.value.trim())};
  $('#mOk').onclick=()=>done(true);$('#mNo').onclick=()=>done(false);i.onkeydown=e=>{if(e.key==='Enter')done(true);if(e.key==='Escape')done(false)};
}
$('#modal').addEventListener('click',e=>{if(e.target.id==='modal')$('#modal').classList.remove('show')});

function setMode(){$('#app').className=(cur&&cur.msgs.length)?'chatting':'empty'}
function newChat(){
  if(busy&&ctrl)ctrl.abort();
  cur=null;files=[];renderFiles();$('#feed').innerHTML='';setMode();renderHist();$('#side').classList.remove('open');$('#ta').focus();
}
function openChat(id){
  if(busy&&ctrl)ctrl.abort();
  cur=chats.find(c=>c.id===id)||null;incog=false;$('#btnIncog').classList.remove('on');renderFeed();setMode();renderHist();$('#side').classList.remove('open');
}
function actsFor(m,last){
  const d=document.createElement('div');d.className='acts';
  d.innerHTML='<button data-k="c" title="Копировать">'+ICO.copy+'</button>'+(last?'<button data-k="r" title="Ещё раз">'+ICO.redo+'</button>':'')+(m.tps?'<span>'+m.tps+' t/sec</span>':'');
  d.onclick=e=>{const b=e.target.closest('button');if(!b)return;
    if(b.dataset.k==='c')copyText(m.content).then(ok=>toast(ok?'Скопировано':'Не удалось скопировать'));
    if(b.dataset.k==='r')regen()};
  return d;
}
function renderFeed(){
  const f=$('#feed');f.innerHTML='';if(!cur)return;
  cur.msgs.forEach((m,i)=>{
    if(m.role==='user'){const d=document.createElement('div');d.className='u';
      if(m.names&&m.names.length){const s=document.createElement('small');s.textContent=m.names.join(', ');d.appendChild(s)}
      d.appendChild(document.createTextNode(m.shown!==undefined?m.shown:m.content));f.appendChild(d)}
    else{const a=document.createElement('div');a.className='a'+(m.err?' err':'');a.innerHTML=md(m.content);f.appendChild(a);f.appendChild(actsFor(m,i===cur.msgs.length-1))}
  });
  f.scrollTop=f.scrollHeight;
}
function renderFiles(){
  const b=$('#files');b.innerHTML='';
  files.forEach((fl,i)=>{const c=document.createElement('div');c.className='fchip';c.innerHTML='<span></span><b>✕</b>';c.firstChild.textContent=fl.name;c.lastChild.onclick=()=>{files.splice(i,1);renderFiles()};b.appendChild(c)});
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
  renderFiles();$('#fileBubble').classList.remove('show');
}

function autosize(){const t=$('#ta');t.style.height='auto';t.style.height=Math.min(t.scrollHeight,210)+'px';$('#box').classList.toggle('multi',t.scrollHeight>62||$('#composer').classList.contains('full'));
  if(!coarse)$('#hint').style.display=(t.value.split('\n').length>2||t.value.length>140)?'block':'none'}
$('#ta').addEventListener('input',autosize);
$('#ta').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!coarse){e.preventDefault();send()}});
$('#hint').onclick=()=>{const c=$('#composer');c.classList.toggle('full');$('#hint').textContent=c.classList.contains('full')?'Свернуть':'Раскрыть на весь экран';autosize();$('#ta').focus()};

function setBusy(b){busy=b;$('#send').innerHTML=b?ICO.stop:ICO.up;$('#send').setAttribute('aria-label',b?'Остановить':'Отправить')}
$('#send').onclick=()=>{if(busy){if(ctrl)ctrl.abort();return}send()};

async function send(){
  if(busy)return;
  const text=$('#ta').value.trim();if(!text&&!files.length)return;
  if(!cur){cur={id:Date.now().toString(36),title:(text||files[0].name).slice(0,34),ts:Date.now(),msgs:[]};if(!incog)chats.unshift(cur)}
  let content=text;
  files.slice().reverse().forEach(f=>{content='Файл «'+f.name+'»:\n```\n'+f.text+'\n```\n\n'+content});
  cur.msgs.push({role:'user',content,shown:text,names:files.map(f=>f.name)});
  $('#ta').value='';files=[];renderFiles();autosize();
  if($('#composer').classList.contains('full'))$('#hint').click();
  setMode();renderFeed();save();renderHist();
  await generate();
}
async function regen(){
  if(busy||!cur)return;
  while(cur.msgs.length&&cur.msgs[cur.msgs.length-1].role==='assistant')cur.msgs.pop();
  if(!cur.msgs.length)return;renderFeed();await generate();
}
async function generate(){
  const f=$('#feed');const a=document.createElement('div');a.className='a';a.innerHTML='<div class="wait"><i></i><i></i><i></i></div>';f.appendChild(a);f.scrollTop=f.scrollHeight;
  const m={role:'assistant',content:''};setBusy(true);ctrl=new AbortController();
  const payload=[];if(cfg.sys.trim())payload.push({role:'system',content:cfg.sys.trim()});cur.msgs.forEach(x=>payload.push({role:x.role,content:x.content}));
  let raf=0;const draw=()=>{raf=0;a.innerHTML=md(m.content);f.scrollTop=f.scrollHeight};
  try{
    const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},signal:ctrl.signal,body:JSON.stringify({model:cfg.model,messages:payload,max_tokens:LEN[cfg.len].t,temperature:cfg.temp})});
    if(!r.ok){const j=await r.json().catch(()=>({}));throw new Error(j.error||('HTTP '+r.status))}
    const rd=r.body.getReader(),dec=new TextDecoder();let buf='';
    for(;;){
      const {value,done}=await rd.read();if(done)break;buf+=dec.decode(value,{stream:true});
      let i;while((i=buf.indexOf('\n\n'))>=0){
        const line=buf.slice(0,i);buf=buf.slice(i+2);if(!line.startsWith('data:'))continue;
        const o=JSON.parse(line.slice(5));
        if(o.status==='loading')a.innerHTML='<div class="wait"><i></i><i></i><i></i></div><div style="color:#888;font-size:14px">загружаю модель…</div>';
        if(o.t){m.content+=o.t;if(!raf)raf=requestAnimationFrame(draw)}
        if(o.done){m.tps=o.tps||0}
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

function pop(id,items,onPick,sel){
  const p=$(id);p.innerHTML='';
  items.forEach(it=>{const b=document.createElement('button');b.innerHTML='<span></span>'+(it.id===sel?ICO.check:'');b.firstChild.textContent=it.label;b.onclick=e=>{e.stopPropagation();p.classList.remove('show');onPick(it.id)};p.appendChild(b)});
}
function togglePop(chip,id,e){
  if(e.target.closest('.pop'))return;
  const p=$(id);const open=p.classList.contains('show');document.querySelectorAll('.pop').forEach(x=>x.classList.remove('show'));
  if(!open){const r=chip.getBoundingClientRect();p.classList.toggle('up',innerHeight-r.bottom<240);p.style.left='0px';p.classList.add('show');const pr=p.getBoundingClientRect();if(pr.right>innerWidth-8)p.style.left=(innerWidth-8-pr.right)+'px'}
}
function renderChips(){
  $('#lenLabel').textContent='Длина: '+LEN[cfg.len].n;
  pop('#popLen',Object.keys(LEN).map(k=>({id:k,label:LEN[k].n+' — '+LEN[k].d})),k=>{cfg.len=k;cfgSave();renderChips()},cfg.len);
  if(info){
    const mm=info.models.find(x=>x.id===cfg.model)||info.models[0];cfg.model=mm.id;
    $('#modelLabel').textContent='Модель: '+mm.name;
    pop('#popModel',info.models.map(x=>({id:x.id,label:x.name})),pickModel,cfg.model);
  }
}
async function pickModel(id){
  if(id===cfg.model)return;cfg.model=id;cfgSave();renderChips();
  toast('Загружаю модель…');
  try{const r=await fetch('/api/select',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id})});const j=await r.json();toast(r.ok?'Модель готова':(j.error||'Не удалось загрузить'))}catch(e){toast('Нет связи с сервером')}
}
$('#chipLen').onclick=e=>togglePop($('#chipLen'),'#popLen',e);
$('#chipModel').onclick=e=>togglePop($('#chipModel'),'#popModel',e);

$('#plus').onclick=e=>{e.stopPropagation();$('#fileBubble').classList.toggle('show')};
$('#pickFile').onclick=()=>$('#filePick').click();
$('#dropz').onclick=()=>$('#filePick').click();
$('#filePick').onchange=e=>{addFiles([...e.target.files]);e.target.value=''};
let dragN=0;
addEventListener('dragenter',e=>{e.preventDefault();dragN++;document.body.classList.add('drag');$('#fileBubble').classList.add('show')});
addEventListener('dragleave',e=>{dragN=Math.max(0,dragN-1);if(!dragN){document.body.classList.remove('drag');$('#fileBubble').classList.remove('show')}});
addEventListener('dragover',e=>e.preventDefault());
addEventListener('drop',e=>{e.preventDefault();dragN=0;document.body.classList.remove('drag');if(e.dataTransfer.files.length)addFiles([...e.dataTransfer.files])});

$('#newChat').onclick=newChat;
$('#logo').onclick=()=>{if(matchMedia('(max-width:820px)').matches)$('#side').classList.add('open')};
$('#back').onclick=()=>$('#side').classList.remove('open');
$('#sideLogo').onclick=()=>$('#side').classList.remove('open');
$('#moreBtn').onclick=e=>{e.stopPropagation();$('#topActions').classList.toggle('show')};
$('#searchBtn').onclick=()=>{const s=$('#search');s.classList.toggle('show');if(s.classList.contains('show'))s.focus();else{s.value='';renderHist()}};
$('#search').oninput=renderHist;
$('#btnTitle').onclick=()=>{
  $('#topActions').classList.remove('show');
  if(!cur){toast('Сначала напиши сообщение');return}
  askText('Заголовок чата',cur.title,v=>{if(v){cur.title=v;save();renderHist()}});
};
$('#btnIncog').onclick=()=>{
  $('#topActions').classList.remove('show');incog=!incog;$('#btnIncog').classList.toggle('on',incog);newChat();
  toast(incog?'Инкогнито: чаты не сохраняются':'Инкогнито выключен');
};
$('#settingsBtn').onclick=()=>{
  const mm=info?info.models.find(x=>x.id===cfg.model):null;
  $('#mbox').innerHTML='<h3>Настройки</h3><label>Системная инструкция</label><textarea id="sSys" placeholder="Например: отвечай кратко и по делу"></textarea><label>Температура: <b id="sTv"></b></label><input type="range" id="sT" min="0" max="1.5" step="0.05"><div class="meta" id="sMeta"></div><div class="row"><button class="main" id="sOk">Готово</button><button id="sClr">Очистить историю</button></div>';
  $('#sSys').value=cfg.sys;$('#sT').value=cfg.temp;$('#sTv').textContent=cfg.temp;
  $('#sT').oninput=e=>{$('#sTv').textContent=e.target.value};
  $('#sMeta').textContent=info?('Litmer.py '+info.version+' · движок '+info.engine+' · контекст '+info.ctx+(mm?' · '+mm.name:'')):'сервер недоступен';
  $('#sOk').onclick=()=>{cfg.sys=$('#sSys').value;cfg.temp=parseFloat($('#sT').value);cfgSave();$('#modal').classList.remove('show')};
  $('#sClr').onclick=()=>{if(confirm('Удалить всю историю чатов в этом браузере?')){chats=[];save();newChat()}};
  $('#modal').classList.add('show');
};
addEventListener('keydown',e=>{if(e.key==='Escape'){$('#modal').classList.remove('show');$('#side').classList.remove('open')}});

(async function init(){
  greet();setMode();renderHist();renderChips();setBusy(false);
  try{const r=await fetch('/api/info');info=await r.json();renderChips()}catch(e){toast('Сервер недоступен')}
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
