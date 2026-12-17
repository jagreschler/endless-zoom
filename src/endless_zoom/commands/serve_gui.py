import webbrowser
from http.server import ThreadingHTTPServer

from endless_zoom.entry_points.gui_handler import GuiHandler


class ServeGui:
    def call(self, port, open_browser):
        self.server = ThreadingHTTPServer(("127.0.0.1", port), GuiHandler)
        host, chosen = self.server.server_address
        url = f"http://{host}:{chosen}"
        print(url, flush=True)
        if open_browser is True:
            webbrowser.open(url)
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            self.server.server_close()
