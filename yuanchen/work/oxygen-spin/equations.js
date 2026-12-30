if (window.katex) {
  for (const element of document.querySelectorAll('[data-tex]')) {
    katex.render(element.dataset.tex, element, {displayMode: true});
  }
}

// Keep links to individual equations usable inside the condensed methods.
function revealSection() {
  const target = document.getElementById(location.hash.slice(1));
  const panel = target?.closest('details');
  if (panel && !panel.open) {
    panel.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener('hashchange', revealSection);
revealSection();

let collapsed = [];
window.addEventListener('beforeprint', () => {
  collapsed = Array.from(document.querySelectorAll('details:not([open])'));
  collapsed.forEach(panel => panel.open = true);
});
window.addEventListener('afterprint', () => {
  collapsed.forEach(panel => panel.open = false);
});
