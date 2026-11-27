document.querySelectorAll('[data-slider]').forEach(function (slider) {
  var slides = Array.from(slider.querySelectorAll('.slide'));
  var dots = Array.from(slider.querySelectorAll('[data-slider-dot]'));
  var previous = slider.querySelector('[data-slider-prev]');
  var next = slider.querySelector('[data-slider-next]');
  var index = 0;
  var timer = null;

  function show(position) {
    slides[index].classList.remove('is-active');
    dots[index].classList.remove('is-active');
    index = (position + slides.length) % slides.length;
    slides[index].classList.add('is-active');
    dots[index].classList.add('is-active');
  }

  function start() {
    timer = window.setInterval(function () {
      show(index + 1);
    }, 3000);
  }

  function stop() {
    window.clearInterval(timer);
  }

  function step(position) {
    stop();
    show(position);
    start();
  }

  if (previous) {
    previous.addEventListener('click', function () {
      step(index - 1);
    });
  }

  if (next) {
    next.addEventListener('click', function () {
      step(index + 1);
    });
  }

  dots.forEach(function (dot, dotIndex) {
    dot.addEventListener('click', function () {
      step(dotIndex);
    });
  });

  if (slides.length > 1) {
    start();
  }
});

document.querySelectorAll('[data-toast]').forEach(function (toast) {
  var hide = function () {
    toast.remove();
  };
  window.setTimeout(hide, 5000);
  var close = toast.querySelector('[data-toast-close]');
  if (close) {
    close.addEventListener('click', hide);
  }
});

document.querySelectorAll('input[placeholder="ДД.ММ.ГГГГ"]').forEach(function (input) {
  input.addEventListener('input', function () {
    var digits = input.value.replace(/\D/g, '').slice(0, 8);
    var parts = [digits.slice(0, 2), digits.slice(2, 4), digits.slice(4, 8)].filter(Boolean);
    input.value = parts.join('.');
  });
});

var dialog = document.querySelector('[data-confirm-dialog]');
var pendingForm = null;

if (dialog) {
  document.querySelectorAll('[data-status-form]').forEach(function (form) {
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      pendingForm = form;
      var select = form.querySelector('[name="status"]');
      var label = select.options[select.selectedIndex].text;
      var number = form.querySelector('[name="application_id"]').value;
      dialog.querySelector('[data-confirm-text]').textContent = 'Заявка №' + number + ' получит статус «' + label + '».';
      if (typeof dialog.showModal === 'function') {
        dialog.showModal();
      } else {
        if (window.confirm(dialog.querySelector('[data-confirm-text]').textContent)) {
          form.submit();
        }
      }
    });
  });

  dialog.querySelector('[data-confirm-cancel]').addEventListener('click', function () {
    pendingForm = null;
    dialog.close();
  });

  dialog.querySelector('[data-confirm-ok]').addEventListener('click', function () {
    if (pendingForm) {
      var form = pendingForm;
      pendingForm = null;
      dialog.close();
      form.submit();
    }
  });
}
