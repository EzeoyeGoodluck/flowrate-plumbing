// Before/after comparison sliders: the range input sets --pos, which clips the "before" photo.
document.querySelectorAll('.ba-slider').forEach(function (el) {
  var range = el.querySelector('input[type=range]');
  function set() { el.style.setProperty('--pos', range.value + '%'); }
  range.addEventListener('input', set);
  set();
});
