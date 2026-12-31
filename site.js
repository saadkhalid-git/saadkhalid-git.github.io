document.getElementById('year').textContent = new Date().getFullYear();

// Theme toggle
document.getElementById('themeToggle')?.addEventListener('click', () => {
  const root = document.documentElement;
  const isDark = root.classList.toggle('dark');
  try { localStorage.setItem('theme', isDark ? 'dark' : 'light'); } catch (e) {}
  document.querySelector('meta[name="theme-color"]').setAttribute('content', isDark ? '#0B1020' : '#F5F3EE');
});

// Follow system if no explicit choice
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
  try {
    if (!localStorage.getItem('theme')) {
      document.documentElement.classList.toggle('dark', e.matches);
    }
  } catch (err) {}
});

// Mobile nav
const navToggle = document.getElementById('navToggle');
const mobileMenu = document.getElementById('mobileMenu');
navToggle?.addEventListener('click', () => {
  const open = !mobileMenu.classList.toggle('hidden');
  navToggle.setAttribute('aria-expanded', open);
});
mobileMenu?.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
  mobileMenu.classList.add('hidden');
  navToggle.setAttribute('aria-expanded', 'false');
}));

// Copy email, falling back to the mail app if the clipboard is blocked
document.getElementById('copyEmail')?.addEventListener('click', async (e) => {
  const btn = e.currentTarget, label = btn.querySelector('span');
  try {
    await navigator.clipboard.writeText(btn.dataset.email);
    label.textContent = 'Copied';
    setTimeout(() => { label.textContent = 'Copy'; }, 2000);
  } catch (err) {
    location.href = 'mailto:' + btn.dataset.email;
  }
});

// Reveal on scroll
const io = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('visible');
      io.unobserve(e.target);
    }
  });
}, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
document.querySelectorAll('.reveal').forEach(el => io.observe(el));
