const API_BASE_URL = "http://localhost:5000";
const TOKEN_KEY = "taskflow_token";
const USER_KEY = "taskflow_user";

const $ = (id) => document.getElementById(id);
const token = sessionStorage.getItem(TOKEN_KEY);

if (!token) {
  window.location.replace("login.html");
}

let tasks = [];
let filter = "all";
let editingId = null;

const rows = $("task-rows");

function apiRequest(path, options = {}) {
  return fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
      ...(options.headers || {})
    }
  }).then(async (response) => {
    const data = await response.json().catch(() => ({}));

    if (response.status === 401) {
      sessionStorage.removeItem(TOKEN_KEY);
      sessionStorage.removeItem(USER_KEY);
      window.location.replace("login.html");
      throw new Error("Your session has expired. Please sign in again.");
    }

    if (!response.ok) {
      throw new Error(data.error || data.message || "Request failed.");
    }

    return data;
  });
}

function toUiStatus(status) {
  return {
    pending: "todo",
    in_progress: "in-progress",
    completed: "completed"
  }[status] || "todo";
}

function toApiStatus(status) {
  return {
    todo: "pending",
    "in-progress": "in_progress",
    completed: "completed"
  }[status] || "pending";
}

function labelStatus(status) {
  return status === "in-progress"
    ? "In progress"
    : status === "completed"
      ? "Completed"
      : "To do";
}

function escapeHtml(value = "") {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[character]);
}

function toast(message) {
  const element = $("toast");
  element.textContent = message;
  element.classList.add("show");
  setTimeout(() => element.classList.remove("show"), 2500);
}

async function loadTasks() {
  try {
    const data = await apiRequest("/api/tasks");
    tasks = (data.tasks || []).map((task) => ({
      ...task,
      status: toUiStatus(task.status)
    }));
    render();
  } catch (error) {
    toast(error.message);
  }
}

function render() {
  const query = $("search").value.trim().toLowerCase();

  const shown = tasks.filter((task) => {
    const matchesFilter = filter === "all" || task.status === filter;
    const matchesSearch =
      task.title.toLowerCase().includes(query) ||
      (task.description || "").toLowerCase().includes(query);

    return matchesFilter && matchesSearch;
  });

  rows.innerHTML = shown.map((task) => `
    <tr>
      <td>
        <div class="task-name">
          <button
            class="task-check ${task.status === "completed" ? "done" : ""}"
            data-complete="${task.id}"
            aria-label="Toggle completion"
          >${task.status === "completed" ? "✓" : ""}</button>
          <span>${escapeHtml(task.title)}</span>
        </div>
      </td>
      <td>${escapeHtml(task.description || "No description")}</td>
      <td><span class="status ${task.status}">${labelStatus(task.status)}</span></td>
      <td>
        <button class="row-menu" data-edit="${task.id}" aria-label="Edit task">Edit</button>
        <button class="row-menu" data-delete="${task.id}" aria-label="Delete task">Delete</button>
      </td>
    </tr>
  `).join("") || `
    <tr>
      <td colspan="4" style="padding:25px;text-align:center;color:#9aa1ae">
        No tasks found. Add a task to get started.
      </td>
    </tr>
  `;

  const inProgress = tasks.filter((task) => task.status === "in-progress").length;
  const completed = tasks.filter((task) => task.status === "completed").length;

  $("total-count").textContent = tasks.length;
  $("progress-count").textContent = inProgress;
  $("completed-count").textContent = completed;
  $("overdue-count").textContent = "N/A";
  $("nav-task-count").textContent = tasks.length;
  $("all-tab-count").textContent = tasks.length;
  $("showing-count").textContent = `Showing ${shown.length} of ${tasks.length} tasks`;
}

function openModal(task = null) {
  editingId = task ? task.id : null;

  $("modal-title").textContent = task ? "Edit task" : "Create a task";
  $("task-title").value = task?.title || "";
  $("task-description").value = task?.description || "";
  $("task-status").value = task?.status || "todo";
  $("modal-backdrop").hidden = false;
  $("task-title").focus();
}

function closeModal() {
  $("modal-backdrop").hidden = true;
  editingId = null;
}

$("add-task-top").onclick = () => openModal();
$("close-modal").onclick = closeModal;
$("cancel-modal").onclick = closeModal;
$("search").oninput = render;

document.querySelectorAll(".tab").forEach((button) => {
  button.onclick = () => {
    document.querySelectorAll(".tab").forEach((item) => {
      item.classList.remove("active");
    });

    button.classList.add("active");
    filter = button.dataset.filter;
    render();
  };
});

rows.addEventListener("click", async (event) => {
  const completeButton = event.target.closest("[data-complete]");
  const editButton = event.target.closest("[data-edit]");
  const deleteButton = event.target.closest("[data-delete]");

  if (completeButton) {
    const task = tasks.find(
      (item) => item.id === Number(completeButton.dataset.complete)
    );

    if (!task) return;

    const newStatus = task.status === "completed" ? "pending" : "completed";

    try {
      await apiRequest(`/api/tasks/${task.id}`, {
        method: "PUT",
        body: JSON.stringify({ status: newStatus })
      });

      toast("Task status updated");
      await loadTasks();
    } catch (error) {
      toast(error.message);
    }
  }

  if (editButton) {
    const task = tasks.find(
      (item) => item.id === Number(editButton.dataset.edit)
    );

    if (task) openModal(task);
  }

  if (deleteButton) {
    const taskId = Number(deleteButton.dataset.delete);

    if (!confirm("Are you sure you want to delete this task?")) return;

    try {
      await apiRequest(`/api/tasks/${taskId}`, { method: "DELETE" });
      toast("Task deleted");
      await loadTasks();
    } catch (error) {
      toast(error.message);
    }
  }
});

$("task-form").onsubmit = async (event) => {
  event.preventDefault();

  const payload = {
    title: $("task-title").value.trim(),
    description: $("task-description").value.trim(),
    status: toApiStatus($("task-status").value)
  };

  try {
    if (editingId !== null) {
      await apiRequest(`/api/tasks/${editingId}`, {
        method: "PUT",
        body: JSON.stringify(payload)
      });
      toast("Task updated");
    } else {
      await apiRequest("/api/tasks", {
        method: "POST",
        body: JSON.stringify(payload)
      });
      toast("Task created");
    }

    closeModal();
    await loadTasks();
  } catch (error) {
    toast(error.message);
  }
};

$("view-all").onclick = () => {
  filter = "all";

  document.querySelectorAll(".tab").forEach((button) => {
    button.classList.toggle("active", button.dataset.filter === "all");
  });

  render();
};

$("focus-btn").onclick = () => {
  toast("Focus on one task at a time.");
};

$("focus-task-btn").onclick = () => {
  const task = tasks.find((item) => item.status !== "completed");
  if (task) openModal(task);
  else toast("No outstanding tasks.");
};

const user = JSON.parse(sessionStorage.getItem(USER_KEY) || "null");
if (user?.username) {
  document.querySelector(".profile-copy strong").textContent = user.username;
}

loadTasks();
