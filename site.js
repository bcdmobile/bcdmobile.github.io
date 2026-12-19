'use strict';
/* BCD Mobile – sayfa davranışları: yıldızlar, menü, belirme, kayan kartlar, oyun penceresi */
const VERI = JSON.parse(document.getElementById('veri').textContent);
const T = VERI.t;
const $ = (s, k = document) => k.querySelector(s);
const $$ = (s, k = document) => [...k.querySelectorAll(s)];
const kacis = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const azHareket = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- yıldızlar ---------- */
(() => {
  const k = $('.yildizlar'); if (!k) return;
  const n = innerWidth < 700 ? 130 : 260;
  let h = '';
  for (let i = 0; i < n; i++) {
    const r = Math.random(), b = r < .06 ? 3 : r < .35 ? 2 : 1;
    h += `<i${b === 3 ? ' class="b"' : ''} style="left:${Math.random() * 100}%;top:${Math.random() * 100}%;width:${b}px;height:${b}px;animation-delay:${-Math.random() * 4}s;animation-duration:${3 + Math.random() * 4}s"></i>`;
  }
  k.innerHTML = h;
})();

/* ---------- menü: kaydırınca çizgi, dil seçimi ---------- */
const menu = $('.menu');
const kaydi = () => menu && menu.classList.toggle('kaydi', scrollY > 10);
addEventListener('scroll', kaydi, { passive: true }); kaydi();

$$('.dil').forEach(d => {
  const b = $('button', d);
  b.addEventListener('click', ev => { ev.stopPropagation(); const a = d.classList.toggle('acik'); b.setAttribute('aria-expanded', a); });
  $$('a[data-dil]', d).forEach(a => a.addEventListener('click', () => { try { localStorage.setItem('dil', a.dataset.dil); } catch (e) {} }));
});
document.addEventListener('click', () => $$('.dil.acik').forEach(d => { d.classList.remove('acik'); $('button', d).setAttribute('aria-expanded', false); }));

/* ---------- kaydırdıkça belirme ---------- */
if ('IntersectionObserver' in window && !azHareket) {
  const g = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('gorundu'); g.unobserve(e.target); }
  }), { rootMargin: '0px 0px -8% 0px' });
  $$('.belir').forEach((el, i) => { el.style.transitionDelay = `${(i % 4) * 70}ms`; g.observe(el); });
} else $$('.belir').forEach(el => el.classList.add('gorundu'));

/* ---------- kayan şerit: oklar ---------- */
const serit = $('.serit');
if (serit) {
  const oklar = $$('.oklar button');
  const guncelle = () => {
    oklar[0].disabled = serit.scrollLeft < 8;
    oklar[1].disabled = serit.scrollLeft + serit.clientWidth > serit.scrollWidth - 8;
  };
  oklar.forEach(b => b.addEventListener('click', () => {
    const kart = $('.kart', serit);
    serit.scrollBy({ left: +b.dataset.yon * (kart.offsetWidth + 22), behavior: 'smooth' });
  }));
  serit.addEventListener('scroll', guncelle, { passive: true });
  addEventListener('resize', guncelle); guncelle();
}

/* ---------- kartlarda video önizleme (fareyle üstüne gelince) ---------- */
if (matchMedia('(hover: hover)').matches && !azHareket) {
  $$('.kart').forEach(k => {
    const v = $('video', k); if (!v) return;
    let zaman;
    k.addEventListener('mouseenter', () => {
      zaman = setTimeout(() => {
        if (!v.src) v.src = v.dataset.src;
        v.currentTime = 0;
        v.play().then(() => k.classList.add('oynuyor')).catch(() => {});
      }, 350);
    });
    k.addEventListener('mouseleave', () => { clearTimeout(zaman); k.classList.remove('oynuyor'); v.pause(); });
  });
}

/* ---------- oyun penceresi ---------- */
const perde = $('.perde'), pencere = $('.pencere'), icerik = $('.pencere .kaydir');
let sonOdak = null, acikId = null;

