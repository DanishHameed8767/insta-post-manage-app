document.addEventListener("DOMContentLoaded", function () {
  // Show/hide schedule fields
  const scheduleCheckbox = document.getElementById("schedule_post");
  const scheduleFields = document.getElementById("schedule_fields");

  if (scheduleCheckbox && scheduleFields) {
    scheduleCheckbox.addEventListener("change", function () {
      scheduleFields.style.display = this.checked ? "block" : "none";

      // Set minimum date to today
      if (this.checked) {
        const today = new Date().toISOString().split("T")[0];
        document.getElementById("schedule_date").setAttribute("min", today);

        // Set default time to current time + 1 hour
        const now = new Date();
        now.setHours(now.getHours() + 1);
        const hours = now.getHours().toString().padStart(2, "0");
        const minutes = now.getMinutes().toString().padStart(2, "0");
        document.getElementById("schedule_time").value = `${hours}:${minutes}`;
      }
    });
  }

  // Preview media before upload
  const mediaInput = document.getElementById("media");
  if (mediaInput) {
    mediaInput.addEventListener("change", function (e) {
      if (this.files && this.files[0]) {
        const file = this.files[0];
        const fileSize = file.size / 1024 / 1024; // MB
        const fileType = file.type;

        // Validate file size
        if (fileType.startsWith("video/") && fileSize > 1000) {
          alert("Video files must be less than 1GB");
          this.value = "";
          return;
        }

        if (fileType.startsWith("image/") && fileSize > 10) {
          alert("Image files must be less than 10MB");
          this.value = "";
          return;
        }

        const reader = new FileReader();

        // Create preview container if it doesn't exist
        let previewContainer = document.getElementById("media_preview");
        if (!previewContainer) {
          previewContainer = document.createElement("div");
          previewContainer.id = "media_preview";
          previewContainer.className = "mb-3";
          this.parentNode.appendChild(previewContainer);
        }

        previewContainer.innerHTML = "";

        // Add file info
        const fileInfo = document.createElement("div");
        fileInfo.className = "small text-muted mb-2";
        fileInfo.textContent = `File: ${file.name} (${fileSize.toFixed(2)}MB)`;
        previewContainer.appendChild(fileInfo);

        if (fileType.startsWith("image/")) {
          reader.onload = function (e) {
            const img = document.createElement("img");
            img.src = e.target.result;
            img.className = "img-fluid rounded";
            img.style.maxHeight = "200px";
            previewContainer.appendChild(img);
          };
          reader.readAsDataURL(file);
        } else if (fileType.startsWith("video/")) {
          reader.onload = function (e) {
            const videoContainer = document.createElement("div");
            videoContainer.className = "position-relative";

            const video = document.createElement("video");
            video.src = e.target.result;
            video.controls = true;
            video.className = "img-fluid rounded";
            video.style.maxHeight = "200px";

            const badge = document.createElement("span");
            badge.className = "position-absolute top-0 end-0 badge bg-info";
            badge.textContent = "Video";
            badge.style.margin = "5px";

            videoContainer.appendChild(video);
            videoContainer.appendChild(badge);
            previewContainer.appendChild(videoContainer);
          };
          reader.readAsDataURL(file);
        }
      }
    });
  }

  // Form validation
  const form = document.querySelector("form");
  if (form) {
    form.addEventListener("submit", function (e) {
      const message = document.getElementById("message").value;
      const media = document.getElementById("media").files[0];
      const schedulePost = document.getElementById("schedule_post").checked;
      const scheduleDate = document.getElementById("schedule_date").value;
      const scheduleTime = document.getElementById("schedule_time").value;

      if (!message && !media) {
        e.preventDefault();
        alert("Please provide either a message or media file");
        return false;
      }

      if (schedulePost && (!scheduleDate || !scheduleTime)) {
        e.preventDefault();
        alert("Please provide both date and time for scheduling");
        return false;
      }
    });
  }
});
