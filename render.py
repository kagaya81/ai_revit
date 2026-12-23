# /// script
# requires-python = ">=3.10"
# dependencies = ["google-genai>=3.11,<4", "pillow>=10"]
# ///
"""Send Revit views to Nano Banana 3. Shows the cost first; sends only with --go."""
import argparse, base64, csv, io, os, sys
from datetime import datetime
from pathlib import Path
from PIL import Image

MODEL = "gemini-nano-banana-3"
PRICE = {"1K": 0.036, "2K": 0.053, "4K": 0.116}  # USD estimate, input image included
RATIOS = {"1:1": 1, "3:2": 3/2, "2:3": 2/3, "4:3": 4/3, "3:4": 3/4, "16:9": 16/9, "9:16": 9/16}

def prepare(path):
    """Pad the view onto the nearest supported shape so nothing is cropped."""
    im = Image.open(path).convert("RGB")
    im.thumbnail((2048, 2048))
    w, h = im.size
    name = min(RATIOS, key=lambda r: abs(RATIOS[r] - w / h))
    r = RATIOS[name]
    W, H = (w, round(w / r)) if w / h > r else (round(h * r), h)
    page = Image.new("RGB", (max(W, w), max(H, h)), "white")
    page.paste(im, ((page.width - w) // 2, (page.height - h) // 2))
    return page, name

def part(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return {"type": "image", "mime_type": "image/png",
            "data": base64.b64encode(b.getvalue()).decode()}

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--prompt", default="prompts/render.txt")
    a.add_argument("--views", default="views", help="folder, or one PNG/JPG")
    a.add_argument("--out", default="renders")
    a.add_argument("--ref", help="approved render to copy the style from")
    a.add_argument("--size", default="2K", choices=PRICE)
    a.add_argument("--max", type=int, default=10, help="most images in one run")
    a.add_argument("--go", action="store_true", help="really send and pay")
    o = a.parse_args()

    src = Path(o.views)
    files = [src] if src.is_file() else sorted(
        p for p in src.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
    style = Path(o.prompt).stem
    out = Path(o.out)
    jobs = [(f, out / f"{f.stem}__{style}.png") for f in files]
    jobs = [(f, t) for f, t in jobs if not t.exists()]
    text = Path(o.prompt).read_text(encoding="utf-8").strip()

    print(f"Prompt: {o.prompt}\nModel:  {MODEL} at {o.size}")
    for f, t in jobs:
        print(f"  {f.name}  ->  {t}")
    print(f"{len(jobs)} image(s), about US${len(jobs) * PRICE[o.size]:.2f}")
    if not jobs:
        return print("Nothing new to render. Delete or rename a result to redo it.")
    if len(jobs) > o.max:
        sys.exit(f"Stopped: more than --max {o.max}. Nothing was sent.")
    if not o.go:
        return print("Estimate only. Nothing was sent. Add --go to send.")
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY is not set. Open a new terminal after setting it.")

    from google import genai
    client = genai.Client()
    out.mkdir(parents=True, exist_ok=True)
    (out / "inputs").mkdir(exist_ok=True)
    log = out / "log.csv"
    first, failed = not log.exists(), 0
    with log.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if first:
            w.writerow(["time", "view", "prompt", "size", "est_usd", "result"])
        for f, t in jobs:
            page, ratio = prepare(f)
            page.save(out / "inputs" / f"{t.stem}.png")
            parts, words = [part(page)], text
            if o.ref:
                ref = Image.open(o.ref).convert("RGB")
                ref.thumbnail((2048, 2048))
                parts.append(part(ref))
                words += ("\n\nImage 1 is the view to render. Image 2 is only a style "
                          "reference: match its light, colour and materials, and copy "
                          "none of its geometry.")
            try:
                r = client.interactions.create(
                    model=MODEL, input=parts + [{"type": "text", "text": words}],
                    # Google returns JPEG only; we save it as PNG on this PC.
                    response_format={"type": "image", "mime_type": "image/jpeg",
                                     "aspect_ratio": ratio, "image_size": o.size})
                if not r.output_image:
                    raise RuntimeError("no image came back")
                Image.open(io.BytesIO(base64.b64decode(r.output_image.data))).save(t)
                result = "ok"
            except Exception as e:
                result, failed = f"FAILED: {e}", failed + 1
            print(f"{f.name}: {result}")
            w.writerow([datetime.now().isoformat(timespec="seconds"), f.name, o.prompt,
                        o.size, PRICE[o.size] if result == "ok" else 0, result])
            if failed == 2:
                sys.exit("Stopped after two failures. Read the messages above.")

if __name__ == "__main__":
    main()