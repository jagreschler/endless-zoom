import webbrowser
from http.server import ThreadingHTTPServer

from endless_zoom.commands.gui_handler import GuiHandler


class ServeGui:
    def call(self, port, open_browser):
        self.server = ThreadingHTTPServer(("127.0.0.1", port), GuiHandler)
        host, chosen = self.server.server_address
        url = f"http://{host}:{chosen}"
        print(url)
        if open_browser is True:
            webbrowser.open(url)
        self.server.serve_forever()
