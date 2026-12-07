const status = document.querySelector("#copy-status");
let clearStatus;

for (const button of document.querySelectorAll("[data-copy]")) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    const prompt = document.getElementById(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(prompt.textContent);
      status.textContent = "提示词已复制。";
    } catch {
      prompt.closest("details").open = true;
      const range = document.createRange();
      range.selectNodeContents(prompt);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = "提示词已选中，请使用复制快捷键。";
    }
    clearTimeout(clearStatus);
    clearStatus = setTimeout(() => { status.textContent = ""; }, 3500);
  });
}
