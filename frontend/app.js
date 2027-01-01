const list = document.getElementById("list");
const form = document.getElementById("form");
const input = document.getElementById("title");
const statusLine = document.getElementById("status");

async function api(path = "", method = "GET", body) {
  const res = await fetch("/api/tasks" + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body && JSON.stringify(body),
  });
  if (!res.ok) throw new Error(res.status);
  return res.status === 204 ? null : res.json();
}

async function run(action) {
  try {
    await action();
    await load();
  } catch {
    statusLine.textContent = "Няма връзка със сървъра. Опитай пак.";
  }
}

async function load() {
  const tasks = await api();
  statusLine.textContent = tasks.length ? "" : "Още няма задачи. Добави първата.";
  list.replaceChildren(...tasks.map(render));
}

function render(task) {
  const li = document.createElement("li");
  const label = document.createElement("label");
  const box = document.createElement("input");
  box.type = "checkbox";
  box.checked = task.done;
  box.onchange = () => run(() => api("/" + task.id, "PUT", { title: task.title, done: box.checked }));
  const text = document.createElement("span");
  text.textContent = task.title;
  const del = document.createElement("button");
  del.textContent = "Изтрий";
  del.onclick = () => run(() => api("/" + task.id, "DELETE"));
  label.append(box, text);
  li.append(label, del);
  return li;
}

form.onsubmit = (e) => {
  e.preventDefault();
  run(async () => {
    await api("", "POST", { title: input.value });
    input.value = "";
  });
};

run(async () => {});
