class GuiRender:
    def call(self):
        return """let clipUrl = "";

async function render() {
  const renderButton = document.querySelector("#render");
  error.textContent = "";
  renderButton.disabled = true;
  renderButton.textContent = "Rendering...";
  try {
    const payload = {
      seconds_per_photo: Number(document.querySelector("#seconds").value),
      fps: Number(document.querySelector("#fps").value),
      photos: photos.map((photo) => ({
        center_x: photo.centerX,
        center_y: photo.centerY,
        data: photo.data,
      })),
    };
    const response = await fetch("/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (response.ok === false) {
      error.textContent = await response.text();
      return;
    }
    const blob = await response.blob();
    if (clipUrl !== "") {
      URL.revokeObjectURL(clipUrl);
    }
    clipUrl = URL.createObjectURL(blob);
    video.hidden = false;
    video.src = clipUrl;
    download.href = clipUrl;
    download.download = "endless-zoom.mp4";
    download.hidden = false;
    download.textContent = "Download";
  } finally {
    renderButton.disabled = false;
    renderButton.textContent = "Render";
  }
}
"""
