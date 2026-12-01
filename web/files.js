const table = document.querySelector("#file-table");
const rows = document.querySelector("#files");
const empty = document.querySelector("#empty");
const count = document.querySelector("#file-count");
const status = document.querySelector("#status");
const input = document.querySelector("#file");
const pick = document.querySelector("#pick");
const refresh = document.querySelector("#refresh");
let busy = false;

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(path, {
      ...options,
      cache: "no-store",
      headers: { Authorization: "Bearer demo-token", ...options.headers },
    });
  } catch {
    throw new Error("The server is unavailable. Start it again and click Refresh.");
  }
  if (!response.ok) {
    const messages = {
      400: "The server could not accept the request.",
      401: "The server rejected the demo token.",
      404: "The file is no longer on the server.",
    };
    const message = messages[response.status] ?? "The server could not complete the request.";
    throw new Error(`${message} (HTTP ${response.status})`);
  }
  return response;
}

function showStatus(message, isError = false) {
  status.textContent = message;
  status.classList.toggle("error", isError);
}

function setBusy(value) {
  busy = value;
  pick.disabled = value;
  refresh.disabled = value;
  for (const button of rows.querySelectorAll("button")) button.disabled = value;
}

async function perform(action) {
  if (busy) return;
  setBusy(true);
  try {
    await action();
  } catch (error) {
    showStatus(error.message, true);
  } finally {
    setBusy(false);
  }
}

function filePath(name) {
  return "/files/" + encodeURIComponent(name);
}

async function loadFiles() {
  const response = await request("/files");
  const { files } = await response.json();
  rows.replaceChildren(...files.map(fileRow));
  count.textContent = files.length === 1 ? "1 file" : `${files.length} files`;
  table.hidden = files.length === 0;
  empty.hidden = files.length !== 0;
}

function fileRow({ name, size }) {
  const row = document.createElement("tr");
  row.insertCell().textContent = name;
  row.insertCell().textContent = `${size.toLocaleString()} B`;
  const actions = document.createElement("div");
  actions.className = "actions";
  const download = document.createElement("button");
  download.textContent = "Download";
  download.setAttribute("aria-label", `Download ${name}`);
  download.addEventListener("click", () => perform(async () => {
    showStatus(`Downloading ${name}…`);
    const response = await request(filePath(name));
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 30000);
    showStatus(`Download started for ${name}.`);
  }));
  const remove = document.createElement("button");
  remove.className = "danger";
  remove.textContent = "Delete";
  remove.setAttribute("aria-label", `Delete ${name}`);
  remove.addEventListener("click", () => {
    if (!window.confirm(`Delete ${name} from the server?`)) return;
    perform(async () => {
      await request(filePath(name), { method: "DELETE" });
      await loadFiles();
      showStatus(`Deleted ${name}.`);
    });
  });
  actions.append(download, remove);
  row.insertCell().append(actions);
  return row;
}

pick.addEventListener("click", () => input.click());
input.addEventListener("change", () => {
  const file = input.files[0];
  input.value = "";
  if (!file) return;
  perform(async () => {
    showStatus(`Uploading ${file.name}…`);
    await request(filePath(file.name), {
      method: "PUT",
      body: file,
      headers: { "Content-Type": "application/octet-stream" },
    });
    await loadFiles();
    showStatus(`Uploaded ${file.name}.`);
  });
});
refresh.addEventListener("click", () => perform(async () => {
  await loadFiles();
  showStatus("File list refreshed.");
}));
perform(async () => {
  await loadFiles();
  showStatus("Ready.");
});