function pencereHtml(o) {
  const rozet = o.play ? `<span class="rozet canli">${kacis(T.canli)}</span>` : `<span class="rozet yakinda">${kacis(T.yakinda)}</span>`;
  const dugme = o.play
    ? `<a class="dugme ana" href="${o.play}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3.8v16.4c0 .8.9 1.3 1.6.9l14-8.2c.7-.4.7-1.4 0-1.8l-14-8.2C5.9 2.5 5 3 5 3.8z" fill="currentColor"/></svg>${kacis(T.indir)}</a>`
    : `<span class="dugme pasif">✨ ${kacis(T.yakinda_uzun)}</span>`;
  const video = o.video ? `<div><h3 class="d-baslik">${kacis(T.video)}</h3>
      <div class="d-video"><video controls playsinline preload="none" poster="${o.poster}" src="${o.video}"></video></div></div>` : '';
  const ekranlar = o.ekranlar.map((s, i) => `<img src="${s}" alt="${kacis(o.ad)} ${i + 1}" loading="lazy" decoding="async">`).join('');
  const oz = o.oz.map(([s, b, m]) => `<div><div class="simge">${s}</div><h4>${kacis(b)}</h4><p>${kacis(m)}</p></div>`).join('');
  return `<div class="d-ust"><div class="zemin"><img src="${o.kapak}" alt=""></div>
    <div class="d-kimlik"><img src="${o.ikon}" alt="">
      <div><h2 id="pencere-baslik">${kacis(o.ad)}</h2><div class="gelistirici">BCD Mobile</div></div>${dugme}</div></div>
    <div class="d-govde">
      <div class="rozetler">${rozet}<span class="rozet">${kacis(T.yas)}: ${kacis(o.yas)}</span><span class="rozet">${kacis(T.ucretsiz)}</span><span class="rozet">${kacis(T.dil_sayisi.replace('{}', o.dil_sayisi))}</span></div>
      <p class="d-aciklama">${kacis(o.giris)}</p>
      ${video}
      <div><h3 class="d-baslik">${kacis(T.ekranlar)}</h3><div class="ekranlar${o.yatay ? ' yatay' : ''}">${ekranlar}</div></div>
      <div><h3 class="d-baslik">${kacis(T.ozellikler)}</h3><div class="ozellikler">${oz}</div></div>
      ${o.gizlilik ? `<div class="d-alt"><a href="${o.gizlilik}">${kacis(T.gizlilik)}</a></div>` : ''}
    </div>`;
}

function ac(id, gecmiseEkle = true) {
  const o = VERI.oyunlar.find(x => x.id === id); if (!o) return;
  if (acikId === id) return;
  sonOdak = document.activeElement;
  acikId = id;
  icerik.innerHTML = pencereHtml(o);
  icerik.scrollTop = 0;
  pencere.style.setProperty('--oyun-renk', o.renk);
  pencere.setAttribute('aria-labelledby', 'pencere-baslik');
  perde.hidden = pencere.hidden = false;
  pencere.setAttribute('aria-hidden', 'false');
  document.body.classList.add('kilit');
  requestAnimationFrame(() => requestAnimationFrame(() => { perde.classList.add('acik'); pencere.classList.add('acik'); }));
  $('.kapat', pencere).focus({ preventScroll: true });
  if (gecmiseEkle) history.pushState({ oyun: id }, '', '#oyun/' + id);
}

function kapat(gecmisten = false) {
  if (!acikId) return;
  acikId = null;
  $$('video', icerik).forEach(v => v.pause());
  perde.classList.remove('acik'); pencere.classList.remove('acik');
  pencere.setAttribute('aria-hidden', 'true');
  document.body.classList.remove('kilit');
  setTimeout(() => { if (!acikId) { perde.hidden = pencere.hidden = true; icerik.innerHTML = ''; } }, 560);
  if (!gecmisten) {
    if (history.state && history.state.oyun) history.back();
    else history.replaceState(null, '', location.pathname + location.search);
  }
  if (sonOdak && sonOdak.focus) sonOdak.focus({ preventScroll: true });
}

document.addEventListener('click', ev => {
  const h = ev.target.closest('[data-oyun]');
  if (h) { ev.preventDefault(); ac(h.dataset.oyun); }
});
$$('.one-cikan').forEach(k => k.addEventListener('keydown', ev => {
  if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); ac(k.dataset.oyun); }
}));
$('.kapat', pencere).addEventListener('click', () => kapat());
perde.addEventListener('click', () => kapat());
document.addEventListener('keydown', ev => {
  if (!acikId) return;
  if (ev.key === 'Escape') kapat();
  if (ev.key === 'Tab') {                                     // odak pencerenin içinde kalsın
    const o = $$('a[href], button, video[controls], [tabindex]:not([tabindex="-1"])', pencere);
    const ilk = o[0], son = o[o.length - 1];
    if (ev.shiftKey && document.activeElement === ilk) { ev.preventDefault(); son.focus(); }
    else if (!ev.shiftKey && document.activeElement === son) { ev.preventDefault(); ilk.focus(); }
  }
});
addEventListener('popstate', () => {
  const m = location.hash.match(/^#oyun\/(.+)$/);
  if (m) ac(m[1], false); else kapat(true);
});
const ilkHash = location.hash.match(/^#oyun\/(.+)$/);
if (ilkHash) ac(ilkHash[1], false);
