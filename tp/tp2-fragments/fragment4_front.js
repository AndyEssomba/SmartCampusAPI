// Fragment 4 — Application web (SPA) : affichage des notes et redirection après connexion

async function login(email, password) {
  const r = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await r.json();
  localStorage.setItem("token", data.token);
  const next = new URLSearchParams(location.search).get("next") || "/";
  location.href = next;
}

async function showGrades(studentId) {
  const r = await fetch(`/api/students/${studentId}/grades`, {
    headers: { Authorization: "Bearer " + localStorage.getItem("token") },
  });
  const data = await r.json();
  let html = "";
  for (const g of data.grades) {
    html += `<tr><td>${g.course}</td><td>${g.value}</td><td>${g.comment}</td></tr>`;
  }
  document.getElementById("grades").innerHTML = html;
  if (data.message) eval(data.message);   // messages dynamiques envoyés par le serveur
}
