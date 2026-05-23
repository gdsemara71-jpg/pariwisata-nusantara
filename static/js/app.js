/* ═══════════════════════════════════════════════════════════
   DINAS PARIWISATA — Main JS
═══════════════════════════════════════════════════════════ */

// ─── HERO SLIDER ────────────────────────────────────────────
(function HeroSlider() {
  const slides  = document.querySelectorAll('.hero-slide');
  const dots    = document.querySelectorAll('.hero-dot');
  if (!slides.length) return;

  let current = 0;
  let timer;

  function go(idx) {
    slides[current].classList.remove('active');
    dots[current]?.classList.remove('active');
    current = (idx + slides.length) % slides.length;
    slides[current].classList.add('active');
    dots[current]?.classList.add('active');
  }

  function next() { go(current + 1); }

  // Expose to global for dot buttons
  window.heroGo = function(idx) {
    clearInterval(timer);
    go(idx);
    timer = setInterval(next, 5000);
  };

  timer = setInterval(next, 5000);

  // Swipe support (mobile)
  let startX = 0;
  const hero = document.querySelector('.hero');
  if (hero) {
    hero.addEventListener('touchstart', e => { startX = e.changedTouches[0].clientX; }, { passive: true });
    hero.addEventListener('touchend', e => {
      const dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 50) { clearInterval(timer); go(current + (dx < 0 ? 1 : -1)); timer = setInterval(next, 5000); }
    }, { passive: true });
  }
})();


// ─── ANNOUNCEMENT TICKER ────────────────────────────────────
(function AnnounceTicker() {
  const track = document.getElementById('announce-track');
  if (!track) return;

  // Duplicate content for seamless loop
  const original = track.innerHTML;
  track.innerHTML = original + original;
})();


// ─── LIGHTBOX ───────────────────────────────────────────────
(function Lightbox() {
  const lb    = document.getElementById('lightbox');
  const img   = document.getElementById('lightbox-img');
  if (!lb) return;

  window.openLightbox = function(src) {
    img.src = src;
    lb.classList.add('open');
    document.body.style.overflow = 'hidden';
  };

  window.closeLightbox = function() {
    lb.classList.remove('open');
    document.body.style.overflow = '';
  };

  lb.addEventListener('click', function(e) {
    if (e.target === lb) closeLightbox();
  });

  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') closeLightbox();
  });
})();


// ─── SCROLL TO TOP ──────────────────────────────────────────
(function ScrollTop() {
  const btn = document.getElementById('scroll-top');
  if (!btn) return;

  window.addEventListener('scroll', () => {
    btn.classList.toggle('visible', window.scrollY > 400);
  });

  btn.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
})();


// ─── NAVBAR SCROLL SHADOW ───────────────────────────────────
(function NavbarScroll() {
  const navbar = document.querySelector('.navbar');
  if (!navbar) return;

  window.addEventListener('scroll', () => {
    navbar.style.boxShadow = window.scrollY > 20
      ? '0 4px 24px rgba(26,58,42,0.12)'
      : '';
  });
})();


// ─── MOBILE NAV ─────────────────────────────────────────────
(function MobileNav() {
  const toggle = document.getElementById('nav-toggle');
  const mobileNav = document.getElementById('mobile-nav');
  const closeBtn  = document.getElementById('mobile-nav-close');
  if (!toggle || !mobileNav) return;

  toggle.addEventListener('click', () => {
    mobileNav.classList.add('open');
    document.body.style.overflow = 'hidden';
  });

  function close() {
    mobileNav.classList.remove('open');
    document.body.style.overflow = '';
  }

  if (closeBtn) closeBtn.addEventListener('click', close);

  mobileNav.querySelectorAll('a').forEach(a => a.addEventListener('click', close));
})();


// ─── FADE-IN ON SCROLL ──────────────────────────────────────
(function FadeIn() {
  const targets = document.querySelectorAll('.dest-card, .event-card, .news-item, .peng-item');
  if (!targets.length || !('IntersectionObserver' in window)) return;

  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'translateY(0)';
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.1 });

  targets.forEach(t => {
    t.style.opacity = '0';
    t.style.transform = 'translateY(20px)';
    t.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    obs.observe(t);
  });
})();


// ─── COUNTER ANIMATION ──────────────────────────────────────
(function CounterAnim() {
  const counters = document.querySelectorAll('[data-count]');
  if (!counters.length || !('IntersectionObserver' in window)) return;

  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (!e.isIntersecting) return;
      const el  = e.target;
      const end = parseInt(el.dataset.count);
      let start = 0;
      const dur = 1500;
      const step = end / (dur / 16);

      const tick = () => {
        start += step;
        el.textContent = Math.min(Math.ceil(start), end) + (el.dataset.suffix || '');
        if (start < end) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      obs.unobserve(el);
    });
  }, { threshold: 0.5 });

  counters.forEach(c => obs.observe(c));
})();


// ─── SEARCH LIVE FILTER ─────────────────────────────────────
(function LiveSearch() {
  const input = document.getElementById('dest-search');
  if (!input) return;

  input.addEventListener('input', function() {
    const q = this.value.toLowerCase();
    document.querySelectorAll('.dest-card').forEach(card => {
      const text = card.textContent.toLowerCase();
      card.style.display = text.includes(q) ? '' : 'none';
    });
  });
})();


// ─── IMAGE LAZY LOAD ────────────────────────────────────────
(function LazyLoad() {
  const imgs = document.querySelectorAll('img[data-src]');
  if (!imgs.length || !('IntersectionObserver' in window)) return;

  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.src = e.target.dataset.src;
        e.target.removeAttribute('data-src');
        obs.unobserve(e.target);
      }
    });
  });

  imgs.forEach(img => obs.observe(img));
})();


// ─── ACTIVE NAV LINK ────────────────────────────────────────
(function ActiveNav() {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-links a').forEach(a => {
    const href = a.getAttribute('href') || '';
    if (href !== '/' && path.startsWith(href)) {
      a.classList.add('active');
    } else if (href === '/' && path === '/') {
      a.classList.add('active');
    }
  });
})();
