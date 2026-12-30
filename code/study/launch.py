"""Course Flask server bound to loopback. No model loads on startup."""
import os
import webbrowser
from werkzeug.serving import make_server
from app import app
from .web import availability


def main():
    with make_server("127.0.0.1",5098,app,threaded=True) as server:
        url="http://127.0.0.1:5098/"
        model,reason=availability()
        print(url, reason or model,"按 Ctrl+C 結束。",flush=True)
        if not os.environ.get("IR_NO_OPEN"):
            webbrowser.open(url)
        server.serve_forever()


if __name__=="__main__":
    main()
