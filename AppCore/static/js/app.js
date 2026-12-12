// AppCore shared UI behaviour: sidebar, live filters, modal pre-fill, copy/reveal, delete confirm, toasts.
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  $('#menuBtn')?.addEventListener('click', () => $('#sidebar').classList.toggle('open'));

  window.acToast = (msg, type = 'success') => {
    const el = document.createElement('div');
    el.className = `toast align-items-center text-bg-${type} border-0 show`;
    el.innerHTML = `<div class="d-flex"><div class="toast-body">${msg}</div><button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
    $('#toasts').appendChild(el);
    setTimeout(() => el.remove(), 3200);
  };

  // Live filters (applies to the rows on the current page)
  const groups = {};
  $$('[data-filter]').forEach(c => (groups[c.dataset.filter] ||= []).push(c));
  Object.entries(groups).forEach(([sel, ctrls]) => {
    const run = () => $$(sel).forEach(el => {
      const text = el.textContent.toLowerCase();
      el.hidden = !ctrls.every(c => !c.value || text.includes(c.value.toLowerCase()));
    });
    ctrls.forEach(c => c.addEventListener('input', run));
  });

  // Modals: choose form action, set title, pre-fill fields from data-<fieldname> attributes
  document.addEventListener('show.bs.modal', e => {
    const btn = e.relatedTarget, form = $('form', e.target);
    if (!btn || !form) return;
    form.dataset.defaultAction ||= form.getAttribute('action');
    form.setAttribute('action', btn.dataset.action || form.dataset.defaultAction);
    form.reset();
    if (btn.dataset.modalTitle) $('.modal-title', e.target).textContent = btn.dataset.modalTitle;
    [...form.elements].forEach(f => {
      if (!f.name || f.type === 'file' || f.type === 'password' || btn.dataset[f.name] === undefined) return;
      if (f.type === 'checkbox') f.checked = btn.dataset[f.name] === '1';
      else f.value = btn.dataset[f.name];
    });
  });

  // Settings tabs are UI-only for now; other forms post to Django.
  document.addEventListener('submit', e => {
    const f = e.target;
    if (f.matches('[data-demo]')) { e.preventDefault(); acToast('Saved (demo only)'); }
    else if (f.dataset.confirm && !confirm(f.dataset.confirm)) e.preventDefault();
  });

  document.addEventListener('click', e => {
    const t = e.target.closest('[data-reveal],[data-copy],[data-delete]');
    if (!t) return;
    if (t.matches('[data-reveal]')) {
      const code = $('code', t.closest('.ac-key')), shown = t.dataset.on === '1';
      code.textContent = shown ? code.dataset.key.slice(0, 8) + '\u2022'.repeat(8) : code.dataset.key;
      t.dataset.on = shown ? '0' : '1';
      t.innerHTML = `<i class="bi bi-eye${shown ? '' : '-slash'}"></i>`;
    } else if (t.matches('[data-copy]')) {
      navigator.clipboard?.writeText(t.dataset.copy); acToast('Copied to clipboard');
    } else {
      $('#deleteName').textContent = t.dataset.delete;
      $('#deleteForm').setAttribute('action', t.dataset.deleteUrl);
      bootstrap.Modal.getOrCreateInstance($('#deleteModal')).show();
    }
  });
})();
