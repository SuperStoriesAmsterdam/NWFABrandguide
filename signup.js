/* Sign-up forms (participate.html and info-kit*.html).
   The form posts to /api/signup on this site. nginx (deploy/default.conf) forwards it to the
   Airtable automation "Website sign-ups to Aanmeldingen", which adds a row to the table
   Aanmeldingen. A sign-up counts as received only when Airtable answers {"success":true};
   anything else shows an error with a filled-in email, so nothing is lost without notice.
   The access code is never sent. */
(function () {
  var ENDPOINT = '/api/signup';
  var MAIL = 'hello@naturalwinefestival.nl';
  var TEXT = {
    en: { sending: 'sending…', fail: 'your sign-up did not arrive. please send it by email:', link: 'open the filled-in email' },
    fr: { sending: 'envoi…', fail: 'votre inscription n’est pas arrivée. envoyez-la par e-mail :', link: 'ouvrir l’e-mail prérempli' },
    it: { sending: 'invio…', fail: 'la tua iscrizione non è arrivata. inviala via e-mail:', link: 'apri l’e-mail già compilata' },
    pt: { sending: 'a enviar…', fail: 'a sua inscrição não chegou. envie-a por e-mail:', link: 'abrir o e-mail preenchido' }
  };

  function payload(d) {
    return {
      form: d.page || '', lang: d.lang || 'en', mode: d.mode || 'enquiry',
      submitted: d.ts || '', winery: d.winery || '',
      contact: d.contact || [d.first, d.last].filter(Boolean).join(' '),
      email: d.email || '', country: d.country || '', region: d.region || '',
      website: d.web || '', instagram: d.instagram || '', about: d.about || '',
      distributed: d.distributed || '', days: d.days || '', role: d.role || '',
      billco: d.billco || '', vat: d.vat || '', billaddr: d.billaddr || ''
    };
  }

  // Anti-spam, three layers. 1) A hidden field a person never sees: bots fill it, and then the
  // sign-up is dropped without telling them. 2) A form is never sent less than 2 s after the
  // page loaded; a quicker click waits out the rest. 3) The request carries the header
  // X-NWFA-Form, which nginx requires, and nginx allows 3 requests per minute per visitor.
  var LOADED = Date.now();
  var MIN_MS = 2000;

  function addHoneypot(form) {
    if (form.querySelector('input[name="company"]')) return;
    var box = document.createElement('div');
    box.setAttribute('aria-hidden', 'true');
    box.style.cssText = 'position:absolute;left:-10000px;top:auto;width:1px;height:1px;overflow:hidden;';
    box.innerHTML = '<label>company<input type="text" name="company" tabindex="-1" autocomplete="off"></label>';
    form.appendChild(box);
  }

  function post(d) {
    var wait = Math.max(0, MIN_MS - (Date.now() - LOADED));
    return new Promise(function (r) { setTimeout(r, wait); }).then(function () {
      return fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-NWFA-Form': '1' }, body: JSON.stringify(payload(d)) });
    })
      .then(function (r) { if (!r.ok) throw new Error('status ' + r.status); return r.json(); })
      .then(function (j) { if (!j || j.success !== true) throw new Error('not accepted'); });
  }

  function store(key, d) {
    var copy = {};
    Object.keys(d).forEach(function (k) { if (k !== 'accesscode' && k !== 'company') copy[k] = d[k]; });
    try { localStorage.setItem(key, JSON.stringify(copy)); } catch (e) {}
  }

  function showError(form, d, t) {
    var p = payload(d);
    var body = Object.keys(p).filter(function (k) { return p[k]; }).map(function (k) { return k + ': ' + p[k]; }).join('\n');
    var box = form.querySelector('.signup-error');
    if (!box) {
      box = document.createElement('p');
      box.className = 'signup-error full';
      box.setAttribute('role', 'alert');
      box.style.cssText = 'grid-column:1/-1;margin-top:14px;font-size:15px;line-height:1.6;font-weight:600;';
      form.appendChild(box);
    }
    box.textContent = t.fail + ' ' + MAIL + ' · ';
    var a = document.createElement('a');
    a.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent('sign up · ' + p.winery) + '&body=' + encodeURIComponent(body);
    a.textContent = t.link;
    a.style.cssText = 'text-decoration:underline;color:inherit;';
    box.appendChild(a);
  }

  [].slice.call(document.querySelectorAll('form.aform')).forEach(addHoneypot);

  window.NWFASignup = {
    submit: function (form, data, key, onReceived) {
      var t = TEXT[data.lang] || TEXT.en;
      if (data.company) { onReceived(); return; }  // honeypot filled: a bot, drop it quietly
      var buttons = [].slice.call(form.querySelectorAll('button[type="submit"]'));
      var labels = buttons.map(function (b) { return b.textContent; });
      var old = form.querySelector('.signup-error');
      if (old) old.remove();
      buttons.forEach(function (b) { b.disabled = true; b.textContent = t.sending; });
      function restore() { buttons.forEach(function (b, i) { b.disabled = false; b.textContent = labels[i]; }); }
      store(key, data);
      post(data).then(function () {
        data.delivered = true; store(key, data); restore(); onReceived();
      }).catch(function () {
        restore(); showError(form, data, t);
      });
    },

    /* Before this file existed the forms had no receiving address: a sign-up stayed in the
       visitor's own browser. When that visitor opens the page again, send it once. */
    recover: function (key) {
      var d;
      try { d = JSON.parse(localStorage.getItem(key) || 'null'); } catch (e) { return; }
      if (!d || d.delivered || !d.email) return;
      var send = {};
      Object.keys(d).forEach(function (k) { send[k] = d[k]; });
      send.mode = (d.mode || 'enquiry') + ' (recovered from browser)';
      post(send).then(function () { d.delivered = true; store(key, d); }).catch(function () {});
    }
  };
})();
