class GuiStyle:
    def call(self):
        return """body { font-family: sans-serif; margin: 24px; color: #1c1c1c; background: #f4f1ec; line-height: 1.45; }
h1 { font-size: 1.5rem; margin-bottom: 8px; }
ol { max-width: 40rem; }
#drop { border: 2px dashed #888; padding: 20px; background: white; margin: 16px 0; }
#photos { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; }
figure { margin: 0; width: 236px; background: white; padding: 10px; border: 1px solid #ddd; }
figure.over { outline: 2px solid #333; }
.title { display: flex; gap: 8px; align-items: baseline; margin-top: 8px; }
.order { font-weight: 700; }
figcaption { flex: 1; min-width: 0; font-size: 0.85rem; word-break: break-word; }
.hint { margin: 4px 0 0; color: #555; font-size: 0.8rem; }
.controls { display: flex; gap: 8px; margin-top: 8px; }
.frame { position: relative; display: inline-block; cursor: crosshair; }
.portal { position: absolute; width: 25%; height: 25%; box-sizing: border-box; border: 2px dashed white; box-shadow: 0 0 0 1px #111; pointer-events: none; }
.frame img { display: block; width: 220px; height: auto; max-height: 150px; object-fit: contain; background: #eee; }
.mark { position: absolute; width: 28px; height: 28px; border: 2px solid white; border-radius: 50%; box-shadow: 0 0 0 1px #111, inset 0 0 0 1px #111; transform: translate(-50%, -50%); pointer-events: none; }
.mark::before, .mark::after { content: ""; position: absolute; background: white; box-shadow: 0 0 0 1px #111; }
.mark::before { left: 12px; top: 3px; width: 2px; height: 20px; }
.mark::after { top: 12px; left: 3px; height: 2px; width: 20px; }
label { display: block; margin-top: 12px; }
#error { color: #9b1c1c; }
video { max-width: 100%; margin-top: 12px; }
"""
