from http.server import BaseHTTPRequestHandler

from endless_zoom.commands.render_upload import RenderUpload
from endless_zoom.errors.zoom_error import ZoomError
from endless_zoom.queries.gui_page import GuiPage
from endless_zoom.queries.gui_script import GuiScript


class GuiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            gui_page = GuiPage()
            page = gui_page.call()
            self._send(200, "text/html; charset=utf-8", page.encode())
            return
        if self.path == "/app.js":
            gui_script = GuiScript()
            script = gui_script.call()
            self._send(200, "text/javascript; charset=utf-8", script.encode())
            return
        self._send(404, "text/plain; charset=utf-8", b"not found")

    def do_POST(self):
        if self.path != "/render":
            self._send(404, "text/plain; charset=utf-8", b"not found")
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        render_upload = RenderUpload()
        try:
            video = render_upload.call(body=body)
        except ZoomError as error:
            message = error.message.encode()
            self._send(400, "text/plain; charset=utf-8", message)
            return
        self._send(200, "video/mp4", video)

    def _send(self, status, content_type, payload):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        return
