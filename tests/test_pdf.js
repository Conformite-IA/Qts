const APP = require('path').join(__dirname, '..', 'index.html');
const h = require('./harness'); const fs = require('fs');
const JSPDF = fs.readFileSync(require('path').join(__dirname,'..','jspdf.umd.min.js'), 'utf8');
const all = v => () => v;
(async () => {
  const out = {};
  for (const [file, phase, label, ch] of [
    [APP,'experimentation','xp_tout_B', all('b')],
    [APP,'developpement','dev_tout_B', all('b')],
    [APP,'experimentation','xp_tout_JNS', all('jns')],
  ]) {
    // SIA-01, RIA-01, RGPD-01 : réponses qui n'interrompent pas le parcours
    const chooser = (id) => (id==='SIA-01'||id==='RIA-01') ? 'a' : (id==='RGPD-01' ? 'b' : ch(id));
    const r = await h.run(file, phase, chooser);
    const d = r.s.d;
    const txt = d.getElementById('bilan-actions').textContent;
    const res = { path: r.path.join(' '), nums: r.nums, pct: r.pct, plan: r.plan.length, errors: r.errors };
    res.xpDetailRGPD04 = /phase d'expérimentation les durées de conservation/.test(txt);
    res.links = [...d.querySelectorAll('#bilan-actions a.action-ext-link')].map(a => a.getAttribute('href')).filter(u=>!/^https:\/\//.test(u));
    res.nbLinks = d.querySelectorAll('#bilan-actions a.action-ext-link').length;
    res.ademe = [...d.querySelectorAll('#bilan-actions a.action-ext-link')].filter(a=>/ADEME/.test(a.textContent)).map(a=>a.getAttribute('href').slice(0,40));
    // PDF
    r.s.w.eval(JSPDF);
    let pdf = null;
    r.s.w.jspdf.jsPDF.API.save = function () { pdf = this.output(); return this; };
    d.getElementById('btn-bilan-download-pdf').click();
    await h.tick();
    res.pdfOk = !!pdf; res.pdfPages = pdf ? (pdf.match(/\/Type \/Page\b/g)||[]).length : 0;
    if (pdf) fs.writeFileSync(require('path').join(__dirname,`pdf_${label}.pdf`), Buffer.from(pdf, 'binary'));
    res.errorsAfterPdf = r.s.errors;
    out[label] = res;
  }
  console.log(JSON.stringify(out, null, 1));
})();
