"use strict";

document.addEventListener("DOMContentLoaded", () => {
  const reloadButton = document.querySelector("#reload-page");
  if (!reloadButton) return;
  reloadButton.addEventListener("click", () => {
    reloadButton.disabled = true;
    reloadButton.textContent = "Atualizando...";
    window.location.reload();
  });
});
