"use strict";
const root = document.documentElement;
const theme = document.querySelector("#theme");
function applyTheme(value) {
  root.dataset.theme = value;
  theme.setAttribute("aria-pressed", String(value === "dark"));
}
try {
  const saved = localStorage.getItem("taskforge-theme");
  if (saved === "dark" || saved === "light") applyTheme(saved);
} catch {}
if (!root.dataset.theme) applyTheme(matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
theme.hidden = false;
theme.addEventListener("click", () => {
  const value = root.dataset.theme === "dark" ? "light" : "dark";
  applyTheme(value);
  try { localStorage.setItem("taskforge-theme", value); } catch {}
});
const search = document.querySelector("#task-search");
const tasks = [...document.querySelectorAll("[data-task]")];
search.closest("label").hidden = false;
search.addEventListener("input", () => {
  const query = search.value.trim().toLowerCase();
  for (const task of tasks) task.hidden = !task.dataset.task.toLowerCase().includes(query);
  document.querySelector("#task-count").textContent = tasks.filter(task => !task.hidden).length + " matching tasks";
});
const copy = document.querySelector("#copy-install");
if (navigator.clipboard) copy.hidden = false;
copy.addEventListener("click", async () => {
  const status = document.querySelector("#copy-status");
  try {
    await navigator.clipboard.writeText(document.querySelector("#install-code").textContent);
    status.textContent = "Copied.";
  } catch {
    status.textContent = "Clipboard unavailable. Select the commands to copy them.";
  }
});
