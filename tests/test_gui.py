import base64
import json
import threading
import time
import urllib.error
import urllib.request
from io import BytesIO

from PIL import Image

from endless_zoom.commands.serve_gui import ServeGui


def png_b64(color, size=(16, 16)):
    image = Image.new("RGB", size, color)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue())
    return encoded.decode()


def start_server():
    serve_gui = ServeGui()
    thread = threading.Thread(
        target=serve_gui.call,
        kwargs={"port": 0, "open_browser": False},
        daemon=True,
    )
    thread.start()
    waited = 0
    while getattr(serve_gui, "server", None) is None:
        time.sleep(0.02)
        waited += 1
        if waited > 100:
            raise AssertionError("server did not start")
    return serve_gui


def request(port, path, body=None):
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    url = f"http://127.0.0.1:{port}{path}"
    call = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(call) as response:
            content_type = response.headers["Content-Type"]
            return response.status, content_type, response.read()
    except urllib.error.HTTPError as error:
        content_type = error.headers["Content-Type"]
        return error.code, content_type, error.read()


def test_the_page_is_served_from_localhost():
    serve_gui = start_server()
    host, port = serve_gui.server.server_address
    try:
        assert host == "127.0.0.1"
        status, content_type, body = request(port, "/")
        assert status == 200
        assert "html" in content_type
        assert b"Render" in body
    finally:
        serve_gui.server.shutdown()


def test_two_photos_render_an_mp4():
    serve_gui = start_server()
    port = serve_gui.server.server_address[1]
    payload = {
        "seconds_per_photo": 0.5,
        "fps": 4,
        "photos": [
            {"data": png_b64((200, 20, 20)), "center_x": 0.4, "center_y": 0.6},
            {"data": png_b64((20, 20, 200))},
        ],
    }
    try:
        status, content_type, body = request(port, "/render", payload)
        assert status == 200
        assert content_type == "video/mp4"
        assert b"ftyp" in body[:32]
    finally:
        serve_gui.server.shutdown()


def test_mixed_sizes_and_a_corner_click_still_render():
    serve_gui = start_server()
    port = serve_gui.server.server_address[1]
    payload = {
        "seconds_per_photo": 0.5,
        "fps": 4,
        "photos": [
            {"data": png_b64((180, 40, 20), (31, 20)), "center_x": 0.0, "center_y": 0.0},
            {"data": png_b64((20, 40, 180), (22, 48))},
        ],
    }
    try:
        status, content_type, body = request(port, "/render", payload)
        assert status == 200
        assert content_type == "video/mp4"
        assert b"ftyp" in body[:32]
    finally:
        serve_gui.server.shutdown()


def test_one_photo_is_rejected():
    serve_gui = start_server()
    port = serve_gui.server.server_address[1]
    payload = {"photos": [{"data": png_b64((200, 20, 20))}]}
    try:
        status, content_type, body = request(port, "/render", payload)
        assert status == 400
        assert b"at least 2" in body
    finally:
        serve_gui.server.shutdown()
