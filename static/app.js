let token = null;
const $ = (selector) => document.querySelector(selector);

async function api(method, url, data) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(url, { method, headers, body: data && JSON.stringify(data) });
  const result = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}

async function run(action) {
  $("#message").textContent = "";
  try { await action(); } catch (e) { $("#message").textContent = e.message; }
}

async function refresh() {
  const tasks = await api("GET", "/api/tasks");
  const open = tasks.filter((t) => !t.done).length;
  $("[data-testid=counter]").textContent = `${open} open of ${tasks.length}`;
  $("#tasks").replaceChildren(...tasks.map(row));
}

function row(task) {
  const item = document.createElement("li");
  const box = document.createElement("input");
  box.type = "checkbox";
  box.checked = task.done;
  box.setAttribute("aria-label", `Done: ${task.title}`);
  box.onchange = () => run(async () => {
    await api("PATCH", `/api/tasks/${task.id}`, { done: box.checked });
    await refresh();
  });
  const title = document.createElement("span");
  title.textContent = task.title;
  title.className = task.done ? "done" : "";
  const priority = document.createElement("em");
  priority.textContent = task.priority;
  const remove = document.createElement("button");
  remove.textContent = "Delete";
  remove.onclick = () => run(async () => {
    await api("DELETE", `/api/tasks/${task.id}`);
    await refresh();
  });
  item.append(box, title, priority, remove);
  return item;
}

$("#login-form").onsubmit = (event) => {
  event.preventDefault();
  const form = event.target;
  run(async () => {
    ({ token } = await api("POST", "/api/login", Object.fromEntries(new FormData(form))));
    await refresh();
    form.reset();
    form.hidden = true;
    $("#board").hidden = false;
  });
};

$("#task-form").onsubmit = (event) => {
  event.preventDefault();
  const form = event.target;
  run(async () => {
    await api("POST", "/api/tasks", Object.fromEntries(new FormData(form)));
    form.reset();
    await refresh();
  });
};

$("#logout").onclick = () => {
  token = null;
  $("#board").hidden = true;
  $("#login-form").hidden = false;
  $("#message").textContent = "";
};
