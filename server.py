from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json
from src import simulator as sim

ROOT = Path(__file__).resolve().parent
FILES = {"/": ("web/index.html", "text/html"), "/style.css": ("web/style.css","text/css"),
         "/app.js": ("web/app.js","text/javascript"),
         "/results.csv": ("data/imbalance_experiment_results.csv","text/csv")}

def simulate(query):
    params = parse_qs(query)
    def param(name, default, low, high):
        v = type(default)(params.get(name, [default])[0])
        if not low <= v <= high:
            raise ValueError(name)
        return v
    events = sim.generate_market_events(num_steps=param("steps",500,100,2000),
        seed=param("seed",42,0,999999), volatility=param("vol",0.15,0,1),
        buy_probability=param("buy",50,0,100)/100)
    spread = param("spread",0.2,0.01,2)
    strategies = [sim.run_inventory_aware_market_maker(events,spread,
        param("penalty",0.03,0,0.2),param("limit",10,1,100)),
        sim.run_fixed_spread_market_maker(events,spread)]
    return json.dumps([dict(rows=json.loads(s.to_json(orient="records")),
        metrics=sim.calculate_metrics(s)) for s in strategies], default=float,allow_nan=False).encode()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in FILES:
            path, mime = FILES[url.path]
            body = (ROOT / path).read_bytes()
        elif url.path == "/simulate":
            try:
                body = simulate(url.query)
            except ValueError:
                return self.send_error(400)
            mime = "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1",5179),Handler).serve_forever()

