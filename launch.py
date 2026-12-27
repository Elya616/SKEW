import threading
import webbrowser
from urllib.request import urlopen
from server import ThreadingHTTPServer, Handler

url = "http://127.0.0.1:5179/"
try:
    with urlopen(url, timeout=2) as response:
        if b"SKEW" in response.read():
            webbrowser.open(url)
            raise SystemExit
except OSError:
    pass

with ThreadingHTTPServer(("127.0.0.1", 5179), Handler) as httpd:
    threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    httpd.serve_forever()
