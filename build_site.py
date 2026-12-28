"""Build a portable static SKEW site in public/."""
from pathlib import Path
import shutil
from server import simulate

root = Path(__file__).resolve().parent
out = root / "public"
out.mkdir(exist_ok=True)
for name in ("style.css","app.js","engine.js","worker.js"):
    shutil.copyfile(root/"web"/name,out/name)
html = (root/"web/index.html").read_text(encoding="utf-8")
html = html.replace("href=/style.css","href=style.css").replace("<script src=/app.js>", "<script src=engine.js></script><script src=app.js>")
(out/"index.html").write_text(html,encoding="utf-8")
shutil.copyfile(root/"src/simulator.py",out/"simulator.py")
shutil.copyfile(root/"data/imbalance_experiment_results.csv",out/"results.csv")
(out/"default.json").write_bytes(simulate(""))
(out/".nojekyll").touch()
