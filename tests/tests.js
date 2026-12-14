const APP = require('path').join(__dirname, '..', 'index.html');
const h = require('./harness'); const fs = require('fs');
const R = JSON.parse(fs.readFileSync(require('path').join(__dirname,'..','referentiel.json'))); const N = JSON.parse(fs.readFileSync(require('path').join(__dirname,'..','navigation.json')));
const PH = ['cadrage','experimentation','developpement','test','production','exploitation'];
const refIdx = Object.fromEntries(R.questions.map((q,i)=>[q.id,i]));
const byId = Object.fromEntries(R.questions.map(q=>[q.id,q]));
const rule = id => (N.regles.find(r=>r.question_id===id)||{reponses:{}}).reponses;
let fails = 0, checks = 0;
const ok = (c, msg) => { checks++; if (!c) { fails++; if (fails < 40) console.log('ECHEC', msg); } };

for (const p of PH) console.log('Phase', p, ':', R.questions.filter(q=>q.applicable[p]).length, 'questions');

// Oracle de navigation indépendant de l'application
function oracle(phase, chooser) {
  const qs = R.questions.filter(q=>q.applicable[phase]); const st = {}; const path = []; let i = 0, stopped = false;
  while (i < qs.length) {
    const q = qs[i]; if (st[q.id]==='skip') { i++; continue; }
    const v = chooser(q.id, path); path.push(q.id+'='+v); st[q.id]=v;
    const a = rule(q.id)[v === 'jns' ? 'je_ne_sais_pas' : v] || {action:'next'};
    if (a.action==='stop') { path.push(q.id+'=STOP'); path.pop(); path[path.length]=undefined; path.length--; path.push(q.id+'=STOP'); stopped = true; break; }
    if (a.action==='end') break;
    if (a.action==='skip_section'||a.action==='skip_sections') { const c = a.cibles||[a.cible]; qs.forEach((x,j)=>{ if(j>i && c.includes(x.volet)) st[x.id]='skip'; }); i++; continue; }
    if (a.action==='goto') { let t = qs.findIndex(x=>refIdx[x.id]>=refIdx[a.cible]); if (t<0) t=qs.length; for(let j=i+1;j<t;j++) st[qs[j].id]='skip'; i=t; continue; }
    i++;
  }
  return { path, stopped, st, qs };
}

const BR = ['SIA-01','RIA-01','RGPD-01','RGPD-06','RIA-03','RIA-02','RIA-12'];
function* combos(n){ if(!n){yield [];return;} for(const c of combos(n-1)) for(const v of ['a','b','jns']) yield [...c,v]; }
globalThis.__k = 0;
(async () => {
  let runs = 0; const seen = new Set();
  for (const p of (process.argv[2] ? [process.argv[2]] : PH)) {
    let __b = 0; for (const base of combos(BR.length)) for (const fill of [(__b++) % 3]) {
      const combo = base.concat([String(fill)]);
      if (process.argv[3] && (++globalThis.__k % +process.argv[4]) !== +process.argv[3]) continue;
      const map = Object.fromEntries(BR.map((id,k)=>[id,base[k]]));
      // questions non structurantes : 3 motifs déterministes (a/b/jns décalés) pour couvrir le plan d'action
      const ch = (id) => map[id] || ['a','b','jns'][(refIdx[id]+fill) % 3];
      const exp = oracle(p, ch);
      const key = p+'|'+exp.path.join(' '); if (seen.has(key)) continue; seen.add(key);
      const r = await h.run(APP, p, ch); runs++;
      // l'app marque STOP sur la question arrêtée : on reconstruit le chemin comparable
      const appPath = r.path.map(x=>x.endsWith('=STOP')?x:x);
      const expPath = exp.stopped ? exp.path.slice(0,-1).concat([]).concat([]) : exp.path;
      const expCmp = exp.stopped ? exp.path.filter(x=>!x.endsWith('=STOP')) : exp.path;
      const appCmp = r.path.filter(x=>!x.endsWith('=STOP'));
      ok(JSON.stringify(appCmp)===JSON.stringify(expCmp), `parcours ${p} ${combo.join('')}\n  app   : ${appCmp.join(' ')}\n  attendu: ${expCmp.join(' ')}`);
      ok(r.bilan, 'bilan non atteint '+p+' '+combo.join(''));
      ok(r.errors.length===0, 'erreurs JS '+r.errors.join('|'));
      const ids = appCmp.map(x=>x.split('=')[0]);
      ok(new Set(ids).size===ids.length, 'question répétée '+ids);
      ok(ids.every(id=>byId[id].applicable[p]), 'question hors phase '+ids);
      ok(ids.every((id,k)=>!k || refIdx[id]>refIdx[ids[k-1]]), 'ordre non respecté '+ids);
      // comptages
      const ans = Object.fromEntries(appCmp.map(x=>x.split('=')));
      let conf=0,nc=0,qual=0,qualB=0;
      for (const [id,v] of Object.entries(ans)) {
        if (v==='jns') { nc++; continue; }
        if (byId[id].qualification) { qual++; if (v==='b') qualB++; continue; }
        if (v==='a') conf++; else nc++;
      }
      const total = R.questions.filter(q=>q.applicable[p]).length;
      ok(JSON.stringify(r.nums)===JSON.stringify([conf,nc,total-conf-nc-qual]), `tuiles ${p} ${combo.join('')} ${r.nums} attendu ${[conf,nc,total-conf-nc-qual]}`);
      ok(r.qualif===qual, 'qualification '+r.qualif+'/'+qual);
      ok(r.plan.length===nc+qualB, 'plan d\'action '+r.plan.length+' attendu '+(nc+qualB));
      const pct = conf+nc ? Math.round(conf*100/(conf+nc)) : 0;
      ok(r.pct===pct+'%', 'score '+r.pct+' attendu '+pct);
      if (exp.stopped) ok(r.path.some(x=>x.endsWith('=STOP')), 'arrêt manquant');
      if (runs % 25 === 0) console.log('...', p, runs, 'parcours, echecs', fails);
    }
  }
  console.log('Parcours distincts simulés :', runs);
  console.log(fails ? `ÉCHECS : ${fails} / ${checks}` : `Tous les contrôles passent (${checks})`);
})();
