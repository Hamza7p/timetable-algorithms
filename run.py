"""تشغيل لوحة التحكم:  python run.py  [--port 8000] [--no-browser]"""
import argparse
import threading
import webbrowser

from app.server import serve

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if not args.no_browser:
        threading.Timer(1.0, webbrowser.open, [f"http://127.0.0.1:{args.port}"]).start()
    serve(args.port)
