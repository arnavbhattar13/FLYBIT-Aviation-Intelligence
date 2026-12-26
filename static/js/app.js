const toast = document.getElementById("toast");
let toastTimer;
document.querySelectorAll("[data-soon]").forEach((item) => {
  item.addEventListener("click", (event) => {
    event.preventDefault();
    toast.textContent = `${item.dataset.soon} will be built in an upcoming FLYBIT phase.`;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
  });
});

// Small connectivity check: the dashboard can confirm its Flask backend is running.
fetch("/health")
  .then((response) => response.json())
  .then((data) => console.info("FLYBIT backend:", data.status))
  .catch(() => console.warn("Could not reach the FLYBIT backend."));
