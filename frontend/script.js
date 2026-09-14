// Remplace cette valeur par la sortie "api_endpoint" donnée par `terraform output`
// après le déploiement, ex: https://abcd1234.execute-api.eu-west-3.amazonaws.com/count
const API_ENDPOINT = "https://hyb7b8bkh9.execute-api.eu-west-3.amazonaws.com/count";

async function loadVisitorCount() {
  const el = document.getElementById("visitor-count");
  try {
    const response = await fetch(API_ENDPOINT);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    el.textContent = data.count;
  } catch (error) {
    console.error("Impossible de charger le compteur de visites :", error);
    el.textContent = "indisponible";
  }
}

loadVisitorCount();
