"""Derive the two ink component sheets from their editable gallery originals."""
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("DRAWBUDDY_TEST_CLI", ROOT.parent / "draw-cli-compat/draw.mjs")
ASSETS = ROOT / "assets"


def build(key, series, extras):
    dest = ASSETS / "kits" / key
    dest.mkdir(parents=True, exist_ok=True)
    groups = {}
    scene = dict(type="excalidraw", version=2, source="https://excalidraw.com",
                 appState={"viewBackgroundColor": "#ffffff"}, files={}, elements=[])
    originals = {}
    for topic in ("sync", "alerts", "cover"):
        stem = f"showcase/{key}" if topic == "cover" else f"examples/{key}-{topic}"
        originals[topic] = json.loads((ASSETS / (stem + ".excalidraw")).read_text())["elements"]

    slots = [
        ("sync", "本地文件", "local", series+"-0-item0"),
        ("sync", "纸飞机", "plane", series+"-0-item1"),
        ("sync", "云端文件", "cloud-files", series+"-0-item2"),
        ("alerts", "日志卷纸", "log", series+"-1-item0"),
        ("alerts", "放大镜", "lens", series+"-1-item1"),
        ("alerts", "告警铃", "bell", series+"-1-item2"),
        *[("cover", title, suffix, key+"-"+suffix) for title, suffix in extras],
    ]
    for i, (topic, title, suffix, target) in enumerate(slots):
        shapes = [e for e in originals[topic] if target in e["groupIds"]
                  and e["type"] in ("line", "freedraw", "rectangle", "ellipse")
                  and (e["strokeColor"], e["backgroundColor"]) != ("transparent", "transparent")]
        if not shapes:
            raise ValueError(target)
        # Point coordinates are relative to the first pen sample, not the bounding box.
        coords = [(e["x"]+u, e["y"]+v) for e in shapes
                  for u, v in e.get("points", [[0, 0], [e["width"], e["height"]]])]
        xs, ys = zip(*coords)
        cx, cy = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
        scale = 228 / max(max(xs)-min(xs), max(ys)-min(ys))
        x, y = 175 + i%4 * 330, 155 + i//4 * 340
        group = groups[title] = key+"-"+suffix
        for e in shapes:
            e.update(x=x+(e["x"]-cx)*scale, y=y+(e["y"]-cy)*scale, width=e["width"]*scale,
                     height=e["height"]*scale, groupIds=[group], boundElements=[])
            if "points" in e:
                e["points"] = [[round(u*scale, 2), round(v*scale, 2)] for u, v in e["points"]]
            if e["type"] == "freedraw":
                e["strokeWidth"] *= scale
            scene["elements"].append(e)
        # Captions are outside the reusable groups, so parts place never brings text along.
        scene["elements"].append(dict(type="text", id=group+"-caption", text=title, originalText=title,
            x=x-len(title)*13, y=y+135, width=len(title)*26, height=32.5, fontSize=26,
            fontFamily=5, textAlign="center", strokeColor="#23262a", groupIds=[], roughness=0))
    for filename, data in [("components.json", groups), ("source.excalidraw", scene)]:
        (dest/filename).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"))+"\n")
    subprocess.run(["node", CLI, "render", dest/"source.excalidraw", "--out", dest/"components.png",
                    "--padding", "44"], check=True)


if __name__ == "__main__":
    build("spot", "s3", [("普通分块", "frame"), ("待补分块", "piece")])
    build("marker", "s4", [("太阳", "sun"), ("积云", "cloud")])
