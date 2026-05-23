/* ═══════════════════════════════════════════════════════════
   ADMIN PANEL JS
═══════════════════════════════════════════════════════════ */

// ─── IMAGE PREVIEW ──────────────────────────────────────────
function previewImage(inputId, previewId) {
  const input   = document.getElementById(inputId);
  const preview = document.getElementById(previewId);
  if (!input || !preview) return;

  input.addEventListener('input', function() {
    const url = this.value.trim();
    if (url) {
      preview.src = url;
      preview.classList.add('show');
      preview.onerror = () => preview.classList.remove('show');
    } else {
      preview.classList.remove('show');
    }
  });

  // Trigger on load if value already set
  if (input.value) {
    preview.src = input.value;
    preview.classList.add('show');
  }
}

// ─── CONFIRM DELETE ─────────────────────────────────────────
document.querySelectorAll('[data-confirm]').forEach(btn => {
  btn.addEventListener('click', function(e) {
    const msg = this.dataset.confirm || 'Yakin hapus data ini?';
    if (!confirm(msg)) e.preventDefault();
  });
});

// ─── AUTO-DISMISS FLASH ─────────────────────────────────────
document.querySelectorAll('.flash').forEach(el => {
  setTimeout(() => {
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    el.style.opacity = '0';
    el.style.transform = 'translateX(20px)';
    setTimeout(() => el.remove(), 500);
  }, 4000);
});

// ─── MOBILE SIDEBAR TOGGLE ──────────────────────────────────
(function MobileSidebar() {
  const toggle  = document.getElementById('sidebar-toggle');
  const sidebar = document.querySelector('.admin-sidebar');
  if (!toggle || !sidebar) return;

  toggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });

  // Close on outside click
  document.addEventListener('click', e => {
    if (!sidebar.contains(e.target) && !toggle.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
})();

// ─── TABLE SEARCH ───────────────────────────────────────────
(function TableSearch() {
  const input = document.getElementById('table-search');
  if (!input) return;

  input.addEventListener('input', function() {
    const q = this.value.toLowerCase();
    document.querySelectorAll('.admin-table tbody tr').forEach(row => {
      row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  });
})();

// ─── INIT ───────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Image previews
  previewImage('img_url', 'img-preview');

  // Mark active sidebar link
  const path = window.location.pathname;
  document.querySelectorAll('.admin-nav a').forEach(a => {
    const href = a.getAttribute('href') || '';
    if (path === href || (href !== '/admin' && href !== '/admin/dashboard' && path.startsWith(href))) {
      a.classList.add('active');
    }
  });
});
