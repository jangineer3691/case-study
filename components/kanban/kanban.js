(function () {
  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
  }

  const board = document.getElementById("kanban-board");
  if (!board) return;

  const moveUrl = board.dataset.moveUrl;
  const csrftoken = getCookie("csrftoken");

  document.querySelectorAll(".kanban-column").forEach((colEl) => {
    new Sortable(colEl, {
      group: "kanban",
      animation: 150,
      ghostClass: "opacity-50",
      onEnd: async function (evt) {
        const taskEl = evt.item;
        const taskId = taskEl.dataset.taskId;
        const newStatus = String(evt.to.dataset.status || "").trim();
        const oldColumn = evt.from;

        try {
          const formData = new FormData();
          formData.append("task_id", taskId);
          formData.append("new_status", newStatus);

          const res = await fetch(moveUrl, {
            method: "POST",
            headers: { "X-CSRFToken": csrftoken },
            body: formData
          });

          if (!res.ok) throw new Error("Move failed");
          const data = await res.json();
          if (!data.ok) throw new Error(data.error || "Move failed");
        } catch (e) {
          // revert on failure
          oldColumn.appendChild(taskEl);
          console.error(e);
          alert("Could not update task status.");
        }
      }
    });
  });
})();