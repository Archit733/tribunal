// Keeps the seven states up to date while a run is working. It never receives an argument or a ruling.
const box = document.getElementById("progress");
const news = document.getElementById("news");

async function update() {
  try {
    const answer = await fetch(box.dataset.address);
    if (!answer.ok) throw new Error(answer.status);
    const { running, roles } = await answer.json();
    for (const [id, state] of Object.entries(roles)) {
      const place = box.querySelector(`[data-role="${id}"]`);
      place.textContent = state;
      place.dataset.state = state;
    }
    if (!running) {
      // Reloading would wipe a verdict that is still being written.
      if (box.dataset.decided === "yes") location.reload();
      else {
        document.getElementById("stage").textContent = "The agents have finished";
        news.textContent = "Save your verdict to read what they wrote.";
      }
      return;
    }
  } catch {
    news.textContent = "The connection was lost. The run goes on, and this page will try again.";
  }
  setTimeout(update, 2000);
}

setTimeout(update, 1000);
