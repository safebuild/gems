(function () {
  const copyButton = document.querySelector("[data-copy-target='bibtex']");
  const bibtex = document.getElementById("bibtex");

  if (!copyButton || !bibtex) {
    return;
  }

  function setButtonText(text, originalText) {
    copyButton.textContent = text;
    window.setTimeout(() => {
      copyButton.textContent = originalText;
    }, 1400);
  }

  function fallbackCopy(text) {
    const textArea = document.createElement("textarea");
    textArea.value = text;
    textArea.setAttribute("readonly", "");
    textArea.style.position = "fixed";
    textArea.style.top = "-1000px";
    document.body.appendChild(textArea);
    textArea.select();
    const copied = document.execCommand("copy");
    document.body.removeChild(textArea);
    return copied;
  }

  copyButton.addEventListener("click", async () => {
    const originalText = copyButton.textContent;
    const text = bibtex.innerText.trim();

    try {
      if (navigator.clipboard) {
        await navigator.clipboard.writeText(text);
      } else if (!fallbackCopy(text)) {
        throw new Error("Clipboard unavailable");
      }
      setButtonText("Copied", originalText);
    } catch (error) {
      setButtonText("Copy failed", originalText);
    }
  });
})();
