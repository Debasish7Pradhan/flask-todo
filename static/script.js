const taskInput = document.getElementById("task-input");
const addBtn = document.getElementById("add-btn");
const taskList = document.getElementById("task-list");
const clearAllBtn = document.getElementById("clear-all");
const taskCount = document.getElementById("task-count");

// Load tasks from localStorage
window.onload = loadTasks;

function loadTasks() {
  const savedTasks = JSON.parse(localStorage.getItem("tasks")) || [];
  savedTasks.forEach((task) => addTask(task.text, task.completed));
  updateTaskCount();
}

function addTask(taskText, completed = false) {
  if (taskText.trim() === "") return;

  const li = document.createElement("li");

  const span = document.createElement("span");
  span.textContent = taskText;
  if (completed) span.classList.add("completed");

  span.addEventListener("click", () => {
    span.classList.toggle("completed");
    updateStorage();
  });

  const delBtn = document.createElement("button");
  delBtn.textContent = "Delete";
  delBtn.classList.add("delete-btn");

  delBtn.addEventListener("click", () => {
    li.remove();
    updateStorage();
  });

  li.appendChild(span);
  li.appendChild(delBtn);
  taskList.appendChild(li);

  updateStorage();
  taskInput.value = "";
}

addBtn.addEventListener("click", () => addTask(taskInput.value));

taskInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") addTask(taskInput.value);
});

clearAllBtn.addEventListener("click", () => {
  taskList.innerHTML = "";
  updateStorage();
});

function updateStorage() {
  const tasks = [];
  document.querySelectorAll("#task-list li").forEach((li) => {
    const text = li.querySelector("span").textContent;
    const completed = li.querySelector("span").classList.contains("completed");
    tasks.push({ text, completed });
  });
  localStorage.setItem("tasks", JSON.stringify(tasks));
  updateTaskCount();
}

function updateTaskCount() {
  const total = document.querySelectorAll("#task-list li").length;
  taskCount.textContent = `${total} ${total === 1 ? "task" : "tasks"}`;
}