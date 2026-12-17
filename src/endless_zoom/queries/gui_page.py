class GuiPage:
    def call(self):
        return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Endless zoom</title>
<style>
body { font-family: sans-serif; margin: 24px; color: #1c1c1c; background: #f6f4f1; }
h1 { font-size: 1.4rem; }
#drop { border: 2px dashed #888; padding: 24px; background: white; }
#photos { display: flex; flex-wrap: wrap; gap: 16px; }
figure { margin: 0; background: white; padding: 8px; }
.controls { display: flex; gap: 8px; margin-top: 8px; }
figcaption { max-width: 220px; font-size: 0.85rem; margin-top: 6px; word-break: break-word; }
.frame { position: relative; display: inline-block; cursor: crosshair; }
.frame img { display: block; max-width: 220px; max-height: 150px; }
.mark { position: absolute; width: 16px; height: 16px; transform: translate(-50%, -50%); pointer-events: none; }
.mark::before, .mark::after { content: ""; position: absolute; background: white; box-shadow: 0 0 0 1px #111; }
.mark::before { left: 7px; top: 0; width: 2px; height: 16px; }
.mark::after { top: 7px; left: 0; height: 2px; width: 16px; }
label { display: block; margin-top: 12px; }
button { margin-right: 8px; }
#error { color: #9b1c1c; }
video { max-width: 100%; margin-top: 12px; }
</style>
</head>
<body>
<h1>Endless zoom</h1>
<p>Add photos, click the spot to zoom into, then render a looping slideshow.</p>
<div id="drop">
<input id="files" type="file" accept="image/*" multiple>
<p>Or drop photos here.</p>
</div>
<div id="photos"></div>
<label>Seconds per photo <input id="seconds" type="number" value="5" min="0.1" step="0.1"></label>
<label>Frames per second <input id="fps" type="number" value="24" min="1" step="1"></label>
<p><button id="render" type="button">Render</button></p>
<p id="error"></p>
<video id="video" controls loop hidden></video>
<p><a id="download" hidden>Download</a></p>
<script src="/app.js"></script>
</body>
</html>
"""
