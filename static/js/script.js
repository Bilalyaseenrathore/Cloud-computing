// TaskFlow - small, beginner-friendly JavaScript

// 1. Mobile sidebar toggle
(function () {
  var btn = document.getElementById("menuBtn");
  var sidebar = document.getElementById("sidebar");
  var scrim = document.getElementById("scrim");
  if (!btn || !sidebar) return;
  function toggle(open) {
    sidebar.classList.toggle("open", open);
    scrim.classList.toggle("show", open);
  }
  btn.addEventListener("click", function () { toggle(!sidebar.classList.contains("open")); });
  scrim.addEventListener("click", function () { toggle(false); });
})();

// 2. Tasks page: filter tasks and change status
(function () {
  var table = document.getElementById("taskTable");
  if (!table) return;

  var rows = Array.prototype.slice.call(table.querySelectorAll("tbody tr"));
  var chips = document.querySelectorAll("#statusFilters .chip");
  var search = document.getElementById("taskSearch");
  var priority = document.getElementById("priorityFilter");
  var emptyMsg = document.getElementById("emptyMsg");
  var currentStatus = "all";

  var badgeClass = { "Done": "s-done", "In Progress": "s-progress", "To Do": "s-todo" };

  function paintBadge(row) {
    var badge = row.querySelector(".status-badge");
    badge.textContent = row.dataset.status;
    badge.className = "badge status-badge " + badgeClass[row.dataset.status];
  }

  function updateCounts() {
    var c = { "To Do": 0, "In Progress": 0, "Done": 0 };
    rows.forEach(function (r) { c[r.dataset.status]++; });
    document.getElementById("count-todo").textContent = c["To Do"];
    document.getElementById("count-progress").textContent = c["In Progress"];
    document.getElementById("count-done").textContent = c["Done"];
  }

  function applyFilters() {
    var text = search.value.trim().toLowerCase();
    var visible = 0;
    rows.forEach(function (r) {
      var show =
        (currentStatus === "all" || r.dataset.status === currentStatus) &&
        (priority.value === "all" || r.dataset.priority === priority.value) &&
        r.dataset.name.indexOf(text) !== -1;
      r.hidden = !show;
      if (show) visible++;
    });
    emptyMsg.hidden = visible !== 0;
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      chips.forEach(function (c) { c.classList.remove("active"); });
      chip.classList.add("active");
      currentStatus = chip.dataset.filter;
      applyFilters();
    });
  });

  rows.forEach(function (row) {
    paintBadge(row);
    row.querySelector(".status-select").addEventListener("change", function (e) {
      row.dataset.status = e.target.value;
      paintBadge(row);
      updateCounts();
      applyFilters();
    });
  });

  search.addEventListener("input", applyFilters);
  priority.addEventListener("change", applyFilters);
  updateCounts();
})();
