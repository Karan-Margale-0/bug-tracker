// Keep the totals at the top of the page correct after a status change.
function changeTotal(status, amount) {
  const total = document.querySelector(`[data-total="${status}"]`);
  total.textContent = Number(total.textContent) + amount;
}

// Change a bug's status straight from the list, without opening it.
document.querySelectorAll(".quick-status").forEach((select) => {
  let saved = select.value;
  select.addEventListener("change", async () => {
    const message = document.getElementById("message");
    try {
      const response = await fetch(`/api/bugs/${select.dataset.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: select.value }),
      });
      if (!response.ok) throw new Error();
      changeTotal(saved, -1);
      changeTotal(select.value, 1);
      saved = select.value;
      message.textContent = `Bug ${select.dataset.id} is now "${saved}".`;
    } catch {
      select.value = saved;
      message.textContent = "The status could not be saved. Please try again.";
    }
  });
});

// Filter as soon as a menu changes, so the button is only needed for the search box.
document.querySelectorAll("#filters select").forEach((select) => {
  select.addEventListener("change", () => select.form.submit());
});

document.getElementById("delete")?.addEventListener("submit", (event) => {
  if (!confirm("Delete this bug and its comments?")) event.preventDefault();
});
