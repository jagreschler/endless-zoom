class GuiScript:
    def call(self):
        return """const photos = [];
const drop = document.querySelector("#drop");
const files = document.querySelector("#files");
const list = document.querySelector("#photos");
const error = document.querySelector("#error");
const video = document.querySelector("#video");
const download = document.querySelector("#download");

files.addEventListener("change", () => {
  addFiles(files.files);
  files.value = "";
});

drop.addEventListener("dragover", (event) => {
  event.preventDefault();
});

drop.addEventListener("drop", (event) => {
  event.preventDefault();
  addFiles(event.dataTransfer.files);
});

document.querySelector("#render").addEventListener("click", render);

function addFiles(fileList) {
  Array.from(fileList).forEach((file) => {
    const reader = new FileReader();
    reader.onload = () => {
      const url = reader.result;
      photos.push({
        name: file.name,
        url: url,
        data: String(url).split(",")[1],
        centerX: 0.5,
        centerY: 0.5,
      });
      draw();
    };
    reader.readAsDataURL(file);
  });
}

function draw() {
  list.replaceChildren();
  photos.forEach((photo, index) => {
    const card = document.createElement("figure");
    const frame = document.createElement("div");
    frame.className = "frame";
    const image = document.createElement("img");
    image.src = photo.url;
    image.alt = "photo " + (index + 1);
    image.addEventListener("click", (event) => {
      const rect = image.getBoundingClientRect();
      photo.centerX = (event.clientX - rect.left) / rect.width;
      photo.centerY = (event.clientY - rect.top) / rect.height;
      draw();
    });
    const mark = document.createElement("span");
    mark.className = "mark";
    mark.style.left = (photo.centerX * 100) + "%";
    mark.style.top = (photo.centerY * 100) + "%";
    frame.append(image, mark);
    const caption = document.createElement("figcaption");
    caption.textContent = photo.name;
    const controls = document.createElement("div");
    controls.className = "controls";
    const up = button("Up", () => move(index, -1));
    const down = button("Down", () => move(index, 1));
    const remove = button("Remove", () => {
      photos.splice(index, 1);
      draw();
    });
    controls.append(up, down, remove);
    card.append(frame, caption, controls);
    list.append(card);
  });
}

function button(label, action) {
  const node = document.createElement("button");
  node.type = "button";
  node.textContent = label;
  node.addEventListener("click", action);
  return node;
}

function move(index, step) {
  const next = index + step;
  if (next < 0 || next >= photos.length) {
    return;
  }
  const current = photos[index];
  photos[index] = photos[next];
  photos[next] = current;
  draw();
}

let clipUrl = "";

async function render() {
  const button = document.querySelector("#render");
  error.textContent = "";
  button.disabled = true;
  button.textContent = "Rendering...";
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
    download.download = "blend.mp4";
    download.hidden = false;
    download.textContent = "Download";
  } finally {
    button.disabled = false;
    button.textContent = "Render";
  }
}
"""
