const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');
const HTML = {};
function load(file) {
  if (!HTML[file]) HTML[file] = fs.readFileSync(file, 'utf8')
    .replace(/<script type="module"[^>]*><\/script>/, '')
    .replace(/<script src="(?:vendor\/)?jspdf.umd.min.js"><\/script>/, '');
  const errors = [];
  const vc = new VirtualConsole();
  vc.on('error', e => errors.push(String(e && e.stack || e)));
  vc.on('jsdomError', e => errors.push(String(e && e.message || e)));
  const dom = new JSDOM(HTML[file], { runScripts: 'dangerously', url: 'file:///x/index.html', virtualConsole: vc, pretendToBeVisual: true,
    beforeParse(w) { w.TextEncoder = TextEncoder; w.TextDecoder = TextDecoder; w.fetch = () => Promise.reject(new Error('offline')); w.scrollTo = () => {}; w.confirm = () => true;
      w.HTMLElement.prototype.scrollIntoView = () => {}; } });
  return { dom, w: dom.window, d: dom.window.document, errors };
}
const tick = () => new Promise(r => setTimeout(r, 0));
const POOL = {};
async function start(file, phase) {
  let s = POOL[file];
  if (s && !process.env.NO_POOL) {
    const b = s.d.getElementById('btn-retour-accueil');
    b.click();
    s.d.getElementById('btn-accueil-prereq-next').click();
  } else { s = load(file); await tick(); await tick(); POOL[file] = s; }
  const { d } = s;
  ['check-besoin','check-solution','check-probleme','check-proportionnel'].forEach(id => d.getElementById(id).checked = true);
  d.getElementById('input-projet').value = 'Projet test';
  const sel = d.getElementById('select-phase');
  s.phaseAvailable = [...sel.options].some(o => o.value === phase);
  sel.value = phase;
  d.getElementById('form-accueil').dispatchEvent(new s.w.Event('submit', { cancelable: true }));
  return s;
}
function currentQ(s) {
  if (!s.d.getElementById('screen-questionnaire').classList.contains('active')) return null;
  const h = s.d.querySelector('#wizard-question-container [id^="q-title-"]');
  return h ? h.id.slice(8) : null;
}
function answer(s, qid, v) {
  const id = 'resp-' + qid + '-' + (v === 'jns' ? 'jns' : v);
  const r = s.d.getElementById(id); r.checked = true;
  r.dispatchEvent(new s.w.Event('change', { bubbles: true }));
  const nx = s.d.getElementById('btn-wizard-next');
  if (nx) nx.click();
}
async function run(file, phase, chooser, maxSteps = 60) {
  const s = await start(file, phase);
  const path = []; let notices = [];
  for (let i = 0; i < maxSteps; i++) {
    const q = currentQ(s); if (!q) break;
    const stopped = s.d.querySelector('.qc-stop-banner');
    const note = s.d.querySelector('.qc-nav-notice'); if (note) notices.push(q + ':' + note.textContent.trim());
    if (stopped) { path.push(q + '=STOP'); s.d.getElementById('btn-bilan-from-stop').click(); break; }
    const v = chooser(q, path);
    path.push(q + '=' + v); answer(s, q, v);
  }
  const bilan = s.d.getElementById('screen-bilan').classList.contains('active');
  const nums = [...s.d.querySelectorAll('.qc-bilan-result-num')].map(e => +e.textContent);
  const pct = (s.d.querySelector('.qc-gauge-pct') || {}).textContent;
  const plan = [...s.d.querySelectorAll('#bilan-actions .action-heading')].map(e => e.textContent.trim());
  const qualif = s.d.querySelectorAll('#bilan-conformes .fr-icon-information-line').length;
  const errs = s.errors.splice(0); return { s, path, bilan, nums, pct, plan, qualif, notices, errors: errs };
}
module.exports = { run, start, currentQ, answer, load, tick };
