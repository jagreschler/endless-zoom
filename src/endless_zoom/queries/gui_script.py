from endless_zoom.queries.gui_render import GuiRender


class GuiScript:
    def call(self):
        gui_render = GuiRender()
        render = gui_render.call()
        cards = """const photos = [];
let dragged = null;
const portalEdge = 0.125;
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
  if (dragged !== null) {
    return;
  }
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
    card.draggable = true;
    card.addEventListener("dragstart", (event) => {
      dragged = index;
      event.dataTransfer.effectAllowed = "move";
      event.dataTransfer.setData("text/plain", String(index));
    });
    card.addEventListener("dragend", () => {
      dragged = null;
    });
    card.addEventListener("dragover", (event) => {
      event.preventDefault();
      event.stopPropagation();
      card.classList.add("over");
    });
    card.addEventListener("dragleave", () => {
      card.classList.remove("over");
    });
    card.addEventListener("drop", (event) => {
      event.preventDefault();
      event.stopPropagation();
      card.classList.remove("over");
      move(dragged, index - dragged);
      dragged = null;
    });
    const frame = document.createElement("div");
    frame.className = "frame";
    const image = document.createElement("img");
    image.draggable = false;
    image.src = photo.url;
    image.alt = photo.name;
    image.addEventListener("click", (event) => {
      const rect = image.getBoundingClientRect();
      const rawX = (event.clientX - rect.left) / rect.width;
      const rawY = (event.clientY - rect.top) / rect.height;
      photo.centerX = Math.min(Math.max(rawX, portalEdge), 1 - portalEdge);
      photo.centerY = Math.min(Math.max(rawY, portalEdge), 1 - portalEdge);
      draw();
    });
    const portal = document.createElement("span");
    portal.className = "portal";
    portal.style.left = ((photo.centerX - portalEdge) * 100) + "%";
    portal.style.top = ((photo.centerY - portalEdge) * 100) + "%";
    const mark = document.createElement("span");
    mark.className = "mark";
    mark.style.left = (photo.centerX * 100) + "%";
    mark.style.top = (photo.centerY * 100) + "%";
    frame.append(image, portal, mark);
    const title = document.createElement("div");
    title.className = "title";
    const order = document.createElement("span");
    order.className = "order";
    order.textContent = "#" + (index + 1);
    const caption = document.createElement("figcaption");
    caption.textContent = photo.name;
    title.append(order, caption);
    const hint = document.createElement("p");
    hint.className = "hint";
    hint.textContent = "Click photo to aim zoom";
    const controls = document.createElement("div");
    controls.className = "controls";
    const earlier = button("←", "Move earlier", () => move(index, -1));
    earlier.disabled = index === 0;
    const later = button("→", "Move later", () => move(index, 1));
    later.disabled = index === photos.length - 1;
    const remove = button("Remove", "Remove", () => {
      photos.splice(index, 1);
      draw();
    });
    controls.append(earlier, later, remove);
    card.append(frame, title, hint, controls);
    list.append(card);
  });
}

function button(label, name, action) {
  const node = document.createElement("button");
  node.type = "button";
  node.textContent = label;
  node.setAttribute("aria-label", name);
  node.addEventListener("click", action);
  return node;
}

function move(index, step) {
  const next = index + step;
  if (index === null || step === 0 || next < 0 || next >= photos.length) {
    return;
  }
  const current = photos.splice(index, 1)[0];
  photos.splice(next, 0, current);
  draw();
}
"""
        return cards + render
