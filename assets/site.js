/* SDE Sheets — small shared behaviours. Everything works without it. */
(function () {
  var root = document.documentElement;

  // Theme: remember the reader's choice; default follows the OS.
  try {
    var saved = localStorage.getItem('sde-theme');
    if (saved === 'light' || saved === 'dark') root.setAttribute('data-theme', saved);
  } catch (e) {}
  function currentTheme() {
    var t = root.getAttribute('data-theme');
    if (t) return t;
    return window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  document.querySelectorAll('.theme').forEach(function (btn) {
    var paint = function () { btn.textContent = currentTheme() === 'dark' ? '☀ Light' : '☾ Dark'; };
    paint();
    btn.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('sde-theme', next); } catch (e) {}
      paint();
    });
  });

  // Contents rail: highlight the chapter being read.
  var links = Array.prototype.slice.call(document.querySelectorAll('nav.toc a[href^="#"]'));
  if (links.length && 'IntersectionObserver' in window) {
    var byId = {};
    links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && byId[en.target.id]) {
          links.forEach(function (a) { a.classList.remove('active'); });
          byId[en.target.id].classList.add('active');
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    Object.keys(byId).forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
  }

  // Collapse / expand every video timeline.
  var t = document.getElementById('vtoggle');
  if (t) t.addEventListener('click', function () {
    var all = document.querySelectorAll('.vdet'), anyOpen = false;
    all.forEach(function (d) { if (d.open) anyOpen = true; });
    all.forEach(function (d) { d.open = !anyOpen; });
    t.textContent = anyOpen ? 'Expand all' : 'Collapse all';
  });

  // Copy buttons inside .term .code blocks.
  document.querySelectorAll('.copy').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var code = btn.parentElement.querySelector('code');
      var done = function () { btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = 'Copy'; }, 1400); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(code.innerText).then(done, function () {});
    });
  });

  // Checklist: remember ticks in this browser.
  document.querySelectorAll('ul.checks input[data-key]').forEach(function (cb) {
    var k = 'sde-check:' + cb.getAttribute('data-key');
    try { cb.checked = localStorage.getItem(k) === '1'; } catch (e) {}
    cb.addEventListener('change', function () { try { localStorage.setItem(k, cb.checked ? '1' : '0'); } catch (e) {} });
  });
})();
