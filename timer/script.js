const cityMarkers = Array.from(document.querySelectorAll(".city-marker"));
const localeSelect = document.getElementById("localeSelect");
const localeAutoBtn = document.getElementById("localeAutoBtn");
const cityNameEl = document.getElementById("cityName");
const timezoneNameEl = document.getElementById("timezoneName");
const utcOffsetEl = document.getElementById("utcOffset");
const timeHoursEl = document.getElementById("timeHours");
const timeMinutesEl = document.getElementById("timeMinutes");
const timeSecondsEl = document.getElementById("timeSeconds");
const timeMeridiemEl = document.getElementById("timeMeridiem");
const millisecondsEl = document.getElementById("clockMilliseconds");
const dateDisplayEl = document.getElementById("dateDisplay");
const localeDisplayEl = document.getElementById("localeDisplay");
const phaseDisplayEl = document.getElementById("phaseDisplay");
const clockFaceEl = document.getElementById("clockFace");
const dayNightOverlay = document.getElementById("dayNightOverlay");

const localeLabels = Array.from(localeSelect.options).reduce((acc, option) => {
  acc[option.value] = option.text;
  return acc;
}, {});

const hourFormatters = new Map();

let activeMarker = null;
let currentTimezone = "Asia/Seoul";
let currentLocale = "ko-KR";
let autoLocale = true;

let timeFormatter;
let numericTimeFormatter;
let dateFormatter;
let offsetFormatter;

let previousSecond = null;
let previousMinute = null;
let tickerId;

function getHourFormatter(timeZone) {
  if (!hourFormatters.has(timeZone)) {
    hourFormatters.set(
      timeZone,
      new Intl.DateTimeFormat("en-US", {
        hour: "2-digit",
        hour12: false,
        timeZone,
      }),
    );
  }
  return hourFormatters.get(timeZone);
}

function updateFormatters() {
  timeFormatter = new Intl.DateTimeFormat(currentLocale, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    fractionalSecondDigits: 3,
    hour12: true,
    timeZone: currentTimezone,
  });

  numericTimeFormatter = new Intl.DateTimeFormat("en-US", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
    timeZone: currentTimezone,
  });

  dateFormatter = new Intl.DateTimeFormat(currentLocale, {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
    timeZone: currentTimezone,
  });

  try {
    offsetFormatter = new Intl.DateTimeFormat("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      timeZone: currentTimezone,
      timeZoneName: "shortOffset",
    });
  } catch (error) {
    offsetFormatter = new Intl.DateTimeFormat("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      timeZone: currentTimezone,
      timeZoneName: "short",
    });
  }
}

function formatOffset(now) {
  const parts = offsetFormatter.formatToParts(now);
  const tzPart = parts.find((part) => part.type === "timeZoneName");
  return tzPart ? tzPart.value.replace("GMT", "UTC") : currentTimezone;
}

function updateLocaleDisplay() {
  const option = localeSelect.options[localeSelect.selectedIndex];
  const label = option ? option.text : localeLabels[currentLocale] || currentLocale;
  localeDisplayEl.textContent = `Locale: ${label}`;
}

function updateAutoLocaleButton() {
  localeAutoBtn.textContent = autoLocale ? "Auto locale sync: ON" : "Auto locale sync: OFF";
  localeAutoBtn.setAttribute("aria-pressed", autoLocale ? "true" : "false");
}

function setLocale(nextLocale, { force = false } = {}) {
  if (!force && currentLocale === nextLocale) {
    return;
  }

  currentLocale = nextLocale;

  if (localeLabels[nextLocale]) {
    localeSelect.value = nextLocale;
  } else {
    const existingOption = Array.from(localeSelect.options).find(
      (option) => option.value === nextLocale,
    );
    if (!existingOption) {
      const option = document.createElement("option");
      option.value = nextLocale;
      option.textContent = nextLocale;
      localeSelect.append(option);
    }
    localeSelect.value = nextLocale;
  }

  const selectedOption = localeSelect.options[localeSelect.selectedIndex];
  if (selectedOption) {
    localeLabels[nextLocale] = selectedOption.text;
  }

  updateFormatters();
  updateLocaleDisplay();
}

function setActiveMarker(marker) {
  if (activeMarker === marker) {
    return;
  }

  activeMarker = marker;
  cityMarkers.forEach((btn) => {
    btn.classList.toggle("active", btn === marker);
  });
}

