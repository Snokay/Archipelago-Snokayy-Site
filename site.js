// Langue FR / EN (mémorisée)
const langBtn = document.getElementById('lang');
function setLang(l) {
  document.documentElement.lang = l;
  document.querySelectorAll('[data-' + l + ']').forEach(e => e.innerHTML = e.dataset[l]);
  langBtn.textContent = l === 'fr' ? 'EN' : 'FR';
  localStorage.setItem('lang', l);
}
langBtn.onclick = () => setLang(document.documentElement.lang === 'fr' ? 'en' : 'fr');
// Anglais par défaut ; français si le navigateur est en français (ou si le visiteur l'a choisi)
const browserFr = (navigator.languages || [navigator.language]).some(l => /^fr\b/i.test(l || ''));
setLang(localStorage.getItem('lang') || (browserFr ? 'fr' : 'en'));

// Filtres (page Tous les projets) : un groupe sans carte visible est masqué
document.querySelectorAll('.filters button').forEach(b => b.onclick = () => {
  document.querySelectorAll('.filters button').forEach(x => x.classList.toggle('on', x === b));
  document.querySelectorAll('.card').forEach(c => c.hidden = b.dataset.filter !== 'all' && c.dataset.kind !== b.dataset.filter);
  document.querySelectorAll('.group').forEach(g => g.hidden = !g.querySelector('.card:not([hidden])'));
});

// Carrousel de l'accueil : fondu enchaîné + léger zoom, points cliquables, pause quand l'onglet est caché
const slides = [...document.querySelectorAll('.slides img')];
const dots = [...document.querySelectorAll('.dots button')];
const now = document.querySelector('.slide-ui .now');
let cur = 0, timer;
function go(i) {
  slides[cur].classList.remove('on'); dots[cur].classList.remove('on');
  cur = (i + slides.length) % slides.length;
  slides[cur].classList.add('on'); dots[cur].classList.add('on');
  now.textContent = slides[cur].dataset.title;
  now.style.setProperty('--c', slides[cur].dataset.c);
}
function start() { clearInterval(timer); timer = setInterval(() => go(cur + 1), 6000); }
if (slides.length) {
  go(0); start();
  dots.forEach((d, i) => d.onclick = () => { go(i); start(); });
  document.addEventListener('visibilitychange', () => document.hidden ? clearInterval(timer) : start());
}

// Apparition au défilement, barre du haut floutée
const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && (e.target.classList.add('in'), io.unobserve(e.target))), { threshold: .12 });
document.querySelectorAll('.card, .steps li, .cta, .box').forEach(e => { e.classList.add('reveal'); io.observe(e); });
const topBar = document.querySelector('.top');
const onScroll = () => topBar.classList.toggle('scrolled', scrollY > 10 || document.body.classList.contains('all'));
document.addEventListener('scroll', onScroll, { passive: true }); onScroll();
document.addEventListener('click', e => document.querySelectorAll('details.dl[open]').forEach(d => { if (!d.contains(e.target)) d.open = false; }));
