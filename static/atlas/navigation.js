(() => {
  const menu = document.querySelector('#destinations');
  const toggle = document.querySelector('.mast .toggle');
  function expand(open) {
    menu.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', open);
  }
  toggle.onclick = () => expand(!menu.classList.contains('open'));
  document.addEventListener('click', event => {
    if (!event.target.closest('.mast')) expand(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.classList.contains('open')) {
      expand(false);
      toggle.focus();
    }
  });
})();
