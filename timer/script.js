const clockElement = document.getElementById("clock");

function updateClock() {
  const now = new Date();
  const time = now.toLocaleTimeString(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });

  const date = now.toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
    weekday: "long",
  });

  clockElement.textContent = `${date} • ${time}`;
}

updateClock();
setInterval(updateClock, 1000);
