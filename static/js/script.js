document.addEventListener("DOMContentLoaded", function () {
  const deleteButtons = document.querySelectorAll(".btn-delete");
  deleteButtons.forEach((button) => {
    button.addEventListener("click", function (e) {
      if (
        !confirm(
          "Are you sure you want to delete this post? This action cannot be undone."
        )
      ) {
        e.preventDefault();
      }
    });
  });

  const messageTextarea = document.getElementById("message");
  if (messageTextarea) {
    const counter = document.createElement("div");
    counter.className = "form-text text-end";
    counter.textContent = "0 characters";
    messageTextarea.parentNode.appendChild(counter);

    messageTextarea.addEventListener("input", function () {
      counter.textContent = `${this.value.length} characters`;

      if (this.value.length > 60000) {
        counter.classList.add("text-danger");
        counter.textContent += " (Approaching Facebook character limit)";
      } else {
        counter.classList.remove("text-danger");
      }
    });
  }

  const alerts = document.querySelectorAll(".alert");
  alerts.forEach((alert) => {
    setTimeout(() => {
      const bsAlert = new bootstrap.Alert(alert);
      bsAlert.close();
    }, 5000);
  });
});
