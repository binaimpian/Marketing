/* =====================================================================
   BIE DIGITAL SHOWROOM — LOGIK LAMAN (app.js)
   Team marketing TIDAK perlu edit fail ini. Semua kandungan ada dalam
   config.js. Fail ini membina laman berdasarkan config tersebut.
   Tiada pangkalan data, tiada login, tiada API berbayar.
   ===================================================================== */
(function () {
  'use strict';

  var C = window.BIE_CONFIG;
  if (!C) { document.body.innerHTML = '<p style="padding:24px">Fail config.js tidak dijumpai.</p>'; return; }

  /* ------------------------------------------------------------------
     Utiliti
     ------------------------------------------------------------------ */
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  var PH = /\[\[KEMASKINI:\s*([\s\S]*?)\]\]/g;
  // Teks + label kuning untuk ruang yang perlu dikemaskini
  function rich(s) { return esc(s).replace(PH, '<span class="ph" title="Perlu dikemaskini oleh team BIE">Untuk dikemaskini: $1</span>'); }
  function plain(s) { return String(s || '').replace(PH, '').replace(/\s{2,}/g, ' ').trim(); }
  var nf = new Intl.NumberFormat('en-MY', { maximumFractionDigits: 0 });
  function num(n) { return nf.format(n); }
  function rm(n) { return 'RM ' + nf.format(Math.round(n)); }
  function digits(s) { return String(s || '').replace(/\D/g, ''); }
  function validUrl(u) { return /^https?:\/\/[^\s]+\.[^\s]+/i.test(String(u || '').trim()); }
  function scrollToId(id) {
    var el = document.getElementById(id);
    if (!el) return;
    closeMenu();
    el.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  }
  function toast(msg) {
    var t = document.createElement('div');
    t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 2600);
  }
  function copyText(text, okMsg) {
    var done = function () { toast(okMsg || 'Disalin'); };
    try {
      navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text) ? done() : toast('Tidak dapat menyalin. Sila salin secara manual.'); });
    } catch (e) { fallbackCopy(text) ? done() : toast('Tidak dapat menyalin. Sila salin secara manual.'); }
  }
  function fallbackCopy(text) {
    try {
      var ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy'); ta.remove(); return ok;
    } catch (e) { return false; }
  }

  /* Warna jenama dari config */
  var COL = Object.assign({ primary: '#203a68', secondary: '#c1925a', accent: '#f4e5a8', background: '#fbf9f5' }, (C.brand || {}).colors);
  (function applyColors() {
    var r = document.documentElement.style;
    r.setProperty('--navy', COL.primary);
    r.setProperty('--gold', COL.secondary);
    r.setProperty('--cream', COL.accent);
    r.setProperty('--bg', COL.background);
  })();

  /* ------------------------------------------------------------------
     WhatsApp
     ------------------------------------------------------------------ */
  var WA_NUM = digits((C.contact || {}).whatsappNumber);
  function waLink(msg) {
    if (!WA_NUM) return '';
    return 'https://wa.me/' + WA_NUM + '?text=' + encodeURIComponent(msg || C.contact.defaultWhatsappMessage || '');
  }
  // Butang/pautan WhatsApp standard. source = untuk tracking.
  function waAnchor(msg, label, source, cls, iconOnly) {
    var href = waLink(msg);
    var aria = iconOnly ? ' aria-label="' + esc(label) + '"' : '';
    if (!href) {
      return '<span class="btn ' + (cls || 'btn-wa') + '" aria-disabled="true" title="Nombor WhatsApp belum ditetapkan dalam config.js"' + aria + '>' + ICON.wa + (iconOnly ? '' : '<span>' + esc(label) + '</span>') + '</span>';
    }
    return '<a class="btn ' + (cls || 'btn-wa') + '" href="' + esc(href) + '" target="_blank" rel="noopener" data-wa="' + esc(source) + '"' + aria + '>' + ICON.wa + (iconOnly ? '' : '<span>' + esc(label) + '</span>') + '</a>';
  }

  /* ------------------------------------------------------------------
     TRACKING (sedia untuk Meta Pixel & GA4 — tidak aktif secara lalai)
     Event: catalogue_view, house_view, budget_planner_complete,
            readiness_test_complete, consultation_form_complete,
            whatsapp_click, social_click
     ------------------------------------------------------------------ */
  var A = C.analytics || {};
  var CONSENT_KEY = 'bie_analytics_consent';
  var Track = {
    log: [],
    consent: null,
    ready: false,
    event: function (name, params) {
      params = params || {};
      var entry = { event: name, params: params, at: new Date().toISOString() };
      this.log.push(entry);
      window.BIE_EVENTS = this.log; // boleh disemak dalam console
      if (A.debug) { try { console.info('[BIE track]', name, params); } catch (e) {} }
      if (!this.ready) return;
      try { if (window.fbq) window.fbq('trackCustom', name, params); } catch (e) {}
      try { if (window.gtag) window.gtag('event', name, params); } catch (e) {}
      // Lead standard event untuk Meta bila pengguna menghubungi melalui WhatsApp/borang
      try { if (window.fbq && (name === 'consultation_form_complete' || name === 'whatsapp_click')) window.fbq('track', 'Contact'); } catch (e) {}
    },
    load: function () {
      if (this.ready) return;
      this.ready = true;
      if (A.metaPixelId) {
        /* Kod asas Meta Pixel (rasmi) */
        !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s); }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
        window.fbq('init', A.metaPixelId);
        window.fbq('track', 'PageView');
      }
      if (A.ga4MeasurementId) {
        var s = document.createElement('script'); s.async = true;
        s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(A.ga4MeasurementId);
        document.head.appendChild(s);
        window.dataLayer = window.dataLayer || [];
        window.gtag = function () { window.dataLayer.push(arguments); };
        window.gtag('js', new Date());
        window.gtag('config', A.ga4MeasurementId);
      }
    },
    init: function () {
      if (!A.enabled || (!A.metaPixelId && !A.ga4MeasurementId)) return;
      var saved = null;
      try { saved = localStorage.getItem(CONSENT_KEY); } catch (e) {}
      if (saved === 'yes') { this.load(); return; }
      if (saved === 'no') return;
      var bar = document.createElement('div');
      bar.className = 'consent-bar';
      bar.setAttribute('role', 'dialog'); bar.setAttribute('aria-label', 'Persetujuan analitik');
      bar.innerHTML = '<div class="in"><p>Kami ingin menggunakan kuki analitik (Meta Pixel / Google Analytics) untuk memahami cara laman ini digunakan dan menambah baik pengalaman anda.' +
        (validUrl(A.privacyUrl) ? ' <a href="' + esc(A.privacyUrl) + '" target="_blank" rel="noopener">Notis privasi</a>' : '') + '</p>' +
        '<div class="row"><button class="btn btn-primary btn-sm" data-c="yes">Setuju</button><button class="btn btn-ghost btn-sm" data-c="no">Tidak, terima kasih</button></div></div>';
      document.body.appendChild(bar);
      var self = this;
      bar.addEventListener('click', function (e) {
        var b = e.target.closest('[data-c]'); if (!b) return;
        try { localStorage.setItem(CONSENT_KEY, b.dataset.c); } catch (er) {}
        if (b.dataset.c === 'yes') self.load();
        bar.remove();
      });
    }
  };
  window.BIE_TRACK = Track;

  /* ------------------------------------------------------------------
     IKON (SVG garis)
     ------------------------------------------------------------------ */
  function ic(p, extra) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"' + (extra || '') + '>' + p + '</svg>'; }
  var ICON = {
    home: ic('<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-5.5h4V20"/>'),
    calc: ic('<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01M8.5 15h.01M12 15h.01M15.5 15v3M8.5 18h.01M12 18h.01"/>'),
    check: ic('<path d="M9 5H6.5A1.5 1.5 0 0 0 5 6.5v13A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5v-13A1.5 1.5 0 0 0 17.5 5H15"/><rect x="9" y="3" width="6" height="4" rx="1"/><path d="m8.5 13.5 2.2 2.2 4.8-4.8"/>'),
    photo: ic('<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="m3 16 5-5 4 4 3-3 6 6"/><circle cx="16" cy="9" r="1.4"/>'),
    steps: ic('<circle cx="6" cy="6" r="2"/><circle cx="18" cy="12" r="2"/><circle cx="6" cy="18" r="2"/><path d="M8 6h6a4 4 0 0 1 4 4M16 12H10a4 4 0 0 0-4 4"/>'),
    cal: ic('<rect x="3.5" y="5" width="17" height="15.5" rx="1.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="m9.5 15 1.8 1.8 3.5-3.5"/>'),
    arrow: ic('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    left: ic('<path d="M15 5l-7 7 7 7"/>'),
    right: ic('<path d="M9 5l7 7-7 7"/>'),
    close: ic('<path d="M6 6l12 12M18 6 6 18"/>'),
    size: ic('<path d="M4 9V4h5M20 15v5h-5M4 4l6 6M20 20l-6-6"/>'),
    bed: ic('<path d="M3 18V7M3 14h18v4M21 14v-2.5A2.5 2.5 0 0 0 18.5 9H11v5"/><circle cx="7" cy="11" r="1.8"/>'),
    bath: ic('<path d="M4 12h16v2.5a4.5 4.5 0 0 1-4.5 4.5h-7A4.5 4.5 0 0 1 4 14.5V12z"/><path d="M6 12V6a2 2 0 0 1 3.7-1"/><path d="M7 19l-1 2M17 19l1 2"/>'),
    pin: ic('<path d="M12 21s-6.5-5.6-6.5-11A6.5 6.5 0 0 1 18.5 10c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>'),
    info: ic('<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>'),
    shield: ic('<path d="M12 3 5 6v5.5c0 4.3 3 7.8 7 9.5 4-1.7 7-5.2 7-9.5V6z"/><path d="m9 12 2 2 4-4"/>'),
    clock: ic('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    mail: ic('<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="m3.5 6 8.5 7 8.5-7"/>'),
    doc: ic('<path d="M14 3H7a1.5 1.5 0 0 0-1.5 1.5v15A1.5 1.5 0 0 0 7 21h10a1.5 1.5 0 0 0 1.5-1.5V7.5z"/><path d="M14 3v4.5h4.5M9 12h6M9 16h6"/>'),
    play: ic('<circle cx="12" cy="12" r="9"/><path d="m10 8.5 5.5 3.5-5.5 3.5z"/>'),
    wa: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.6a9.3 9.3 0 0 0-8 14l-1.3 4.8 4.9-1.3A9.3 9.3 0 1 0 12 2.6z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M8.6 7.6c.2-.4.4-.5.7-.5h.6c.2 0 .4 0 .6.5l.8 1.9c.1.2 0 .5-.1.7l-.6.7c-.1.2-.2.4 0 .6.7 1.1 1.6 2 2.7 2.7.2.1.5.1.6-.1l.7-.8c.2-.2.4-.2.6-.1l1.9.9c.3.1.4.3.4.5 0 .5-.1 1.1-.5 1.4-.6.5-1.5.8-2.5.5-2.6-.8-4.7-2.9-5.6-5.5-.3-.9-.1-1.8.3-2.4z" fill="currentColor"/></svg>',
    instagram: ic('<rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/>'),
    facebook: ic('<path d="M14 21v-7.5h2.6l.4-3H14V8.7c0-.9.3-1.5 1.6-1.5H17V4.5a19 19 0 0 0-2.3-.1c-2.3 0-3.8 1.4-3.8 3.9v2.2H8.5v3H11V21"/>'),
    tiktok: ic('<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.2 4.3 5 4.5"/>'),
    youtube: ic('<rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="m10 9 5 3-5 3z" fill="currentColor"/>'),
    threads: ic('<path d="M16.5 11.2c-.6-2.4-2.3-3.5-4.4-3.5-2.6 0-4.1 2-4.1 4.3s1.4 4.2 3.9 4.2c2 0 3.6-1.2 3.6-3.1 0-2.4-2.6-2.9-4.6-2.3"/><path d="M19.5 8.5C18.3 5.4 15.6 3.5 12 3.5c-5 0-8 3.6-8 8.5s3 8.5 8 8.5c3.4 0 6-1.6 7-4.3"/>'),
    globe: ic('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.7 5.6 3.7 9S14.5 18.4 12 21c-2.5-2.6-3.7-5.6-3.7-9S9.5 5.6 12 3z"/>')
  };

  /* ------------------------------------------------------------------
     ILUSTRASI SVG (dipakai bila foto sebenar belum dimasukkan)
     ------------------------------------------------------------------ */
  var artN = 0;
  var FONT = "font-family=\"Plus Jakarta Sans, Arial, sans-serif\"";

  function roofSVG(type, x, w, top, navy, gold, wall) {
    var s = '';
    if (type === 'hip') {
      s += '<polygon points="' + (x - 24) + ',' + (top + 3) + ' ' + (x + 74) + ',' + (top - 64) + ' ' + (x + w - 74) + ',' + (top - 64) + ' ' + (x + w + 24) + ',' + (top + 3) + '" fill="' + navy + '"/>';
      s += '<polygon points="' + (x + 74) + ',' + (top - 64) + ' ' + (x + w - 74) + ',' + (top - 64) + ' ' + (x + w - 80) + ',' + (top - 58) + ' ' + (x + 80) + ',' + (top - 58) + '" fill="#fff" opacity=".18"/>';
      s += '<rect x="' + (x - 24) + '" y="' + (top + 3) + '" width="' + (w + 48) + '" height="4" fill="' + gold + '"/>';
    } else if (type === 'gable') {
      var peak = top - Math.round(w * 0.34), cx = x + w / 2;
      s += '<polygon points="' + (x - 30) + ',' + (top + 6) + ' ' + cx + ',' + peak + ' ' + (x + w + 30) + ',' + (top + 6) + '" fill="' + navy + '"/>';
      s += '<polygon points="' + (x + 40) + ',' + (top + 1) + ' ' + cx + ',' + (peak + 34) + ' ' + (x + w - 40) + ',' + (top + 1) + '" fill="' + wall + '"/>';
      for (var i = -3; i <= 3; i++) {
        var gx = cx + i * 18, gh = Math.max(0, (top - (peak + 46)) - Math.abs(i) * 16);
        if (gh > 6) s += '<rect x="' + (gx - 2) + '" y="' + (top - 6 - gh) + '" width="4" height="' + gh + '" fill="' + gold + '" opacity=".85"/>';
      }
      s += '<rect x="' + (x - 30) + '" y="' + (top + 4) + '" width="' + (w + 60) + '" height="5" fill="' + gold + '"/>';
    } else if (type === 'skillion') {
      var rise = Math.round(w * 0.13);
      s += '<polygon points="' + x + ',' + (top + 2) + ' ' + (x + w) + ',' + (top + 2 - rise) + ' ' + (x + w) + ',' + (top + 4) + ' ' + x + ',' + (top + 4) + '" fill="' + wall + '"/>';
      s += '<polygon points="' + (x - 26) + ',' + (top + 4) + ' ' + (x + w + 26) + ',' + (top - rise - 3) + ' ' + (x + w + 26) + ',' + (top - rise + 10) + ' ' + (x - 26) + ',' + (top + 17) + '" fill="' + navy + '"/>';
      s += '<polygon points="' + (x - 26) + ',' + (top + 17) + ' ' + (x + w + 26) + ',' + (top - rise + 10) + ' ' + (x + w + 26) + ',' + (top - rise + 13) + ' ' + (x - 26) + ',' + (top + 20) + '" fill="' + gold + '"/>';
    } else { // flat
      s += '<rect x="' + (x - 18) + '" y="' + (top - 13) + '" width="' + (w + 36) + '" height="14" fill="' + navy + '"/>';
      s += '<rect x="' + (x - 18) + '" y="' + (top + 1) + '" width="' + (w + 36) + '" height="3" fill="' + gold + '"/>';
    }
    return s;
  }
  function glassSVG(x, y, w, h, fill, navy) {
    var s = '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="' + fill + '"/>';
    var n = Math.max(1, Math.round(w / 46));
    for (var i = 1; i < n; i++) s += '<rect x="' + (x + (w / n) * i - 1) + '" y="' + y + '" width="2" height="' + h + '" fill="' + navy + '" opacity=".75"/>';
    s += '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="none" stroke="' + navy + '" stroke-width="3"/>';
    s += '<polygon points="' + (x + 6) + ',' + (y + h - 8) + ' ' + (x + w * 0.35) + ',' + (y + 6) + ' ' + (x + w * 0.45) + ',' + (y + 6) + ' ' + (x + 16) + ',' + (y + h - 8) + '" fill="#fff" opacity=".22"/>';
    return s;
  }
  function slatsSVG(x, y, w, h, gold) {
    var s = '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="#8a6338"/>';
    for (var i = 4; i < w; i += 9) s += '<rect x="' + (x + i) + '" y="' + y + '" width="4" height="' + h + '" fill="' + gold + '"/>';
    return s;
  }
  function treeSVG(cx, base, r, dusk) {
    var g1 = dusk ? '#3e5a45' : '#7f9a6c', g2 = dusk ? '#2f4838' : '#6a875a', g3 = dusk ? '#4f6c52' : '#98b083';
    return '<rect x="' + (cx - 4) + '" y="' + (base - r * 1.3) + '" width="8" height="' + (r * 1.3) + '" fill="#6b5640"/>' +
      '<circle cx="' + (cx - r * .45) + '" cy="' + (base - r * 1.45) + '" r="' + (r * .72) + '" fill="' + g2 + '"/>' +
      '<circle cx="' + (cx + r * .45) + '" cy="' + (base - r * 1.5) + '" r="' + (r * .7) + '" fill="' + g1 + '"/>' +
      '<circle cx="' + cx + '" cy="' + (base - r * 2.05) + '" r="' + (r * .78) + '" fill="' + g3 + '"/>';
  }
  function sceneOpen(uid, dusk, label) {
    var skyTop = dusk ? '#2b4570' : '#d7e2ee', skyBot = dusk ? '#ebc797' : '#f7f2e7', G = 410;
    var s = '<svg viewBox="0 0 800 500" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="' + esc(label) + '" preserveAspectRatio="xMidYMid slice">' +
      '<defs><linearGradient id="' + uid + 's" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + skyTop + '"/><stop offset="1" stop-color="' + skyBot + '"/></linearGradient>' +
      '<linearGradient id="' + uid + 'g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#93aac3"/><stop offset=".55" stop-color="#cbd8e5"/><stop offset="1" stop-color="#859db8"/></linearGradient>' +
      '<linearGradient id="' + uid + 'w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7ab"/><stop offset="1" stop-color="#efbf70"/></linearGradient></defs>' +
      '<rect width="800" height="500" fill="url(#' + uid + 's)"/>';
    s += dusk ? '<circle cx="610" cy="' + (G - 30) + '" r="80" fill="#f6d39b" opacity=".5"/>' : '<circle cx="655" cy="105" r="44" fill="#fff8e6" opacity=".95"/>';
    s += '<path d="M0 ' + (G - 58) + ' C120 ' + (G - 108) + ' 230 ' + (G - 66) + ' 340 ' + (G - 92) + ' S570 ' + (G - 58) + ' 800 ' + (G - 104) + ' V' + G + ' H0Z" fill="' + (dusk ? '#4a5f80' : '#c5d0d6') + '" opacity=".6"/>';
    s += '<rect y="' + G + '" width="800" height="' + (500 - G) + '" fill="' + (dusk ? '#566f4e' : '#a7b991') + '"/>';
    s += '<rect y="' + G + '" width="800" height="5" fill="' + (dusk ? '#3f5640' : '#90a47a') + '"/>';
    return s;
  }

  // Rumah luaran. a = { roof, storeys, wall, tone }
  function houseSVG(a, label) {
    a = a || {};
    var uid = 'bie' + (++artN), dusk = a.tone === 'dusk', navy = COL.primary, gold = COL.secondary;
    var wall = a.wall || '#f5f2ec', roof = a.roof || 'flat', G = 410;
    var glass = dusk ? 'url(#' + uid + 'w)' : 'url(#' + uid + 'g)';
    var s = sceneOpen(uid, dusk, label || 'Ilustrasi rumah');
    s += '<path d="M92 ' + G + ' L188 ' + G + ' L262 500 L14 500Z" fill="' + (dusk ? '#9a9387' : '#e4ded2') + '"/>';
    s += '<ellipse cx="420" cy="' + (G + 6) + '" rx="300" ry="10" fill="#000" opacity=".12"/>';
    // garaj / carport
    s += '<rect x="58" y="330" width="6" height="80" fill="' + navy + '"/><rect x="182" y="330" width="6" height="80" fill="' + navy + '"/>';
    s += '<rect x="46" y="322" width="160" height="10" fill="' + navy + '"/><rect x="46" y="332" width="160" height="2" fill="' + gold + '"/>';
    if ((a.storeys || 1) >= 2) {
      // tingkat bawah
      s += '<rect x="190" y="290" width="400" height="120" fill="' + wall + '"/>';
      s += '<rect x="190" y="290" width="95" height="120" fill="' + navy + '"/>';
      s += '<rect x="222" y="326" width="36" height="84" fill="#8a6338"/><circle cx="252" cy="370" r="2" fill="' + gold + '"/>';
      s += glassSVG(305, 312, 190, 92, glass, navy);
      s += slatsSVG(512, 300, 66, 110, gold);
      // tingkat atas (menjulur)
      s += '<rect x="262" y="290" width="330" height="8" fill="#000" opacity=".12"/>';
      s += '<rect x="262" y="175" width="400" height="115" fill="' + wall + '"/>';
      s += glassSVG(292, 196, 230, 78, glass, navy);
      s += slatsSVG(540, 188, 102, 102, gold);
      s += '<rect x="282" y="262" width="250" height="2" fill="' + navy + '" opacity=".8"/>';
      s += roofSVG(roof, 262, 400, 175, navy, gold, wall);
      if (roof !== 'flat') s += roofSVG('flat', 190, 72, 290, navy, gold, wall);
      else s += '<rect x="176" y="278" width="90" height="13" fill="' + navy + '"/><rect x="176" y="291" width="90" height="3" fill="' + gold + '"/>';
    } else {
      s += '<rect x="200" y="275" width="420" height="135" fill="' + wall + '"/>';
      s += '<rect x="200" y="275" width="108" height="135" fill="' + navy + '"/>';
      s += '<rect x="236" y="318" width="38" height="92" fill="#8a6338"/><circle cx="268" cy="366" r="2" fill="' + gold + '"/>';
      s += glassSVG(328, 300, 176, 98, glass, navy);
      s += slatsSVG(522, 292, 80, 118, gold);
      s += roofSVG(roof, 200, 420, 275, navy, gold, wall);
    }
    // landskap
    s += '<rect x="190" y="402" width="430" height="8" fill="' + (dusk ? '#41593f' : '#86a06f') + '"/>';
    for (var i = 0; i < 7; i++) s += '<ellipse cx="' + (330 + i * 46) + '" cy="404" rx="22" ry="12" fill="' + (dusk ? '#3f5a43' : '#7c9866') + '"/>';
    s += treeSVG(712, G + 2, 46, dusk) + treeSVG(30, G + 4, 30, dusk);
    s += '</svg>';
    return s;
  }

  // Tanah kosong (gambar "sebelum")
  function landSVG(label) {
    var uid = 'bie' + (++artN), G = 410, gold = COL.secondary, navy = COL.primary;
    var s = sceneOpen(uid, false, label || 'Ilustrasi tanah kosong sebelum pembinaan');
    s += '<polygon points="200,418 620,418 690,488 130,488" fill="#b6c69e" stroke="#fff" stroke-width="2.5" stroke-dasharray="10 8"/>';
    [[200, 418], [620, 418], [690, 488], [130, 488]].forEach(function (p) {
      s += '<rect x="' + (p[0] - 3) + '" y="' + (p[1] - 26) + '" width="6" height="28" fill="#f5efe3"/><rect x="' + (p[0] - 3) + '" y="' + (p[1] - 26) + '" width="6" height="8" fill="' + gold + '"/>';
    });
    for (var i = 0; i < 40; i++) {
      var gx = (i * 97) % 800, gy = 430 + ((i * 53) % 60);
      s += '<path d="M' + gx + ' ' + gy + ' l3 -9 l3 9 l3 -7" fill="none" stroke="#7f9867" stroke-width="2"/>';
    }
    s += '<rect x="402" y="300" width="6" height="118" fill="#6b5640"/>';
    s += '<rect x="330" y="300" width="150" height="56" fill="' + navy + '"/><rect x="330" y="350" width="150" height="6" fill="' + gold + '"/>';
    s += '<text x="405" y="334" text-anchor="middle" ' + FONT + ' font-size="19" font-weight="700" fill="#fff" letter-spacing="2">TANAH ANDA</text>';
    s += treeSVG(712, G + 2, 46, false) + treeSVG(40, G + 4, 32, false);
    s += '</svg>';
    return s;
  }

  // Dalaman: kind = living | kitchen | bedroom
  function interiorSVG(kind, label) {
    var uid = 'bie' + (++artN), navy = COL.primary, gold = COL.secondary, cream = COL.accent;
    var s = '<svg viewBox="0 0 800 500" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="' + esc(label || 'Ilustrasi dalaman') + '" preserveAspectRatio="xMidYMid slice">' +
      '<defs><linearGradient id="' + uid + 'v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe0ee"/><stop offset="1" stop-color="#f3ede0"/></linearGradient></defs>';
    s += '<rect width="800" height="500" fill="#efe9de"/>';
    s += '<rect y="372" width="800" height="128" fill="#c8a57c"/>';
    for (var i = 0; i < 800; i += 70) s += '<rect x="' + i + '" y="372" width="1.5" height="128" fill="#b08c63"/>';
    s += '<rect y="366" width="800" height="7" fill="#fff"/>';
    if (kind === 'kitchen') {
      s += '<rect x="60" y="70" width="320" height="10" fill="#b08c63"/><rect x="60" y="150" width="320" height="10" fill="#b08c63"/>';
      s += '<rect x="80" y="40" width="34" height="30" fill="' + cream + '"/><rect x="130" y="50" width="20" height="20" fill="' + gold + '"/><rect x="220" y="120" width="44" height="30" fill="#fff"/><circle cx="310" cy="135" r="14" fill="' + navy + '" opacity=".7"/>';
      s += '<rect x="470" y="60" width="260" height="190" fill="url(#' + uid + 'v)" stroke="' + navy + '" stroke-width="5"/><rect x="598" y="60" width="4" height="190" fill="' + navy + '"/>';
      s += '<rect x="40" y="252" width="720" height="12" fill="#f7f4ef"/><rect x="50" y="264" width="700" height="104" fill="' + navy + '"/>';
      for (var k = 1; k < 7; k++) s += '<rect x="' + (50 + k * 100) + '" y="264" width="2" height="104" fill="#000" opacity=".25"/>';
      s += '<rect x="200" y="352" width="400" height="12" fill="#f7f4ef"/><rect x="215" y="364" width="370" height="100" fill="#b88a58"/>';
      for (var p = 0; p < 3; p++) { var px = 290 + p * 110; s += '<rect x="' + px + '" y="0" width="1.5" height="200" fill="#333"/><path d="M' + (px - 26) + ' 228 Q' + px + ' 186 ' + (px + 26) + ' 228Z" fill="' + gold + '"/><ellipse cx="' + px + '" cy="230" rx="14" ry="4" fill="' + cream + '"/>'; }
      for (var t = 0; t < 3; t++) { var tx = 260 + t * 140; s += '<rect x="' + (tx - 22) + '" y="410" width="44" height="10" rx="3" fill="#2e3a52"/><rect x="' + (tx - 2) + '" y="420" width="4" height="60" fill="#2e3a52"/>'; }
    } else if (kind === 'bedroom') {
      s += '<rect x="60" y="80" width="150" height="220" fill="url(#' + uid + 'v)" stroke="' + navy + '" stroke-width="5"/><path d="M50 70 Q70 200 56 320 L40 320 L40 70Z" fill="' + cream + '"/><path d="M220 70 Q200 200 214 320 L230 320 L230 70Z" fill="' + cream + '"/>';
      s += '<rect x="270" y="150" width="380" height="180" fill="#9c7347"/>';
      for (var j = 280; j < 650; j += 22) s += '<rect x="' + j + '" y="150" width="10" height="180" fill="' + gold + '" opacity=".55"/>';
      s += '<rect x="250" y="300" width="420" height="78" rx="6" fill="#fbf8f2"/><rect x="250" y="330" width="420" height="48" fill="' + navy + '"/><rect x="250" y="330" width="420" height="6" fill="' + gold + '"/>';
      s += '<rect x="290" y="276" width="110" height="36" rx="10" fill="#fff"/><rect x="420" y="276" width="110" height="36" rx="10" fill="#fff"/><rect x="545" y="282" width="80" height="30" rx="9" fill="' + cream + '"/>';
      s += '<rect x="680" y="320" width="64" height="56" fill="#b88a58"/><rect x="186" y="320" width="56" height="56" fill="#b88a58"/>';
      s += '<rect x="711" y="0" width="1.5" height="230" fill="#333"/><circle cx="712" cy="240" r="16" fill="' + cream + '" stroke="' + gold + '" stroke-width="3"/>';
      s += '<ellipse cx="460" cy="440" rx="260" ry="26" fill="#efe2c4" opacity=".75"/>';
    } else {
      s += '<rect x="470" y="56" width="270" height="250" fill="url(#' + uid + 'v)" stroke="' + navy + '" stroke-width="5"/><rect x="602" y="56" width="4" height="250" fill="' + navy + '"/>';
      s += '<circle cx="530" cy="270" r="34" fill="#9db58a"/><circle cx="680" cy="262" r="42" fill="#8aa676"/>';
      s += '<rect x="100" y="96" width="160" height="108" fill="#fff" stroke="' + gold + '" stroke-width="4"/><circle cx="160" cy="160" r="26" fill="' + cream + '"/><rect x="170" y="118" width="62" height="66" fill="' + navy + '" opacity=".85"/>';
      s += '<ellipse cx="270" cy="440" rx="250" ry="30" fill="#efe2c4" opacity=".8"/>';
      s += '<rect x="80" y="246" width="350" height="56" rx="12" fill="' + navy + '" opacity=".88"/><rect x="70" y="290" width="370" height="62" rx="10" fill="' + navy + '"/>';
      s += '<rect x="110" y="258" width="70" height="44" rx="8" fill="' + gold + '"/><rect x="190" y="262" width="66" height="40" rx="8" fill="' + cream + '"/><rect x="340" y="258" width="66" height="44" rx="8" fill="#fff" opacity=".9"/>';
      s += '<rect x="84" y="352" width="8" height="18" fill="#222"/><rect x="418" y="352" width="8" height="18" fill="#222"/>';
      s += '<rect x="170" y="392" width="200" height="12" fill="#a77d50"/><rect x="184" y="404" width="6" height="36" fill="#7b5a37"/><rect x="350" y="404" width="6" height="36" fill="#7b5a37"/>';
      s += '<rect x="452" y="160" width="3" height="212" fill="#2e3a52"/><path d="M453 160 Q453 120 420 120" fill="none" stroke="#2e3a52" stroke-width="3"/><path d="M396 140 Q420 104 444 140Z" fill="' + gold + '"/>';
      s += '<rect x="742" y="316" width="36" height="56" fill="#fff"/><ellipse cx="760" cy="300" rx="14" ry="30" fill="#6f8f5d"/><ellipse cx="744" cy="298" rx="10" ry="24" fill="#86a473" transform="rotate(-20 744 298)"/><ellipse cx="776" cy="298" rx="10" ry="24" fill="#86a473" transform="rotate(20 776 298)"/>';
    }
    s += '</svg>';
    return s;
  }

  // Pelan lantai ilustrasi
  function planSVG(title, pub, priv, note) {
    var navy = COL.primary, gold = COL.secondary;
    var X = 36, Y = 70, W = 568, H = 360;
    var s = '<svg viewBox="0 0 640 480" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="' + esc(title) + '">';
    s += '<rect width="640" height="480" fill="#fff"/>';
    // grid halus
    for (var gx = 0; gx <= 640; gx += 32) s += '<rect x="' + gx + '" y="0" width="1" height="480" fill="#203a68" opacity=".04"/>';
    for (var gy = 0; gy <= 480; gy += 32) s += '<rect x="0" y="' + gy + '" width="640" height="1" fill="#203a68" opacity=".04"/>';
    s += '<text x="' + X + '" y="38" ' + FONT + ' font-size="15" font-weight="700" letter-spacing="2.5" fill="' + gold + '">' + esc(title.toUpperCase()) + '</text>';
    function room(x, y, w, h, name, shade) {
      var r = '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="' + (shade || '#fff') + '" stroke="' + navy + '" stroke-width="2.5"/>';
      var fs = w < 110 || h < 60 ? 13 : 16;
      r += '<text x="' + (x + w / 2) + '" y="' + (y + h / 2 + 5) + '" text-anchor="middle" ' + FONT + ' font-size="' + fs + '" font-weight="600" fill="' + navy + '">' + esc(name) + '</text>';
      return r;
    }
    var pw = Math.round(W * 0.46), cw = 30;
    // zon awam
    var topH = Math.round(H * 0.56);
    s += room(X, Y, pw, topH, pub[0], '#faf7f0');
    var rest = pub.slice(1), bw = pw / Math.max(1, rest.length);
    rest.forEach(function (n, i) { s += room(X + i * bw, Y + topH, bw, H - topH, n, n === 'Dapur' ? '#f3f1ea' : '#faf7f0'); });
    // koridor
    s += '<rect x="' + (X + pw) + '" y="' + Y + '" width="' + cw + '" height="' + H + '" fill="#f1ede4" stroke="' + navy + '" stroke-width="1.2"/>';
    // zon persendirian: 2 lajur
    var px = X + pw + cw, pW = W - pw - cw;
    var rows = [], cur = [];
    priv.forEach(function (n) { cur.push(n); if (cur.length === 2) { rows.push(cur); cur = []; } });
    if (cur.length) rows.push(cur);
    var weights = rows.map(function (r) { return r.every(function (n) { return /Air|Stor/.test(n); }) ? 0.6 : 1; });
    var tw = weights.reduce(function (a, b) { return a + b; }, 0), yy = Y;
    rows.forEach(function (r, ri) {
      var rh = H * weights[ri] / tw, rw = pW / r.length;
      r.forEach(function (n, ci) { s += room(px + ci * rw, yy, rw, rh, n, /Air/.test(n) ? '#eef2f7' : '#fff'); });
      yy += rh;
    });
    s += '<rect x="' + X + '" y="' + Y + '" width="' + W + '" height="' + H + '" fill="none" stroke="' + navy + '" stroke-width="6"/>';
    // pintu masuk
    var dx = X + 40;
    s += '<rect x="' + dx + '" y="' + (Y + H - 4) + '" width="44" height="8" fill="#fff"/><path d="M' + dx + ' ' + (Y + H) + ' A44 44 0 0 1 ' + (dx + 44) + ' ' + (Y + H - 44) + '" fill="none" stroke="' + gold + '" stroke-width="1.6" stroke-dasharray="4 3"/><rect x="' + (dx + 42) + '" y="' + (Y + H - 44) + '" width="2.5" height="44" fill="' + gold + '"/>';
    s += '<text x="' + (dx + 22) + '" y="' + (Y + H + 24) + '" text-anchor="middle" ' + FONT + ' font-size="12" font-weight="600" fill="' + gold + '">MASUK</text>';
    s += '<text x="' + (X + W) + '" y="' + (Y + H + 24) + '" text-anchor="end" ' + FONT + ' font-size="12" fill="#6b7280">' + esc(note) + '</text>';
    s += '</svg>';
    return s;
  }
  function plansFor(h) {
    var beds = Math.max(1, h.bedrooms | 0), baths = Math.max(1, h.bathrooms | 0), out = [];
    var note = 'Susun atur ilustrasi · bukan pelan sebenar · tidak ikut skala';
    function bedNames(n, startMaster, startIdx) { var a = []; for (var i = 0; i < n; i++) a.push(i === 0 && startMaster ? 'Bilik Utama' : 'Bilik ' + (startIdx + i)); return a; }
    function bathNames(n, start) { var a = []; for (var i = 0; i < n; i++) a.push('B. Air ' + (start + i)); return a; }
    if ((h.storeys || 1) >= 2) {
      out.push({ label: 'Pelan tingkat bawah', html: planSVG('Pelan Tingkat Bawah', ['Ruang Tamu', 'Ruang Makan', 'Dapur'], ['Bilik Tetamu', 'B. Air 1'], note) });
      out.push({ label: 'Pelan tingkat atas', html: planSVG('Pelan Tingkat Atas', ['Ruang Keluarga', 'Balkoni'], bedNames(beds - 1, true, 2).concat(bathNames(Math.max(1, baths - 1), 2)), note) });
    } else {
      out.push({ label: 'Pelan lantai', html: planSVG('Pelan Lantai', ['Ruang Tamu', 'Ruang Makan', 'Dapur'], bedNames(beds, true, 2).concat(bathNames(baths, 1)), note) });
    }
    return out;
  }

  function imgTag(src, alt) { return '<img src="' + esc(src) + '" alt="' + esc(alt) + '" loading="lazy" decoding="async">'; }

  /* ------------------------------------------------------------------
     STRUKTUR LAMAN
     ------------------------------------------------------------------ */
  var B = C.brand || {}, H = C.hero || {};
  var SECTIONS = [
    { id: 'utama', label: 'Utama' },
    { id: 'koleksi', label: 'Koleksi Rumah', hint: 'Katalog' },
    { id: 'kalkulator', label: 'Kalkulator Bajet' },
    { id: 'ujian', label: 'Home Readiness Test' },
    { id: 'projek', label: 'Projek Siap' },
    { id: 'proses', label: 'Proses Bina Rumah' },
    { id: 'consultation', label: 'Tempah Consultation' },
    { id: 'soalan', label: 'Soalan Lazim' },
    { id: 'hubungi', label: 'Hubungi Kami' }
  ];

  function renderShell() {
    var app = $('#app');
    var demo = C.site && C.site.demoMode ? '<div class="demo-strip"><div class="wrap"><strong>Pratonton</strong><span>' + esc(plain(C.site.demoNotice).replace(/^Pratonton:\s*/i, '')) + '</span></div></div>' : '';
    var header =
      '<header class="header" id="top"><div class="wrap">' +
        '<a class="brand" href="#utama" data-go="utama" aria-label="' + esc(B.displayName) + ' — laman utama"><img src="' + esc(B.logoMark) + '" alt="" width="77" height="30"><span class="brand-word">Bina Impian<span>Empire</span></span></a>' +
        '<nav class="nav" aria-label="Navigasi utama">' +
          '<a href="#utama" data-go="utama">Utama</a><a href="#koleksi" data-go="koleksi">Koleksi Rumah</a><a href="#kalkulator" data-go="kalkulator">Kalkulator</a><a href="#proses" data-go="proses">Proses</a><a href="#soalan" data-go="soalan">Soalan Lazim</a>' +
        '</nav>' +
        '<a class="btn btn-primary btn-sm header-cta" href="#consultation" data-go="consultation">Tempah Consultation</a>' +
        '<button class="menu-btn" type="button" aria-label="Buka menu" aria-expanded="false" aria-controls="mobile-menu"><span></span></button>' +
      '</div></header>' +
      '<div class="mobile-menu" id="mobile-menu" hidden><nav aria-label="Menu mudah alih">' +
        SECTIONS.map(function (s) { return '<a href="#' + s.id + '" data-go="' + s.id + '">' + esc(s.label) + (s.hint ? '<small>' + esc(s.hint) + '</small>' : '') + '</a>'; }).join('') +
      '</nav>' + waAnchor(C.contact.defaultWhatsappMessage, 'WhatsApp Team BIE', 'menu', 'btn-wa') + '</div>';

    app.innerHTML = demo + header + '<main id="main">' +
      heroHTML() + promoHTML() + quickHTML() +
      '<section class="section" id="koleksi"></section>' +
      '<section class="section" id="kalkulator"></section>' +
      '<section class="section" id="ujian"></section>' +
      '<section class="section" id="projek"></section>' +
      '<section class="section" id="proses"></section>' +
      '<section class="section" id="consultation"></section>' +
      '<section class="section" id="soalan"></section>' +
      '<section class="section contact" id="hubungi"></section>' +
      '</main>' + footerHTML() +
      '<a class="fab-wa" id="fab-wa" ' + (WA_NUM ? 'href="' + esc(waLink()) + '" target="_blank" rel="noopener" data-wa="floating"' : 'hidden') + ' aria-label="Hubungi BIE melalui WhatsApp">' + ICON.wa + '</a>' +
      '<div class="modal" id="modal" hidden role="dialog" aria-modal="true" aria-labelledby="m-title"><div class="modal-backdrop" data-close></div><div class="modal-panel" tabindex="-1"><button class="modal-close" type="button" data-close aria-label="Tutup">' + ICON.close + '</button><div id="m-body"></div></div></div>';
  }

  function heroHTML() {
    var hl = esc(H.headline || '');
    // Warnakan dua perkataan terakhir dengan emas
    var words = hl.split(' ');
    if (words.length > 3) hl = words.slice(0, -2).join(' ') + ' <em>' + words.slice(-2).join(' ') + '</em>';
    var img = H.image ? imgTag(H.image, H.imageAlt) : houseSVG({ roof: 'flat', storeys: 2, wall: '#f4f1eb', tone: 'dusk' }, H.imageAlt);
    var capTag = H.imageIsActualProject ? '<span class="tag tag-actual">Foto projek BIE</span>' : '<span class="tag tag-dark">Ilustrasi konsep</span>';
    return '<section class="hero" id="utama"><div class="wrap"><div class="hero-grid">' +
      '<div class="hero-copy">' +
        '<span class="eyebrow anim-in">' + esc(H.eyebrow) + '</span>' +
        '<h1 class="anim-in d1">' + hl + '</h1>' +
        '<p class="hero-sub anim-in d2">' + esc(H.subheadline) + '</p>' +
        '<div class="hero-ctas anim-in d3"><a class="btn btn-primary" href="#ujian" data-go="ujian">' + esc(H.primaryCta) + ICON.arrow + '</a><a class="btn btn-ghost" href="#koleksi" data-go="koleksi">' + esc(H.secondaryCta) + '</a></div>' +
        (H.highlights && H.highlights.length ? '<ul class="hero-list anim-in d3">' + H.highlights.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '') +
      '</div>' +
      '<figure class="hero-figure anim-in d2"><div class="hero-dim" aria-hidden="true"><span>Tanah anda</span><i></i><span>Rumah anda</span></div><div class="hero-frame">' + img + '<span class="hero-cap">' + capTag + '</span></div></figure>' +
      '</div>' +
      '<div class="tagline-band"><span aria-hidden="true">“</span><p>' + esc(B.tagline) + '</p></div>' +
      '</div></section>';
  }

  function promoHTML() {
    var P = C.promo || {};
    if (!P.enabled || !P.text) return '';
    return '<div class="promo" role="region" aria-label="Promosi"><div class="wrap"><span class="tag">' + esc(P.label || 'Promosi') + '</span><p>' + esc(P.text) + '</p>' +
      (P.ctaLabel ? '<a class="btn btn-gold btn-sm" href="#' + esc(P.target || 'consultation') + '" data-go="' + esc(P.target || 'consultation') + '">' + esc(P.ctaLabel) + '</a>' : '') + '</div></div>';
  }

  function quickHTML() {
    var items = [
      ['koleksi', 'home', 'Koleksi Rumah', 'Lihat rekaan, saiz dan susun atur rumah.'],
      ['kalkulator', 'calc', 'Kalkulator Bajet', 'Susun anggaran bajet ikut saiz rumah.'],
      ['ujian', 'check', 'Home Readiness Test', '7 soalan ringkas tentang kesediaan anda.'],
      ['projek', 'photo', 'Projek Siap', 'Galeri rumah, dalaman dan sebelum-selepas.'],
      ['proses', 'steps', 'Proses Bina Rumah', 'Perjalanan dari consultation ke serahan.'],
      ['consultation', 'cal', 'Tempah Consultation', 'Isi borang, hantar terus ke WhatsApp.']
    ];
    return '<section class="quick" aria-labelledby="quick-h"><div class="wrap">' +
      '<div class="s-head"><span class="eyebrow" id="quick-h">Mula di sini</span></div>' +
      '<div class="quick-grid">' + items.map(function (it, i) {
        return '<a class="q-card reveal' + (i === 5 ? ' featured' : '') + '" href="#' + it[0] + '" data-go="' + it[0] + '"><span class="q-ico">' + ICON[it[1]] + '</span><h3>' + it[2] + '</h3><p>' + it[3] + '</p><span class="arrow">' + ICON.arrow + '</span></a>';
      }).join('') + '</div></div></section>';
  }

  function footerHTML() {
    var y = new Date().getFullYear();
    return '<footer class="footer"><div class="wrap">' +
      '<img src="' + esc(B.logoOnDark) + '" alt="' + esc(B.companyName) + '" width="108" height="74">' +
      '<p class="tl">' + esc(B.tagline) + '</p>' +
      '<div class="footer-links">' + SECTIONS.slice(1).map(function (s) { return '<a href="#' + s.id + '" data-go="' + s.id + '">' + esc(s.label) + '</a>'; }).join('') + '</div>' +
      '<div class="privacy"><small>Privasi: laman ini tidak menyimpan maklumat peribadi anda. Jawapan borang, kalkulator dan ujian hanya dihantar kepada team BIE apabila anda sendiri menekan butang WhatsApp dan menghantar mesej tersebut.</small>' +
      (validUrl(A.privacyUrl) ? '<small><a href="' + esc(A.privacyUrl) + '" target="_blank" rel="noopener">Notis privasi penuh</a></small>' : '') +
      '<small>© ' + y + ' ' + esc(B.companyName) + '. Hak cipta terpelihara.</small></div>' +
      '</div></footer>';
  }

  /* ------------------------------------------------------------------
     KATALOG RUMAH
     ------------------------------------------------------------------ */
  var HOUSES = (C.houses || []).filter(function (h) { return h && h.ref; });
  var CONCEPTS = HOUSES.map(function (h) { return h.concept; }).filter(function (v, i, a) { return v && a.indexOf(v) === i; });
  var F = { size: 'all', beds: 'all', concept: 'all' };
  var SIZE_OPTS = [['all', 'Semua saiz'], ['s', 'Bawah 1,500 kps'], ['m', '1,500 – 2,500 kps'], ['l', 'Melebihi 2,500 kps']];
  var BED_OPTS = [['all', 'Semua'], ['3', '1 – 3 bilik'], ['4', '4 bilik'], ['5', '5 bilik ke atas']];
  function sizeBucket(sq) { return sq < 1500 ? 's' : sq <= 2500 ? 'm' : 'l'; }
  function bedBucket(b) { return b <= 3 ? '3' : b === 4 ? '4' : '5'; }

  function renderCatalogue() {
    var el = $('#koleksi');
    el.innerHTML = '<div class="wrap">' +
      '<div class="s-head split"><span class="eyebrow">Koleksi Rumah</span><h2>Terokai rekaan yang boleh dibina di atas tanah anda.</h2><p>Tapis mengikut saiz, bilangan bilik dan konsep. Tekan mana-mana rumah untuk melihat pelan lantai dan ruang dalaman.</p></div>' +
      '<div class="filters">' +
        '<div class="filter-row">' +
          '<div class="field-sm"><label for="f-size">Saiz rumah</label><select class="select" id="f-size">' + SIZE_OPTS.map(function (o) { return '<option value="' + o[0] + '">' + o[1] + '</option>'; }).join('') + '</select></div>' +
          '<div class="field-sm"><label for="f-beds">Bilik tidur</label><select class="select" id="f-beds">' + BED_OPTS.map(function (o) { return '<option value="' + o[0] + '">' + o[1] + '</option>'; }).join('') + '</select></div>' +
        '</div>' +
        '<div><span class="chips-label" id="f-concept-l">Konsep reka bentuk</span><div class="chips" role="group" aria-labelledby="f-concept-l">' +
          ['all'].concat(CONCEPTS).map(function (c) { return '<button type="button" class="chip" data-concept="' + esc(c) + '" aria-pressed="' + (c === 'all') + '">' + esc(c === 'all' ? 'Semua' : c) + '</button>'; }).join('') +
        '</div></div>' +
      '</div>' +
      '<div class="result-bar" style="margin-bottom:16px"><span id="f-count" aria-live="polite"></span><button type="button" class="link-btn" id="f-reset" hidden>Set semula penapis</button></div>' +
      '<div id="house-list"></div>' +
      '</div>';
    $('#f-size').addEventListener('change', function (e) { F.size = e.target.value; drawHouses(); });
    $('#f-beds').addEventListener('change', function (e) { F.beds = e.target.value; drawHouses(); });
    el.addEventListener('click', function (e) {
      var chip = e.target.closest('[data-concept]');
      if (chip) { F.concept = chip.dataset.concept; drawHouses(); return; }
      if (e.target.closest('#f-reset') || e.target.closest('[data-reset]')) { setFilters({ size: 'all', beds: 'all', concept: 'all' }); return; }
      var open = e.target.closest('[data-house]');
      if (open) openHouse(open.dataset.house);
    });
    drawHouses();
  }
  function setFilters(f) {
    Object.assign(F, f);
    $('#f-size').value = F.size; $('#f-beds').value = F.beds;
    drawHouses();
  }
  function houseWaMsg(h) {
    return 'Hi BIE, saya berminat dengan rekaan rumah rujukan ' + h.ref + ' (' + h.name + ') yang saya lihat di BIE Digital Showroom. Boleh kongsikan maklumat lanjut?';
  }
  function priceText(h) { return h.price ? esc(h.price) : '<span class="price-pending">Tanya team BIE</span>'; }
  function drawHouses() {
    $$('#koleksi .chip').forEach(function (c) { c.setAttribute('aria-pressed', String(c.dataset.concept === F.concept)); });
    var list = HOUSES.filter(function (h) {
      return (F.size === 'all' || sizeBucket(h.sizeSqft) === F.size) &&
        (F.beds === 'all' || bedBucket(h.bedrooms) === F.beds) &&
        (F.concept === 'all' || h.concept === F.concept);
    });
    var filtered = F.size !== 'all' || F.beds !== 'all' || F.concept !== 'all';
    $('#f-reset').hidden = !filtered;
    $('#f-count').innerHTML = '<b>' + list.length + '</b> daripada ' + HOUSES.length + ' rekaan dipaparkan';
    var box = $('#house-list');
    if (!HOUSES.length) {
      box.innerHTML = '<div class="empty">' + ICON.home.replace('<svg', '<svg width="36" height="36"') + '<h3>Koleksi rumah sedang dikemas kini</h3><p>Hubungi team BIE untuk mendapatkan rekaan terkini.</p>' + waAnchor(C.contact.defaultWhatsappMessage, 'Tanya Melalui WhatsApp', 'catalogue_empty') + '</div>';
      return;
    }
    if (!list.length) {
      box.innerHTML = '<div class="empty"><h3>Tiada rekaan yang sepadan</h3><p>Cuba ubah penapis, atau ceritakan keperluan anda kepada team BIE. Rekaan boleh dibincangkan semasa consultation.</p><button type="button" class="btn btn-ghost btn-sm" data-reset>Set semula penapis</button></div>';
      return;
    }
    box.innerHTML = '<div class="house-grid">' + list.map(function (h) {
      var media = h.image ? imgTag(h.image, 'Rumah ' + h.name) : houseSVG(h.art, 'Ilustrasi ' + h.name);
      return '<article class="house">' +
        '<button type="button" class="house-media" data-house="' + esc(h.ref) + '" aria-label="Lihat maklumat ' + esc(h.name) + '">' + media +
          '<span class="tl">' + (h.sample ? '<span class="tag tag-sample">Contoh</span>' : '') + (!h.image ? '<span class="tag tag-dark">Ilustrasi</span>' : '') + '</span>' +
          '<span class="tr"><span class="tag tag-render">' + esc(h.ref) + '</span></span>' +
        '</button>' +
        '<div class="house-body">' +
          '<span class="house-concept">' + esc(h.concept) + '</span>' +
          '<h3>' + esc(h.name) + '</h3>' +
          '<div class="specs"><span>' + ICON.size + num(h.sizeSqft) + ' kps</span><span>' + ICON.bed + h.bedrooms + ' bilik</span><span>' + ICON.bath + h.bathrooms + ' bilik air</span></div>' +
          '<div class="house-meta"><span>Lokasi: <b>' + esc(h.location || '-') + '</b></span><span>Harga: <b>' + priceText(h) + '</b></span></div>' +
          '<div class="house-actions"><button type="button" class="btn btn-primary btn-sm" data-house="' + esc(h.ref) + '">Lihat Maklumat Rumah</button>' +
            waAnchor(houseWaMsg(h), 'Tanya tentang ' + h.ref + ' melalui WhatsApp', 'house_card:' + h.ref, 'btn-wa icon-btn-wa', true) + '</div>' +
        '</div></article>';
    }).join('') + '</div>';
  }

  /* ------------------------------------------------------------------
     MODAL + SLIDER
     ------------------------------------------------------------------ */
  var lastFocus = null;
  function openModal(html) {
    lastFocus = document.activeElement;
    $('#m-body').innerHTML = html;
    var m = $('#modal');
    m.hidden = false;
    document.body.classList.add('lock');
    updateFab();
    var panel = $('.modal-panel', m);
    panel.scrollTop = 0;
    panel.focus({ preventScroll: true });
    initSlider($('.slider', m));
    initBA($('.ba', m));
  }
  function closeModal() {
    var m = $('#modal');
    if (m.hidden) return;
    m.hidden = true;
    $('#m-body').innerHTML = '';
    document.body.classList.remove('lock');
    updateFab();
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }
  function sliderHTML(slides) {
    return '<div class="slider"><div class="slides" tabindex="0" aria-label="Galeri gambar">' + slides.map(function (s, i) {
      return '<div class="slide' + (s.plan ? ' plan' : '') + '" role="group" aria-roledescription="slaid" aria-label="' + (i + 1) + ' daripada ' + slides.length + ': ' + esc(s.label) + '">' + s.html + (s.tag ? '<span class="tag ' + (s.tagCls || 'tag-dark') + '">' + esc(s.tag) + '</span>' : '') + '</div>';
    }).join('') + '</div>' +
    '<div class="slider-bar"><span class="slider-count"><b data-cur>1</b> / ' + slides.length + ' · <span data-lbl>' + esc(slides[0].label) + '</span></span>' +
    '<span class="slider-btns"><button type="button" class="round-btn" data-prev aria-label="Gambar sebelumnya">' + ICON.left + '</button><button type="button" class="round-btn" data-next aria-label="Gambar seterusnya">' + ICON.right + '</button></span></div>' +
    '<div class="thumbs" style="margin-top:10px">' + slides.map(function (s, i) { return '<button type="button" data-goto="' + i + '" aria-current="' + (i === 0) + '">' + esc(s.label) + '</button>'; }).join('') + '</div>' +
    '</div>';
  }
  function initSlider(root) {
    if (!root) return;
    var track = $('.slides', root), slides = $$('.slide', root), cur = 0;
    var labels = $$('.thumbs button', root).map(function (b) { return b.textContent; });
    function go(i) { i = Math.max(0, Math.min(slides.length - 1, i)); track.scrollTo({ left: slides[i].offsetLeft, behavior: 'smooth' }); }
    function sync() {
      var i = Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
      if (i === cur && root.dataset.init) return;
      root.dataset.init = 1; cur = i;
      $('[data-cur]', root).textContent = i + 1;
      $('[data-lbl]', root).textContent = labels[i] || '';
      $('[data-prev]', root).disabled = i === 0;
      $('[data-next]', root).disabled = i === slides.length - 1;
      $$('.thumbs button', root).forEach(function (b, j) { b.setAttribute('aria-current', String(j === i)); if (j === i) b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); });
    }
    var t; track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(sync, 60); }, { passive: true });
    root.addEventListener('click', function (e) {
      if (e.target.closest('[data-prev]')) go(cur - 1);
      else if (e.target.closest('[data-next]')) go(cur + 1);
      else { var g = e.target.closest('[data-goto]'); if (g) go(+g.dataset.goto); }
    });
    root._go = function (d) { go(cur + d); };
    sync();
  }
  function houseSlides(h) {
    var slides = [];
    var sampleTag = h.sample ? 'Contoh · ' : '';
    slides.push(h.image ? { label: 'Luaran', html: imgTag(h.image, 'Luaran ' + h.name), tag: sampleTag + 'Foto', tagCls: 'tag-render' }
      : { label: 'Luaran', html: houseSVG(h.art, 'Ilustrasi luaran ' + h.name), tag: 'Ilustrasi konsep' });
    if (h.floorPlan) slides.push({ label: 'Pelan lantai', html: imgTag(h.floorPlan, 'Pelan lantai ' + h.name), plan: true });
    else plansFor(h).forEach(function (p) { p.plan = true; slides.push(p); });
    if (h.interiors && h.interiors.length) {
      h.interiors.forEach(function (src, i) { slides.push({ label: 'Dalaman ' + (i + 1), html: imgTag(src, 'Dalaman ' + h.name + ' ' + (i + 1)), tag: sampleTag + 'Foto', tagCls: 'tag-render' }); });
    } else {
      [['living', 'Ruang tamu'], ['kitchen', 'Dapur'], ['bedroom', 'Bilik tidur']].forEach(function (k) {
        slides.push({ label: k[1], html: interiorSVG(k[0], 'Ilustrasi ' + k[1].toLowerCase()), tag: 'Ilustrasi dalaman' });
      });
    }
    return slides;
  }
  function openHouse(ref) {
    var h = HOUSES.filter(function (x) { return x.ref === ref; })[0];
    if (!h) return;
    Track.event('house_view', { ref: h.ref, name: h.name, concept: h.concept });
    var html = '<div class="m-body">' + sliderHTML(houseSlides(h)) +
      '<div class="m-content">' +
        '<div class="m-title"><div style="display:flex;gap:6px;flex-wrap:wrap">' + (h.sample ? '<span class="tag tag-sample">Data contoh</span>' : '') + '<span class="tag tag-render">' + esc(h.ref) + '</span></div><span class="house-concept">' + esc(h.concept) + '</span><h2 id="m-title">' + esc(h.name) + '</h2></div>' +
        (h.summary ? '<p style="color:var(--muted)">' + esc(h.summary) + '</p>' : '') +
        '<div class="m-specs">' +
          '<div><span>Saiz</span><b>' + num(h.sizeSqft) + ' kps</b></div>' +
          '<div><span>Bilik tidur</span><b>' + h.bedrooms + '</b></div>' +
          '<div><span>Bilik air</span><b>' + h.bathrooms + '</b></div>' +
          '<div><span>Tingkat</span><b>' + ((h.storeys || 1) >= 2 ? 'Dua tingkat' : 'Setingkat') + '</b></div>' +
          '<div><span>Lokasi</span><b>' + esc(h.location || '-') + '</b></div>' +
          '<div><span>Harga</span><b>' + priceText(h) + '</b></div>' +
        '</div>' +
        (h.price ? '' : '<p class="disclaimer light">Harga tidak dipaparkan kerana kos binaan bergantung pada lokasi, keadaan tapak, reka bentuk dan spesifikasi. Team BIE boleh terangkan semasa consultation.</p>') +
        (h.sample ? '<p class="hint">Rekaan ini ialah data contoh untuk demonstrasi laman, bukan projek atau tawaran sebenar BIE.</p>' : '') +
        '<div class="m-actions">' + waAnchor(houseWaMsg(h), 'Tanya Tentang ' + h.ref, 'house_detail:' + h.ref, 'btn-wa') +
          '<button type="button" class="btn btn-ghost" data-consult-ref="' + esc(h.ref) + '">Tempah Consultation</button></div>' +
      '</div></div>';
    openModal(html);
  }

  /* ------------------------------------------------------------------
     KALKULATOR BAJET
     ------------------------------------------------------------------ */
  function opt(v, l, sel) { return '<option value="' + esc(v) + '"' + (sel ? ' selected' : '') + '>' + esc(l || v) + '</option>'; }
  function renderPlanner() {
    var el = $('#kalkulator');
    el.innerHTML = '<div class="wrap">' +
      '<div class="s-head split"><span class="eyebrow">Kalkulator Bajet</span><h2>Susun bajet awal rumah anda.</h2><p>Masukkan bajet dan saiz rumah yang anda bayangkan. Kalkulator ini membahagikan bajet anda dengan saiz rumah untuk menunjukkan peruntukan setiap kaki persegi. Ia bukan sebut harga.</p></div>' +
      '<div class="planner">' +
        '<form class="planner-form" id="planner" novalidate>' +
          '<div class="field" data-f="budget"><label for="p-budget">Anggaran bajet pembinaan <span class="req">*</span></label><div class="affix"><span class="pre">RM</span><input class="input" id="p-budget" name="budget" inputmode="numeric" autocomplete="off" placeholder="cth: 300,000"></div><span class="err" hidden></span></div>' +
          '<div class="field" data-f="size"><label for="p-size">Saiz rumah pilihan <span class="req">*</span></label><div class="affix"><input class="input suffix" id="p-size" name="size" inputmode="numeric" autocomplete="off" placeholder="cth: 1,800"><span class="suf">kps</span></div><span class="hint">kps = kaki persegi (sq ft) keluasan binaan</span><span class="err" hidden></span></div>' +
          '<div class="grid-2">' +
            '<div class="field"><label for="p-beds">Bilik tidur</label><select class="select" id="p-beds">' + [2, 3, 4, 5, 6].map(function (n) { return opt(n, n === 6 ? '6 atau lebih' : n + ' bilik', n === 3); }).join('') + '</select></div>' +
            '<div class="field"><label for="p-baths">Bilik air</label><select class="select" id="p-baths">' + [1, 2, 3, 4, 5].map(function (n) { return opt(n, n === 5 ? '5 atau lebih' : n + ' bilik air', n === 2); }).join('') + '</select></div>' +
          '</div>' +
          '<div class="field"><label for="p-concept">Konsep rumah pilihan</label><select class="select" id="p-concept">' + CONCEPTS.map(function (c) { return opt(c); }).join('') + opt('Belum pasti', '', true) + '</select></div>' +
          '<button class="btn btn-primary btn-block" type="submit">Kira Ringkasan Bajet</button>' +
        '</form>' +
        '<div class="planner-out" id="planner-out" aria-live="polite"></div>' +
      '</div></div>';
    var form = $('#planner');
    ['#p-budget', '#p-size'].forEach(function (s) {
      var i = $(s);
      i.addEventListener('blur', function () { var d = digits(i.value); i.value = d ? num(+d) : ''; });
      i.addEventListener('input', function () { if (calcDone) calc(false); });
    });
    ['#p-beds', '#p-baths', '#p-concept'].forEach(function (s) { $(s).addEventListener('change', function () { if (calcDone) calc(false); }); });
    form.addEventListener('submit', function (e) { e.preventDefault(); calc(true); });
    $('#planner-out').addEventListener('click', function (e) {
      var b = e.target.closest('[data-see-size]');
      if (b) { setFilters({ size: b.dataset.seeSize, beds: 'all', concept: 'all' }); scrollToId('koleksi'); }
    });
    drawPlannerEmpty();
  }
  var calcDone = false;
  function drawPlannerEmpty() {
    $('#planner-out').innerHTML = '<span class="out-label">Ringkasan perancangan</span>' +
      '<div class="out-empty">' + ICON.calc + '<p>Isi bajet dan saiz rumah, kemudian tekan <b>Kira Ringkasan Bajet</b>. Ringkasan pilihan anda dan peruntukan bajet setiap kaki persegi akan dipaparkan di sini.</p></div>' +
      '<p class="disclaimer">' + esc(DISCLAIMER) + '</p>';
  }
  var DISCLAIMER = 'Maklumat ini adalah untuk tujuan perancangan awal sahaja. Kos binaan sebenar tertakluk kepada lokasi, keadaan tapak, reka bentuk dan spesifikasi rumah.';
  function fieldErr(name, msg, scope) {
    var f = $('[data-f="' + name + '"]', scope);
    if (!f) return;
    f.classList.toggle('invalid', !!msg);
    var e = $('.err', f); if (e) { e.hidden = !msg; e.textContent = msg || ''; }
    var inp = $('input,select,textarea', f); if (inp) inp.setAttribute('aria-invalid', msg ? 'true' : 'false');
  }
  function calc(submitted) {
    var form = $('#planner');
    var budget = +digits($('#p-budget').value), size = +digits($('#p-size').value);
    var ok = true;
    var bErr = !budget ? 'Sila masukkan anggaran bajet.' : budget < 10000 ? 'Bajet kelihatan terlalu rendah. Semak semula jumlahnya.' : '';
    var sErr = !size ? 'Sila masukkan saiz rumah.' : size < 300 ? 'Saiz minimum ialah 300 kps.' : size > 20000 ? 'Saiz melebihi 20,000 kps. Semak semula.' : '';
    if (submitted || calcDone) { fieldErr('budget', bErr, form); fieldErr('size', sErr, form); }
    if (bErr || sErr) {
      ok = false;
      if (submitted) { (bErr ? $('#p-budget') : $('#p-size')).focus(); }
      if (!calcDone) return;
      drawPlannerEmpty(); calcDone = false; return;
    }
    var perSq = budget / size;
    var beds = $('#p-beds'), baths = $('#p-baths'), concept = $('#p-concept').value;
    var bedsL = beds.options[beds.selectedIndex].text, bathsL = baths.options[baths.selectedIndex].text;
    var bucket = sizeBucket(size);
    var summaryMsg = 'Hi BIE, ini ringkasan perancangan awal rumah saya dari Kalkulator Bajet BIE Digital Showroom:\n\n' +
      '• Anggaran bajet: ' + rm(budget) + '\n• Saiz rumah pilihan: ' + num(size) + ' kps\n• Bilik tidur: ' + bedsL + '\n• Bilik air: ' + bathsL + '\n• Konsep: ' + concept + '\n• Peruntukan bajet: ' + rm(perSq) + ' sekaki persegi\n\nSaya ingin berbincang lebih lanjut dengan team BIE.';
    $('#planner-out').innerHTML = '<span class="out-label">Peruntukan bajet per kaki persegi</span>' +
      '<div class="out-figure">' + rm(perSq) + '<small>/ kps</small></div>' +
      '<p class="out-formula">' + rm(budget) + ' ÷ ' + num(size) + ' kps</p>' +
      '<ul class="out-list">' +
        '<li><span>Anggaran bajet</span><b>' + rm(budget) + '</b></li>' +
        '<li><span>Saiz rumah</span><b>' + num(size) + ' kps</b></li>' +
        '<li><span>Bilik tidur</span><b>' + esc(bedsL) + '</b></li>' +
        '<li><span>Bilik air</span><b>' + esc(bathsL) + '</b></li>' +
        '<li><span>Konsep</span><b>' + esc(concept) + '</b></li>' +
      '</ul>' +
      '<p class="disclaimer">' + esc(DISCLAIMER) + '</p>' +
      '<div class="out-actions">' + waAnchor(summaryMsg, 'Hantar Ringkasan ke WhatsApp BIE', 'budget_planner', 'btn-wa btn-block') +
      '<button type="button" class="btn btn-outline-light btn-block" data-see-size="' + bucket + '">Lihat rekaan sekitar saiz ini</button></div>';
    if (submitted) Track.event('budget_planner_complete', { budget: budget, size_sqft: size, per_sqft: Math.round(perSq), bedrooms: bedsL, concept: concept });
    calcDone = true;
  }

  /* ------------------------------------------------------------------
     HOME READINESS TEST
     ------------------------------------------------------------------ */
  var QUIZ = [
    { k: 'land', q: 'Adakah anda sudah memiliki tanah untuk membina rumah?', h: 'Status tanah ialah perkara pertama yang biasanya disemak.', o: [['Ya, tanah atas nama saya sendiri', 3], ['Tanah keluarga / pusaka', 2], ['Dalam proses pembelian atau pindah milik', 1], ['Belum ada tanah', 0]] },
    { k: 'loc', q: 'Sejauh mana anda tahu tentang lokasi tanah tersebut?', h: 'Lokasi mempengaruhi akses tapak dan perancangan.', o: [['Saya tahu alamat atau nombor lot tanah', 2], ['Saya tahu kawasan, tetapi belum ada butiran lot', 1], ['Belum pasti', 0]] },
    { k: 'budget', q: 'Adakah anda sudah ada anggaran bajet pembinaan?', h: 'Tidak perlu tepat. Gambaran awal sudah membantu.', o: [['Ya, saya ada anggaran yang jelas', 2], ['Ada gambaran kasar', 1], ['Belum fikirkan lagi', 0]] },
    { k: 'fin', q: 'Bagaimana anda merancang untuk membiayai pembinaan?', h: 'Pilih yang paling hampir dengan situasi anda.', o: [['Tunai / simpanan sendiri', 2], ['Pinjaman (bank / LPPSA), kelayakan sudah disemak', 2], ['Pinjaman, tetapi belum semak kelayakan', 1], ['Belum pasti', 0]] },
    { k: 'size', q: 'Berapakah saiz rumah yang anda bayangkan?', h: 'Anggaran keluasan binaan dalam kaki persegi (kps).', o: [['Bawah 1,500 kps', 2], ['1,500 – 2,500 kps', 2], ['Melebihi 2,500 kps', 2], ['Belum pasti', 0]] },
    { k: 'time', q: 'Bila anda ingin mula membina?', h: 'Anggaran masa membantu menyusun langkah seterusnya.', o: [['Dalam 6 bulan', 2], ['6 hingga 12 bulan', 2], ['Lebih daripada setahun', 1], ['Belum tetapkan', 0]] },
    { k: 'consult', q: 'Adakah anda bersedia untuk sesi consultation?', h: 'Sesi untuk berbincang keperluan anda dengan team BIE.', o: [['Ya, secepat mungkin', 2], ['Ya, selepas saya kumpul sedikit maklumat', 1], ['Belum, saya masih meninjau', 0]] }
  ];
  var RESULTS = {
    prep: { t: 'Fasa Persediaan Awal', i: 0, d: 'Anda berada di peringkat awal. Itu titik permulaan yang baik. Beberapa perkara asas perlu dikenal pasti dahulu sebelum merancang reka bentuk rumah.' },
    plan: { t: 'Fasa Perancangan Rumah', i: 1, d: 'Asas anda sudah ada. Langkah seterusnya ialah memperincikan bajet, saiz rumah dan cara pembiayaan supaya perbincangan lebih berfokus.' },
    ready: { t: 'Bersedia Untuk Consultation', i: 2, d: 'Maklumat asas anda kelihatan lengkap. Sesi consultation boleh membantu anda menyemak pilihan reka bentuk dan langkah seterusnya bersama team BIE.' }
  };
  var qs = { step: 0, ans: {} };
  function renderQuiz() {
    $('#ujian').innerHTML = '<div class="wrap">' +
      '<div class="s-head split"><span class="eyebrow">Home Readiness Test</span><h2>Sejauh mana anda bersedia untuk bina rumah?</h2><p>Jawab 7 soalan ringkas, kurang dari 2 minit. Anda akan dapat cadangan langkah seterusnya berdasarkan jawapan anda.</p></div>' +
      '<div class="quiz" id="quiz"></div></div>';
    $('#quiz').addEventListener('click', function (e) {
      var o = e.target.closest('[data-opt]');
      if (o) {
        var q = QUIZ[qs.step];
        qs.ans[q.k] = +o.dataset.opt;
        $$('[data-opt]', $('#quiz')).forEach(function (b) { b.setAttribute('aria-checked', String(b === o)); });
        setTimeout(function () { qs.step++; drawQuiz(true); }, 180);
        return;
      }
      if (e.target.closest('[data-qback]')) { qs.step = Math.max(0, qs.step - 1); drawQuiz(true); return; }
      if (e.target.closest('[data-qrestart]')) { qs = { step: 0, ans: {} }; drawQuiz(true); return; }
      var go = e.target.closest('[data-qgo]');
      if (go) scrollToId(go.dataset.qgo);
    });
    drawQuiz(false);
  }
  function drawQuiz(focus) {
    var box = $('#quiz');
    if (qs.step >= QUIZ.length) { drawResult(focus); return; }
    var q = QUIZ[qs.step], sel = qs.ans[q.k];
    var pct = Math.round((qs.step / QUIZ.length) * 100);
    box.innerHTML = '<div class="q-progress"><div class="q-progress-top"><span>Soalan ' + (qs.step + 1) + ' daripada ' + QUIZ.length + '</span><span>' + pct + '%</span></div>' +
      '<div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="' + QUIZ.length + '" aria-valuenow="' + qs.step + '" aria-label="Kemajuan ujian"><i style="width:' + pct + '%"></i></div></div>' +
      '<h3 class="q-title" id="q-title" tabindex="-1">' + esc(q.q) + '</h3><p class="q-help">' + esc(q.h) + '</p>' +
      '<div class="q-opts" role="radiogroup" aria-labelledby="q-title">' + q.o.map(function (o, i) {
        return '<button type="button" class="q-opt" role="radio" data-opt="' + i + '" aria-checked="' + (sel === i) + '"><i></i><span>' + esc(o[0]) + '</span></button>';
      }).join('') + '</div>' +
      '<div class="q-nav">' + (qs.step > 0 ? '<button type="button" class="link-btn" data-qback>← Kembali</button>' : '<span></span>') + '<span class="hint">Pilih satu jawapan</span></div>';
    if (focus) $('#q-title').focus({ preventScroll: true });
  }
  function drawResult(focus) {
    var A_ = qs.ans, score = 0, steps = [];
    function pts(k) { var q = QUIZ.filter(function (x) { return x.k === k; })[0]; return q.o[A_[k]][1]; }
    function label(k) { var q = QUIZ.filter(function (x) { return x.k === k; })[0]; return q.o[A_[k]][0]; }
    QUIZ.forEach(function (q) { score += pts(q.k); });
    var land = pts('land');
    var key = land === 0 ? 'prep' : (score >= 12 && land >= 2 && pts('consult') >= 1) ? 'ready' : score >= 7 ? 'plan' : 'prep';
    var R = RESULTS[key];
    if (land === 0) steps.push(['Kenal pasti tanah yang akan digunakan dan semak status hakmilik sebelum merancang reka bentuk rumah.']);
    else if (land === 1) steps.push(['Lengkapkan urusan pembelian atau pindah milik tanah. Dokumen tanah yang jelas memudahkan perancangan pembinaan.']);
    else if (land === 2) steps.push(['Semak status geran dan persetujuan waris bagi tanah keluarga atau pusaka. Bawa salinan dokumen tanah semasa consultation.']);
    if (pts('loc') < 2) steps.push(['Dapatkan alamat atau nombor lot tanah. Maklumat ini membantu team menilai lokasi dan akses tapak.']);
    if (pts('budget') < 2) steps.push(['Susun anggaran awal dengan Kalkulator Bajet.', 'kalkulator', 'Buka Kalkulator Bajet']);
    if (A_.fin === 3) steps.push(['Tentukan cara pembiayaan: tunai, pinjaman atau gabungan kedua-duanya.']);
    else if (pts('fin') === 1) steps.push(['Semak kelayakan pembiayaan dengan pihak bank atau LPPSA lebih awal supaya bajet lebih realistik.']);
    if (pts('size') === 0) steps.push(['Terokai Koleksi Rumah untuk mendapatkan gambaran saiz dan susun atur yang sesuai dengan keluarga anda.', 'koleksi', 'Lihat Koleksi Rumah']);
    if (pts('time') === 0) steps.push(['Tetapkan anggaran bila anda mahu mula membina supaya perancangan lebih teratur.']);
    if (key === 'ready' && pts('budget') === 2) steps.push(['Sediakan ringkasan bajet dengan Kalkulator Bajet untuk dibawa semasa perbincangan.', 'kalkulator', 'Buka Kalkulator Bajet']);
    if (key === 'ready') steps.push(['Sediakan salinan dokumen tanah dan senarai keperluan keluarga, kemudian tempah sesi consultation.', 'consultation', 'Isi Borang Consultation']);
    else if (pts('consult') === 0) steps.push(['Simpan pautan laman ini. Bila anda sudah bersedia, team BIE sedia berbincang.']);
    else steps.push(['Bila maklumat asas sudah lengkap, tempah sesi consultation untuk berbincang dengan team BIE.', 'consultation', 'Isi Borang Consultation']);

    var msg = 'Hi BIE, saya baru selesai Home Readiness Test di BIE Digital Showroom.\n\nKeputusan: ' + R.t + '\n\nJawapan saya:\n' +
      QUIZ.map(function (q) { return '• ' + q.q + '\n  ' + label(q.k); }).join('\n') + '\n\nSaya ingin berbincang lebih lanjut tentang langkah seterusnya.';
    Track.event('readiness_test_complete', { result: R.t, score: score });

    $('#quiz').innerHTML = '<div class="q-progress"><div class="q-progress-top"><span>Selesai</span><span>100%</span></div><div class="bar"><i style="width:100%"></i></div></div>' +
      '<div style="display:grid;gap:16px">' +
        '<span class="eyebrow">Keputusan anda</span>' +
        '<h3 class="result-title" id="q-result" tabindex="-1">' + esc(R.t) + '</h3>' +
        '<div class="phase" aria-hidden="true">' + ['prep', 'plan', 'ready'].map(function (k, i) { return '<div class="' + (i <= R.i ? 'on' : '') + (i === R.i ? ' now' : '') + '">' + RESULTS[k].t + '</div>'; }).join('') + '</div>' +
        '<p style="color:var(--muted)">' + esc(R.d) + '</p>' +
        '<h4 style="font-size:16px;margin-top:4px">Langkah seterusnya yang dicadangkan</h4>' +
        '<ol class="steps-list">' + steps.map(function (s) { return '<li><div>' + esc(s[0]) + (s[1] ? '<br><button type="button" class="link-btn" data-qgo="' + s[1] + '">' + esc(s[2]) + ' →</button>' : '') + '</div></li>'; }).join('') + '</ol>' +
        '<p class="disclaimer light">Keputusan ini ialah panduan umum berdasarkan jawapan anda. Ia bukan pengesahan kelayakan pembinaan atau pembiayaan.</p>' +
        '<div class="result-actions">' + waAnchor(msg, 'Bincang Keputusan di WhatsApp', 'readiness_test', 'btn-wa') + '<button type="button" class="btn btn-ghost" data-qrestart>Mula Semula</button></div>' +
      '</div>';
    if (focus) $('#q-result').focus({ preventScroll: true });
    var top = $('#quiz').getBoundingClientRect().top;
    if (top < 0) $('#quiz').scrollIntoView({ block: 'start' });
  }

  /* ------------------------------------------------------------------
     GALERI PROJEK SIAP
     ------------------------------------------------------------------ */
  var PROJECTS = (C.projects || []).filter(Boolean);
  function typeTag(p) { return p.type === 'actual' ? '<span class="tag tag-actual">Foto projek sebenar</span>' : '<span class="tag tag-render">Render konsep</span>'; }
  function baHTML(p, idx) {
    var before = p.beforeImage ? imgTag(p.beforeImage, 'Sebelum: ' + p.title) : landSVG('Ilustrasi tanah sebelum pembinaan');
    var after = p.afterImage ? imgTag(p.afterImage, 'Selepas: ' + p.title) : (p.exterior ? imgTag(p.exterior, 'Selepas: ' + p.title) : houseSVG(p.art, 'Ilustrasi rumah selepas pembinaan'));
    return '<div class="ba" style="--pos:50%"><div class="after">' + after + '</div><div class="before">' + before + '</div>' +
      '<input type="range" min="0" max="100" value="50" aria-label="Seret untuk banding sebelum dan selepas" id="ba-' + idx + '"><span class="handle"></span>' +
      '<span class="lbl l tag tag-dark">Sebelum</span><span class="lbl r tag tag-dark">Selepas</span></div>';
  }
  function initBA(root) {
    if (!root) return;
    var r = $('input[type="range"]', root);
    var set = function () { root.style.setProperty('--pos', r.value + '%'); };
    r.addEventListener('input', set); set();
  }
  function renderGallery() {
    var el = $('#projek');
    var hasActual = PROJECTS.some(function (p) { return p.type === 'actual' && !p.sample; });
    el.innerHTML = '<div class="wrap">' +
      '<div class="s-head split"><span class="eyebrow">Projek Siap</span><h2>Dari tanah kosong ke rumah keluarga.</h2><p>Galeri rumah yang telah disiapkan, termasuk gambar luaran, dalaman dan perbandingan sebelum dan selepas.</p></div>' +
      '<div class="legend"><span>Label gambar:</span><span class="tag tag-actual">Foto projek sebenar</span><span class="tag tag-render">Render konsep</span>' + (!hasActual ? '<span class="ph">Untuk dikemaskini: foto projek sebenar BIE belum dimasukkan</span>' : '') + '</div>' +
      (PROJECTS.length ? '<div class="ba-wrap reveal">' + baHTML(PROJECTS[0], 'main') +
        '<div class="ba-cap"><span>Seret penanda untuk melihat sebelum dan selepas.</span><span>' + (PROJECTS[0].beforeImage ? esc(PROJECTS[0].title) : 'Ilustrasi contoh') + '</span></div></div>' : '') +
      (PROJECTS.length ? '<div class="proj-grid">' + PROJECTS.map(function (p, i) {
        var media = p.exterior ? imgTag(p.exterior, p.title) : houseSVG(p.art, 'Ruang foto ' + p.title);
        return '<button type="button" class="proj reveal" data-proj="' + i + '"><span class="proj-media">' + media + '<span class="tl">' + (p.sample ? '<span class="tag tag-sample">Contoh</span>' : '') + typeTag(p) + '</span></span>' +
          '<h3>' + esc(p.title) + '</h3><p>' + rich(p.location) + (p.year ? ' · ' + esc(p.year) : '') + '</p><span class="more">Lihat projek →</span></button>';
      }).join('') + '</div>'
      : '<div class="empty"><h3>Galeri sedang disediakan</h3><p>Foto projek siap akan dipaparkan di sini.</p></div>') +
      '</div>';
    initBA($('.ba', el));
    el.addEventListener('click', function (e) { var b = e.target.closest('[data-proj]'); if (b) openProject(+b.dataset.proj); });
  }
  function openProject(i) {
    var p = PROJECTS[i]; if (!p) return;
    var slides = [];
    var tagTxt = p.type === 'actual' ? 'Foto projek sebenar' : 'Render konsep';
    var tagCls = p.type === 'actual' ? 'tag-actual' : 'tag-render';
    slides.push(p.exterior ? { label: 'Luaran', html: imgTag(p.exterior, p.title), tag: tagTxt, tagCls: tagCls } : { label: 'Luaran', html: houseSVG(p.art, 'Ruang foto luaran'), tag: 'Ruang foto · ilustrasi' });
    if (p.interiors && p.interiors.length) p.interiors.forEach(function (src, j) { slides.push({ label: 'Dalaman ' + (j + 1), html: imgTag(src, p.title + ' dalaman ' + (j + 1)), tag: tagTxt, tagCls: tagCls }); });
    else [['living', 'Ruang tamu'], ['bedroom', 'Bilik tidur']].forEach(function (k) { slides.push({ label: k[1], html: interiorSVG(k[0], 'Ruang foto ' + k[1]), tag: 'Ruang foto · ilustrasi' }); });
    var video = validUrl(p.videoUrl) ? '<a class="btn btn-ghost" href="' + esc(p.videoUrl) + '" target="_blank" rel="noopener">' + ICON.play + '<span>Tonton House Tour</span></a>' : '';
    openModal('<div class="m-body">' + sliderHTML(slides) +
      '<div class="m-content"><div class="m-title"><div style="display:flex;gap:6px;flex-wrap:wrap">' + (p.sample ? '<span class="tag tag-sample">Contoh</span>' : '') + typeTag(p) + '</div><h2 id="m-title">' + esc(p.title) + '</h2></div>' +
        '<p style="color:var(--muted)">' + rich(p.details) + '</p>' +
        '<div class="m-specs"><div><span>Lokasi</span><b>' + rich(p.location || '-') + '</b></div><div><span>Tahun siap</span><b>' + (p.year ? esc(p.year) : '<span class="ph">Untuk dikemaskini</span>') + '</b></div></div>' +
        '<h3 style="font-size:16px">Sebelum &amp; selepas</h3>' + baHTML(p, 'm') +
        '<div class="m-actions">' + video + waAnchor('Hi BIE, saya melihat galeri projek "' + plain(p.title) + '" di BIE Digital Showroom dan ingin tahu lebih lanjut.', 'Tanya Team BIE', 'project:' + plain(p.title), 'btn-wa') + '</div>' +
      '</div></div>');
  }

  /* ------------------------------------------------------------------
     PROSES BINA RUMAH
     ------------------------------------------------------------------ */
  function renderProcess() {
    var P = C.process || [];
    $('#proses').innerHTML = '<div class="wrap"><div class="process-grid">' +
      '<div class="s-head"><span class="eyebrow">Proses Bina Rumah</span><h2>Perjalanan anda bersama BIE, langkah demi langkah.</h2><p>Gambaran umum perjalanan pelanggan dari sesi pertama hingga rumah diserahkan. Butiran setiap peringkat diterangkan semasa consultation.</p>' +
        '<div><a class="btn btn-primary" href="#consultation" data-go="consultation">Mulakan dengan Consultation</a></div></div>' +
      '<div>' + (P.length ? '<ol class="timeline">' + P.map(function (s, i) {
        return '<li class="reveal"><span class="t-num">' + String(i + 1).padStart(2, '0') + '</span><div><h3>' + esc(s.title) + '</h3><p>' + rich(s.text) + '</p></div></li>';
      }).join('') + '</ol><p class="note">Tempoh, terma bayaran dan butiran setiap peringkat bergantung pada projek dan akan dijelaskan oleh team BIE.</p>'
        : '<div class="empty"><p>Maklumat proses akan dikemaskini.</p></div>') + '</div>' +
      '</div></div>';
  }

  /* ------------------------------------------------------------------
     BORANG CONSULTATION
     ------------------------------------------------------------------ */
  function renderForm() {
    var FC = C.form || {};
    function sel(id, name, arr, req, ph) { return '<select class="select" id="' + id + '" name="' + name + '"' + (req ? ' required' : '') + '><option value="">' + esc(ph || 'Pilih') + '</option>' + (arr || []).map(function (v) { return opt(v); }).join('') + '</select>'; }
    function lab(id, t, req) { return '<label for="' + id + '">' + esc(t) + (req ? ' <span class="req">*</span>' : ' <span class="opt">(pilihan)</span>') + '</label>'; }
    $('#consultation').innerHTML = '<div class="wrap"><div class="consult-grid">' +
      '<div class="consult-aside"><div class="s-head" style="margin-bottom:0"><span class="eyebrow">Tempah Consultation</span><h2>Ceritakan tentang tanah dan rumah impian anda.</h2><p>Isi borang ringkas ini. Jawapan anda akan disusun menjadi mesej WhatsApp untuk dihantar kepada team BIE.</p></div>' +
        '<ul>' +
          '<li>' + ICON.doc + '<span>Ruangan bertanda <span class="req">*</span> wajib diisi.</span></li>' +
          '<li>' + ICON.wa + '<span>Mesej hanya dihantar apabila anda menekan <b>Hantar</b> dalam WhatsApp.</span></li>' +
          '<li>' + ICON.shield + '<span>Laman ini tidak menyimpan maklumat anda.</span></li>' +
          '<li>' + ICON.cal + '<span>Masa sesi akan disahkan oleh team BIE selepas mereka menghubungi anda.</span></li>' +
        '</ul></div>' +
      '<div><form class="form-card" id="cform" novalidate>' +
        '<div class="alert err-box" id="cf-alert" hidden role="alert">' + ICON.info + '<span></span></div>' +
        '<div class="grid-2">' +
          '<div class="field" data-f="name">' + lab('cf-name', 'Nama', true) + '<input class="input" id="cf-name" name="name" autocomplete="name" required maxlength="80"><span class="err" hidden></span></div>' +
          '<div class="field" data-f="phone">' + lab('cf-phone', 'Nombor telefon', true) + '<input class="input" id="cf-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="cth: 012-345 6789" required maxlength="20"><span class="err" hidden></span></div>' +
        '</div>' +
        '<div class="grid-2">' +
          '<div class="field" data-f="land">' + lab('cf-land', 'Status pemilikan tanah', true) + sel('cf-land', 'land', FC.landStatus, true) + '<span class="err" hidden></span></div>' +
          '<div class="field" data-f="loc">' + lab('cf-loc', 'Lokasi tanah', true) + '<input class="input" id="cf-loc" name="loc" placeholder="Daerah, negeri" required maxlength="120"><span class="err" hidden></span></div>' +
        '</div>' +
        '<div class="grid-2">' +
          '<div class="field" data-f="budget">' + lab('cf-budget', 'Anggaran bajet', false) + sel('cf-budget', 'budget', FC.budgets) + '</div>' +
          '<div class="field" data-f="pay">' + lab('cf-pay', 'Cara bayaran', false) + sel('cf-pay', 'pay', FC.payment) + '</div>' +
        '</div>' +
        '<div class="grid-2">' +
          '<div class="field" data-f="rooms">' + lab('cf-rooms', 'Jumlah bilik yang diinginkan', false) + sel('cf-rooms', 'rooms', FC.rooms) + '</div>' +
          '<div class="field" data-f="time">' + lab('cf-time', 'Waktu yang sesuai', false) + sel('cf-time', 'time', FC.times) + '</div>' +
        '</div>' +
        '<fieldset class="field" data-f="session"><legend>Pilihan sesi consultation <span class="req">*</span></legend><div class="radio-cards">' +
          (FC.sessions || []).map(function (s, i) { return '<label class="radio-card"><input type="radio" name="session" value="' + esc(s) + '"' + (i === 0 ? ' id="cf-session"' : '') + '><span>' + esc(s) + '</span></label>'; }).join('') +
        '</div><span class="err" hidden></span></fieldset>' +
        '<div class="field" data-f="notes">' + lab('cf-notes', 'Maklumat tambahan', false) + '<textarea class="textarea" id="cf-notes" name="notes" maxlength="600" placeholder="cth: Rekaan yang diminati, keperluan keluarga, soalan anda"></textarea></div>' +
        '<label class="consent" data-f="consent"><input type="checkbox" id="cf-consent" name="consent"><span>Saya bersetuju maklumat di atas dikongsi dengan team Bina Impian Empire melalui WhatsApp apabila saya meneruskan penghantaran mesej. Saya faham laman ini tidak menyimpan maklumat saya. <span class="req">*</span></span></label>' +
        '<button class="btn btn-primary btn-block" type="submit">' + ICON.wa + '<span>Sediakan Mesej WhatsApp</span></button>' +
      '</form><div id="cf-done" hidden></div></div>' +
      '</div></div>';
    $('#cform').addEventListener('submit', submitForm);
    $('#cform').addEventListener('input', function (e) {
      var f = e.target.closest('[data-f]'); if (f && f.classList.contains('invalid')) validateForm(false);
    });
    $('#cform').addEventListener('change', function (e) {
      var f = e.target.closest('[data-f]'); if (f && f.classList.contains('invalid')) validateForm(false);
    });
    $('#cf-done').addEventListener('click', function (e) {
      if (e.target.closest('[data-edit]')) { $('#cf-done').hidden = true; $('#cform').hidden = false; $('#cf-name').focus(); }
      if (e.target.closest('[data-copy]')) copyText($('#cf-msg').textContent, 'Mesej disalin');
    });
  }
  function formVals() {
    var f = $('#cform');
    var g = function (n) { var el = f.elements[n]; return el ? String(el.value || '').trim() : ''; };
    var ses = f.querySelector('input[name="session"]:checked');
    return { name: g('name'), phone: g('phone'), land: g('land'), loc: g('loc'), budget: g('budget'), pay: g('pay'), rooms: g('rooms'), time: g('time'), session: ses ? ses.value : '', notes: g('notes'), consent: $('#cf-consent').checked };
  }
  function validPhone(p) { var d = digits(p); return /^(?:60|0)1\d{8,9}$/.test(d) || /^(?:60|0)[3-9]\d{7,8}$/.test(d); }
  function validateForm(show) {
    var v = formVals(), f = $('#cform'), errs = {};
    if (!v.name || v.name.length < 2) errs.name = 'Sila masukkan nama anda.';
    if (!v.phone) errs.phone = 'Sila masukkan nombor telefon.';
    else if (!validPhone(v.phone)) errs.phone = 'Nombor telefon tidak sah. Contoh: 012-345 6789';
    if (!v.land) errs.land = 'Sila pilih status pemilikan tanah.';
    if (!v.loc) errs.loc = 'Sila nyatakan lokasi tanah (daerah, negeri).';
    if (!v.session) errs.session = 'Sila pilih satu sesi consultation.';
    ['name', 'phone', 'land', 'loc', 'session'].forEach(function (k) { fieldErr(k, errs[k], f); });
    $('[data-f="consent"]', f).classList.toggle('invalid', !v.consent);
    if (!v.consent) errs.consent = 'Sila tandakan kotak persetujuan untuk meneruskan.';
    var n = Object.keys(errs).length, al = $('#cf-alert');
    if (show || !al.hidden) {
      al.hidden = !n;
      $('span', al).textContent = n ? (n === 1 ? errs[Object.keys(errs)[0]] : 'Terdapat ' + n + ' ruangan yang perlu dilengkapkan.') : '';
    }
    return { ok: !n, v: v, errs: errs };
  }
  function submitForm(e) {
    e.preventDefault();
    var r = validateForm(true);
    if (!r.ok) {
      var first = Object.keys(r.errs)[0];
      var target = first === 'consent' ? $('#cf-consent') : first === 'session' ? $('#cf-session') : $('[data-f="' + first + '"] input, [data-f="' + first + '"] select');
      if (target) { target.focus({ preventScroll: true }); target.scrollIntoView({ block: 'center' }); }
      return;
    }
    var v = r.v;
    var lines = [
      ['Nama', v.name], ['No. telefon', v.phone], ['Status tanah', v.land], ['Lokasi tanah', v.loc],
      ['Anggaran bajet', v.budget], ['Cara bayaran', v.pay], ['Jumlah bilik', v.rooms],
      ['Sesi pilihan', v.session], ['Waktu sesuai', v.time], ['Maklumat tambahan', v.notes]
    ].filter(function (l) { return l[1]; });
    var msg = 'Hi BIE, saya ingin menempah sesi consultation.\n\n' + lines.map(function (l) { return '*' + l[0] + ':* ' + l[1]; }).join('\n') + '\n\n(Dihantar melalui BIE Digital Showroom)';
    Track.event('consultation_form_complete', { land_status: v.land, session: v.session, budget: v.budget || 'tidak dinyatakan' });
    var href = waLink(msg);
    $('#cform').hidden = true;
    var done = $('#cf-done');
    done.hidden = false;
    done.innerHTML = '<div class="form-card form-summary">' +
      '<span class="eyebrow">Langkah terakhir</span>' +
      '<h3 style="font-size:22px" id="cf-done-h" tabindex="-1">Mesej anda sudah siap.</h3>' +
      '<p style="color:var(--muted)">Tekan butang di bawah untuk membuka WhatsApp, kemudian tekan <b>Hantar</b>. Mesej belum dihantar selagi anda tidak menghantarnya dalam WhatsApp.</p>' +
      '<div class="msg-preview" id="cf-msg">' + esc(msg) + '</div>' +
      (href ? '<a class="btn btn-wa btn-block" href="' + esc(href) + '" target="_blank" rel="noopener" data-wa="consultation_form">' + ICON.wa + '<span>Buka WhatsApp &amp; Hantar</span></a>'
        : '<div class="alert err-box">' + ICON.info + '<span>Nombor WhatsApp rasmi belum ditetapkan. Sila salin mesej ini dan hubungi team BIE.</span></div>') +
      '<div class="grid-2"><button type="button" class="btn btn-ghost" data-copy>Salin Mesej</button><button type="button" class="btn btn-ghost" data-edit>Edit Jawapan</button></div>' +
      '<p class="hint">Team BIE akan menghubungi anda untuk mengesahkan masa sesi. Temujanji belum disahkan sehingga team BIE menghubungi anda.</p>' +
      '</div>';
    $('#cf-done-h').focus({ preventScroll: true });
    done.scrollIntoView({ block: 'start', behavior: 'smooth' });
  }
  function prefillConsult(ref) {
    closeModal();
    var notes = $('#cf-notes');
    if ($('#cform').hidden) { $('#cf-done').hidden = true; $('#cform').hidden = false; }
    var line = 'Saya berminat dengan rekaan ' + ref + '.';
    if (notes.value.indexOf(line) === -1) notes.value = (line + ' ' + notes.value).trim();
    scrollToId('consultation');
  }

  /* ------------------------------------------------------------------
     FAQ
     ------------------------------------------------------------------ */
  function renderFAQ() {
    var Q = C.faq || [];
    $('#soalan').innerHTML = '<div class="wrap"><div class="faq-grid">' +
      '<div class="s-head"><span class="eyebrow">Soalan Lazim</span><h2>Soalan yang sering ditanya.</h2><p>Tidak jumpa jawapan yang anda cari? Tanya terus team BIE melalui WhatsApp.</p><div>' + waAnchor('Hi BIE, saya ada soalan tentang pembinaan rumah atas tanah sendiri.', 'Tanya Soalan Lain', 'faq', 'btn-wa') + '</div></div>' +
      '<div class="faq">' + (Q.length ? Q.map(function (f, i) {
        return '<details' + (i === 0 ? ' open' : '') + '><summary><span>' + esc(f.q) + '</span><i aria-hidden="true"></i></summary><div class="ans">' + rich(f.a) + '</div></details>';
      }).join('') : '<div class="empty"><p>Soalan lazim akan dikemaskini.</p></div>') + '</div>' +
      '</div></div>';
  }

  /* ------------------------------------------------------------------
     HUBUNGI & MEDIA SOSIAL
     ------------------------------------------------------------------ */
  function renderContact() {
    var S = C.social || {}, K = C.contact || {};
    var defs = [['instagram', 'Instagram'], ['facebook', 'Facebook'], ['tiktok', 'TikTok'], ['youtube', 'YouTube'], ['threads', 'Threads'], ['website', 'Laman Web Rasmi', 'globe']];
    var links = defs.filter(function (d) { return validUrl(S[d[0]]); });
    var hidden = defs.length - links.length;
    var info = '';
    if (K.officeAddress) info += '<div>' + ICON.pin + '<span>' + esc(K.officeAddress) + '</span></div>';
    if (K.businessHours) info += '<div>' + ICON.clock + '<span>' + esc(K.businessHours) + '</span></div>';
    if (K.email) info += '<div>' + ICON.mail + '<span style="user-select:all">' + esc(K.email) + '</span></div>';
    $('#hubungi').innerHTML = '<div class="wrap">' +
      '<div class="s-head split"><span class="eyebrow">Hubungi Kami</span><h2>Jom bincang rumah impian anda.</h2><p>Hubungi team BIE melalui WhatsApp atau ikuti kami di media sosial untuk melihat projek terkini.</p></div>' +
      '<div class="contact-grid">' +
        '<div class="wa-card">' +
          (WA_NUM ? '<span class="out-label">WhatsApp rasmi</span><div class="wa-num"><b>' + esc(K.whatsappDisplay || ('+' + WA_NUM)) + '</b><button type="button" class="copy-btn" id="copy-wa">Salin nombor</button></div>' +
            waAnchor(K.defaultWhatsappMessage, 'Mula Chat di WhatsApp', 'contact', 'btn-wa btn-block')
            : '<p class="muted-note"><span class="ph">Untuk dikemaskini: nombor WhatsApp rasmi</span></p>') +
          (info ? '<div class="info-list">' + info + '</div>' : '') +
          (validUrl(K.googleMapsUrl) ? '<a class="btn btn-outline-light btn-block" href="' + esc(K.googleMapsUrl) + '" target="_blank" rel="noopener" data-social="google_maps">' + ICON.pin + '<span>Lokasi Pejabat di Google Maps</span></a>' : '') +
        '</div>' +
        '<div>' + (links.length ? '<div class="social-grid">' + links.map(function (d) {
          return '<a class="social-link" href="' + esc(S[d[0]]) + '" target="_blank" rel="noopener" data-social="' + d[0] + '">' + ICON[d[2] || d[0]] + '<span>' + d[1] + '</span></a>';
        }).join('') + '</div>' : '') +
        (C.site && C.site.demoMode && (hidden || !validUrl(K.googleMapsUrl)) ? '<p class="muted-note" style="margin-top:14px">Mod pratonton: ' + hidden + ' pautan media sosial' + (!validUrl(K.googleMapsUrl) ? ', alamat pejabat dan Google Maps' : '') + ' disembunyikan kerana belum diisi dalam config.js. <span class="ph">Untuk dikemaskini</span></p>' : '') +
        '</div>' +
      '</div></div>';
    var cb = $('#copy-wa'); if (cb) cb.addEventListener('click', function () { copyText(K.whatsappDisplay || WA_NUM, 'Nombor WhatsApp disalin'); });
  }

  /* ------------------------------------------------------------------
     NAVIGASI, MENU, BUTANG TERAPUNG
     ------------------------------------------------------------------ */
  function openMenu() {
    var m = $('#mobile-menu'); m.hidden = false;
    document.body.classList.add('menu-open', 'lock');
    $('.menu-btn').setAttribute('aria-expanded', 'true'); $('.menu-btn').setAttribute('aria-label', 'Tutup menu');
    updateFab();
  }
  function closeMenu() {
    var m = $('#mobile-menu'); if (!m || m.hidden) return;
    m.hidden = true;
    document.body.classList.remove('menu-open');
    if ($('#modal').hidden) document.body.classList.remove('lock');
    $('.menu-btn').setAttribute('aria-expanded', 'false'); $('.menu-btn').setAttribute('aria-label', 'Buka menu');
    updateFab();
  }
  var fabHideZone = false, inputFocus = false;
  function updateFab() {
    var f = $('#fab-wa'); if (!f) return;
    var hide = fabHideZone || inputFocus || !$('#modal').hidden || !$('#mobile-menu').hidden;
    f.classList.toggle('hide', hide);
    f.setAttribute('aria-hidden', String(hide)); f.tabIndex = hide ? -1 : 0;
  }

  function bindGlobal() {
    document.addEventListener('click', function (e) {
      var go = e.target.closest('[data-go]');
      if (go) { e.preventDefault(); if (!$('#modal').hidden) closeModal(); scrollToId(go.dataset.go); return; }
      if (e.target.closest('[data-close]')) { closeModal(); return; }
      var cr = e.target.closest('[data-consult-ref]');
      if (cr) { prefillConsult(cr.dataset.consultRef); return; }
      var wa = e.target.closest('[data-wa]');
      if (wa) Track.event('whatsapp_click', { source: wa.dataset.wa });
      var so = e.target.closest('[data-social]');
      if (so) Track.event('social_click', { platform: so.dataset.social });
    });
    $('.menu-btn').addEventListener('click', function () { $('#mobile-menu').hidden ? openMenu() : closeMenu(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { if (!$('#modal').hidden) closeModal(); else closeMenu(); }
      if (!$('#modal').hidden && (e.key === 'ArrowLeft' || e.key === 'ArrowRight') && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) {
        var s = $('#modal .slider'); if (s && s._go) { e.preventDefault(); s._go(e.key === 'ArrowLeft' ? -1 : 1); }
      }
      if (!$('#modal').hidden && e.key === 'Tab') { // perangkap fokus dalam modal
        var f = $$('#modal button, #modal a[href], #modal input, #modal [tabindex="0"]').filter(function (x) { return x.offsetParent !== null; });
        if (!f.length) return;
        if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
      }
    });
    // Header berbayang bila skrol
    var hdr = $('.header');
    var onScroll = function () { hdr.classList.toggle('scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
    // Sembunyi butang WhatsApp terapung semasa menaip (papan kekunci mudah alih)
    document.addEventListener('focusin', function (e) { inputFocus = /INPUT|TEXTAREA|SELECT/.test(e.target.tagName) && e.target.type !== 'range' && e.target.type !== 'checkbox' && e.target.type !== 'radio'; updateFab(); });
    document.addEventListener('focusout', function () { inputFocus = false; setTimeout(updateFab, 50); });

    if ('IntersectionObserver' in window) {
      // Sembunyi butang terapung di bahagian yang sudah ada butang WhatsApp sendiri (supaya tidak menutup kandungan)
      var zones = {};
      var io = new IntersectionObserver(function (en) {
        en.forEach(function (x) { zones[x.target.id] = x.isIntersecting; });
        fabHideZone = !!(zones.kalkulator || zones.ujian || zones.consultation || zones.hubungi);
        updateFab();
      }, { rootMargin: '-35% 0px -35% 0px' });
      ['kalkulator', 'ujian', 'consultation', 'hubungi'].forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
      // Event: katalog dilihat
      var seen = false;
      var io2 = new IntersectionObserver(function (en) {
        if (!seen && en.some(function (x) { return x.isIntersecting; })) { seen = true; Track.event('catalogue_view', { houses: HOUSES.length }); io2.disconnect(); }
      }, { threshold: 0.25 });
      io2.observe($('#koleksi'));
    }
    // Pautan terus, cth: laman.com/#koleksi
    var h = (location.hash || '').replace('#', '');
    if (h && document.getElementById(h)) setTimeout(function () { document.getElementById(h).scrollIntoView(); }, 60);
  }

  /* ------------------------------------------------------------------
     MULA
     ------------------------------------------------------------------ */
  function start() {
    renderShell();
    renderCatalogue();
    renderPlanner();
    renderQuiz();
    renderGallery();
    renderProcess();
    renderForm();
    renderFAQ();
    renderContact();
    bindGlobal();
    Track.init();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