function applyCitySelection(marker, { userInitiated = false } = {}) {
  if (!marker) {
    return;
  }

  setActiveMarker(marker);

  currentTimezone = marker.dataset.timezone || currentTimezone;
  cityNameEl.textContent = marker.dataset.city || "Unknown";
  timezoneNameEl.textContent = currentTimezone;

  if (autoLocale && marker.dataset.locale) {
    setLocale(marker.dataset.locale, { force: true });
  } else {
    updateFormatters();
  }

  if (userInitiated && autoLocale && marker.dataset.locale) {
    updateLocaleDisplay();
  }

  updateCityPhases(new Date());
  updateDayNightOverlay(new Date());
  updateClock();
}

function triggerAnimation(className, duration) {
  clockFaceEl.classList.remove(className);
  void clockFaceEl.offsetWidth;
  clockFaceEl.classList.add(className);
  window.setTimeout(() => {
    clockFaceEl.classList.remove(className);
  }, duration);
}

function updateDayNightOverlay(now) {
  if (!dayNightOverlay) {
    return;
  }

  const totalMinutes = now.getUTCHours() * 60 + now.getUTCMinutes() + now.getUTCSeconds() / 60;
  const dayOffset = ((totalMinutes % (24 * 60)) / (24 * 60)) * 100;
  dayNightOverlay.style.setProperty("--day-offset", dayOffset.toFixed(2));
}

function computePhase(hour24) {
  if (hour24 >= 5 && hour24 < 6) {
    return "Dawn";
  }
  if (hour24 >= 6 && hour24 < 18) {
    return "Day";
  }
  if (hour24 >= 18 && hour24 < 20) {
    return "Dusk";
  }
  return "Night";
}

function updateCityPhases(now) {
  cityMarkers.forEach((marker) => {
    const timeZone = marker.dataset.timezone;
    const formatter = getHourFormatter(timeZone);
    const hours = Number(formatter.format(now));
    const phase = computePhase(hours);
    marker.dataset.phase = phase.toLowerCase();
  });
}

function updateClock() {
  if (!timeFormatter || !numericTimeFormatter || !dateFormatter || !offsetFormatter) {
    updateFormatters();
  }

  const now = new Date();
  const parts = timeFormatter.formatToParts(now);
  const map = {};

  parts.forEach((part) => {
    if (part.type === "literal") {
      return;
    }
    map[part.type] = part.value;
  });

  const numericTime = numericTimeFormatter.format(now).split(":");
  const hour24 = Number(numericTime[0]);
  const minuteNum = Number(numericTime[1]);
  const secondNum = Number(numericTime[2]);

  timeHoursEl.textContent = map.hour || "00";
  timeMinutesEl.textContent = map.minute || "00";
  timeSecondsEl.textContent = map.second || "00";
  millisecondsEl.textContent = `${map.fractionalSecond || now.getMilliseconds().toString().padStart(3, "0")} ms`;
  timeMeridiemEl.textContent = hour24 >= 12 ? "PM" : "AM";
  dateDisplayEl.textContent = dateFormatter.format(now);

  const phase = computePhase(hour24);
  phaseDisplayEl.textContent = `Local phase: ${phase}`;

  if (previousSecond !== null && secondNum !== previousSecond) {
    triggerAnimation("tick-pulse", 320);
    updateDayNightOverlay(now);
    updateCityPhases(now);
  }

  if (previousMinute !== null && minuteNum !== previousMinute) {
    triggerAnimation("minute-impact", 550);
  }

  previousSecond = secondNum;
  previousMinute = minuteNum;

  utcOffsetEl.textContent = formatOffset(now);
}

function startTicker() {
  if (tickerId) {
    window.clearInterval(tickerId);
  }
  tickerId = window.setInterval(updateClock, 50);
}

function init() {
  const defaultMarker =
    cityMarkers.find((marker) => marker.dataset.city === "Seoul") || cityMarkers[0];

  updateAutoLocaleButton();
  applyCitySelection(defaultMarker);
  localeSelect.value = currentLocale;
  updateLocaleDisplay();
  updateFormatters();
  updateCityPhases(new Date());
  updateDayNightOverlay(new Date());
  updateClock();
  startTicker();
}

cityMarkers.forEach((marker) => {
  marker.addEventListener("click", () => {
    applyCitySelection(marker, { userInitiated: true });
  });
});

localeSelect.addEventListener("change", (event) => {
  autoLocale = false;
  updateAutoLocaleButton();
  setLocale(event.target.value, { force: true });
  updateClock();
});

localeAutoBtn.addEventListener("click", () => {
  autoLocale = !autoLocale;
  updateAutoLocaleButton();
  if (autoLocale && activeMarker && activeMarker.dataset.locale) {
    setLocale(activeMarker.dataset.locale, { force: true });
  }
  updateClock();
});

window.addEventListener("focus", () => {
  updateClock();
});

init();
