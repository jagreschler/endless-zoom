from endless_zoom.queries.gui_style import GuiStyle


class GuiPage:
    def call(self):
        gui_style = GuiStyle()
        style = gui_style.call()
        head = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Endless zoom</title>
<style>
"""
        tail = """</style>
</head>
<body>
<h1>Endless zoom</h1>
<p>The photos zoom into each other and loop, with no fade between them.</p>
<ol>
<li>Add 2 or more photos (drop them in the box or click Choose Files).</li>
<li>Set the order using the ← / → buttons or by dragging a card.</li>
<li>Click a photo to aim the zoom. The dashed box is where the next photo appears.</li>
<li>Adjust timing if you want, then click Render.</li>
</ol>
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
        return head + style + tail
