const form = document.getElementById("task-form");
const titleInput = document.getElementById("task-title");
const list = document.getElementById("task-list");
const statusBox = document.getElementById("status");

function apiUrl(path = "/tasks") {
  if (!window.API_BASE_URL) throw new Error("API configuration is missing.");
  return `${window.API_BASE_URL}${path}`;
}

async function request(path, options = {}) {
  const result = await fetch(apiUrl(path), {
    ...options,
    headers: { "content-type": "application/json", ...(options.headers || {}) }
  });
  const data = await result.json();
  if (!result.ok) throw new Error(data.error || `Request failed (${result.status})`);
  return data;
}

function showError(error) {
  statusBox.textContent = error.message;
}

async function loadTasks() {
  try {
    statusBox.textContent = "";
    const data = await request();
    list.replaceChildren();

    for (const task of data.tasks) {
      const item = document.createElement("li");
      const label = document.createElement("span");
      label.textContent = task.title;
      if (task.done) label.className = "done";

      const toggle = document.createElement("button");
      toggle.textContent = task.done ? "Undo" : "Complete";
      toggle.addEventListener("click", async () => {
        try {
          await request(`/tasks/${encodeURIComponent(task.task_id)}`, {
            method: "PUT",
            body: JSON.stringify({ done: !task.done })
          });
          await loadTasks();
        } catch (error) { showError(error); }
      });

      const remove = document.createElement("button");
      remove.textContent = "Delete";
      remove.addEventListener("click", async () => {
        try {
          await request(`/tasks/${encodeURIComponent(task.task_id)}`, { method: "DELETE" });
          await loadTasks();
        } catch (error) { showError(error); }
      });

      item.append(label, toggle, remove);
      list.append(item);
    }
  } catch (error) { showError(error); }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const title = titleInput.value.trim();
  if (!title) return;

  try {
    await request("/tasks", { method: "POST", body: JSON.stringify({ title }) });
    titleInput.value = "";
    await loadTasks();
  } catch (error) { showError(error); }
});

loadTasks();
