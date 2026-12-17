(function () {
  function close(m) {
    var v = m.querySelector('video'); if (v) v.pause();
    m.style.display = 'none'; document.body.style.overflow = '';
    if (m._opener) m._opener.focus();
  }
  document.querySelectorAll('[data-video-open]').forEach(function (b) {
    b.addEventListener('click', function () {
      var m = document.getElementById(b.getAttribute('data-video-open')); if (!m) return;
      m._opener = b; m.style.display = 'flex'; document.body.style.overflow = 'hidden';
      var v = m.querySelector('video'); v.currentTime = 0; var p = v.play(); if (p && p.catch) p.catch(function () {});
      m.querySelector('[data-video-close]').focus();
    });
  });
  document.querySelectorAll('.video-modal').forEach(function (m) {
    m.addEventListener('click', function (e) { if (e.target === m || e.target.closest('[data-video-close]')) close(m); });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') document.querySelectorAll('.video-modal').forEach(function (m) { if (m.style.display === 'flex') close(m); });
  });
})();
