// This fixture deliberately delivers the story after the first response.
const placeholder = document.getElementById("draft-article");

async function loadCaseStudy() {
  try {
    const response = await fetch("case-study.html");
    if (!response.ok) throw new Error("Case study unavailable");
    const content = new DOMParser().parseFromString(await response.text(), "text/html");
    const article = content.querySelector("article");
    if (!article) throw new Error("Case study missing");
    placeholder.replaceWith(document.importNode(article, true));
  } catch {
    placeholder.textContent = "The case study couldn’t load.";
  }
}

loadCaseStudy();
