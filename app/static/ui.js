// Company A — Management Proposal Ecosystem: UI enhancements
// GSAP-powered micro-interactions: stat counters, modal animations, skeleton loader.

(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ── Stat count-up (uses data-count attribute) ──────────
  function animateStats() {
    if (reduce || !window.gsap) return;
    document.querySelectorAll('[data-count]').forEach(function (el) {
      var target = parseInt(el.getAttribute('data-count'), 10);
      if (isNaN(target) || target === 0) { el.textContent = '0'; return; }
      var obj = { val: 0 };
      el.textContent = '0';
      gsap.to(obj, {
        val: target,
        duration: 0.8,
        ease: 'power2.out',
        onUpdate: function () { el.textContent = Math.round(obj.val); }
      });
    });
  }

  // ── Modal enter / exit animation ───────────────────────
  function animateModal(modalEl, open) {
    if (!window.gsap) return;
    if (open) {
      modalEl.classList.add('open');
      if (!reduce) {
        gsap.fromTo(modalEl.querySelector('.modal') || modalEl,
          { scale: 0.96, opacity: 0 },
          { scale: 1, opacity: 1, duration: 0.18, ease: 'power2.out' });
      }
    } else {
      if (!reduce) {
        gsap.to(modalEl.querySelector('.modal') || modalEl,
          { scale: 0.96, opacity: 0, duration: 0.12, ease: 'power2.in',
            onComplete: function () { modalEl.classList.remove('open'); } });
      } else {
        modalEl.classList.remove('open');
      }
    }
  }

  // ── Expose modal helpers globally (used by existing confirm logic) ──
  window._uiAnimateModal = animateModal;

  // ── Skeleton loader for form submissions ───────────────
  window.showSkeletonOverlay = function () {
    if (reduce) return;
    var overlay = document.createElement('div');
    overlay.className = 'skeleton-overlay';
    overlay.innerHTML = '<div class="skeleton-card"><div class="skeleton skeleton-line skeleton-line--lg"></div><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-line skeleton-line--sm"></div></div>';
    document.body.appendChild(overlay);
  };

  // ── Icon re-scan after dynamic content ─────────────────
  window._uiScanIcons = function () {
    if (window.lucide && lucide.createIcons) { lucide.createIcons(); }
  };

  // ── Skeleton overlay on form submit ───────────────
  document.addEventListener("submit", function (e) {
    var f = e.target;
    if (f.matches && f.matches('form[data-skeleton]') && !f.dataset.confirmed) {
      // Only for forms that are not intercepted by the confirm modal
      if (f.matches('form[data-confirm]')) { return; }
      window.showSkeletonOverlay && window.showSkeletonOverlay();
    }
  });

  // ── Run on DOM ready ───────────────────────────────────
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', animateStats);
  } else {
    animateStats();
  }
})();

// ── UI-12: accessibility — nav aria-current, modal Esc, focus management ──
(function () {
  // Mark the active nav link (works without touching Python render context)
  function markCurrentNav() {
    var path = location.pathname;
    document.querySelectorAll('.nav-link').forEach(function (a) {
      var href = a.getAttribute('href') || '';
      // exact match, or prefix match for sub-pages (e.g. /admin/categories under /admin)
      if (href === path) { a.setAttribute('aria-current', 'page'); }
    });
  }

  // Esc closes the confirm modal; restore focus on close
  var _lastFocus = null;
  function wireModalA11y() {
    var modal = document.getElementById('confirmModal');
    if (!modal) return;
    var dialog = modal.querySelector('.modal');
    if (dialog && !dialog.hasAttribute('role')) {
      dialog.setAttribute('role', 'dialog');
      dialog.setAttribute('aria-modal', 'true');
      dialog.setAttribute('aria-labelledby', 'confirmTitle');
    }
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && modal.classList.contains('open')) {
        if (window.closeConfirm) { window.closeConfirm(); }
        if (_lastFocus && _lastFocus.focus) { _lastFocus.focus(); }
      }
    });
    // Focus the confirm button when opened — via MutationObserver on class
    var obs = new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        if (m.type === 'attributes' && m.attributeName === 'class') {
          var open = modal.classList.contains('open');
          if (open) {
            _lastFocus = document.activeElement;
            var okBtn = modal.querySelector('#confirmOk');
            if (okBtn) { setTimeout(function () { okBtn.focus(); }, 30); }
          }
        }
      });
    });
    obs.observe(modal, { attributes: true });
  }

  function init() {
    markCurrentNav();
    wireModalA11y();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

// ── UI-12b: stepper aria-current (JS, since class is Jinja-conditional) ──
(function () {
  function markCurrentStep() {
    document.querySelectorAll('.stepper-step--current').forEach(function (el) {
      el.setAttribute('aria-current', 'step');
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', markCurrentStep);
  } else {
    markCurrentStep();
  }
})();
