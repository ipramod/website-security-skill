const rerun = document.querySelector("button");
const summary = document.getElementById("summary");
let corrected = false;

async function refresh() {
  rerun.disabled = true;
  try {
    const results = await runDemo(WebsiteChecks, corrected);
    const all = [...results.orders, ...results.enquiries];
    const failed = all.filter(check => !check.passed).length;
    for (const [key, checks] of Object.entries(results)) {
      const list = document.getElementById(key);
      list.replaceChildren();
      for (const check of checks) {
        const row = document.createElement("li");
        const badge = document.createElement("strong");
        badge.textContent = check.passed ? "Pass" : "Fail";
        badge.className = check.passed ? "pass" : "fail";
        row.append(badge, document.createTextNode(check.name));
        if (!check.passed) {
          const note = document.createElement("small");
          note.textContent = check.expectation;
          row.append(note);
        }
        list.append(row);
      }
    }
    document.getElementById("orderNote").textContent = corrected
      ? "Each session has its own cache entry. Bob gets B1 even after Alice opens the page."
      : "Both customers use the same cache entry. Alice opens the page first, so Bob gets A1 too.";
    document.getElementById("formNote").textContent = corrected
      ? "The retry keeps its original request ID. A new booking still gets its own notification."
      : "The site saves one booking but queues two emails. Even after a second booking, the queue still has one email too many.";
    document.getElementById("state").textContent = corrected ? "After the changes" : "Before the changes";
    summary.textContent = (all.length - failed) + " of " + all.length + " checks passed";
    rerun.textContent = corrected ? "Reset the example" : "Apply the sample fixes and rerun";
    rerun.disabled = false;
  } catch {
    summary.textContent = "The demo couldn't run. Open the file from a complete copy of the repository.";
  }
}

rerun.addEventListener("click", () => {
  corrected = !corrected;
  refresh();
});
refresh();
