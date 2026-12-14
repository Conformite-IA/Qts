const APP = require('path').join(__dirname, '..', 'index.html');
const h=require('./harness');
(async()=>{
 const s=await h.start(APP,'experimentation'); const d=s.d; const log=[];
 const step=(v)=>{const q=h.currentQ(s);h.answer(s,q,v);return q;};
 step('a');step('a');step('b'); // SIA, RIA-01, RGPD-01
 while(h.currentQ(s)!=='RIA-03') step('a');
 step('a'); log.push('après RIA-03=a -> '+h.currentQ(s)+' | message: '+(d.querySelector('.qc-nav-notice')||{}).textContent);
 d.getElementById('btn-prev').click(); log.push('Retour -> '+h.currentQ(s)+' | message affiché: '+!!d.querySelector('.qc-nav-notice'));
 step('b'); log.push('RIA-03=b -> '+h.currentQ(s));
 while(h.currentQ(s)) step('a');
 log.push('bilan: '+d.getElementById('screen-bilan').classList.contains('active'));
 d.getElementById('btn-retour-questionnaire').click(); log.push('Revenir au questionnaire -> '+h.currentQ(s));
 step('a'); log.push('re-valider -> bilan: '+d.getElementById('screen-bilan').classList.contains('active'));
 // arrêt
 const s2=await h.start(APP,'production'); const st=(v)=>{const q=h.currentQ(s2);h.answer(s2,q,v);};
 st('a'); st('jns'); log.push('RIA-01 = Je ne sais pas -> '+h.currentQ(s2)+' (pas d\'arrêt: '+!s2.d.querySelector('.qc-stop-banner')+')');
 s2.d.getElementById('btn-prev').click(); st('b');
 log.push('RIA-01 = B -> arrêt: '+!!s2.d.querySelector('.qc-stop-banner')+' | '+s2.d.querySelector('.qc-stop-banner p:nth-child(2)').textContent);
 s2.d.getElementById('btn-bilan-from-stop').click();
 log.push('bilan partiel signalé: '+/Bilan partiel/.test(s2.d.getElementById('bilan-dashboard').textContent));
 // SIA-01 = B : volets IA/AFNOR sautés, bilan après le RGPD
 const s3=await h.start(APP,'test'); const qs=[]; let q;
 while((q=h.currentQ(s3))){qs.push(q); h.answer(s3,q,q==='SIA-01'?'b':'a');}
 log.push('SIA-01=B en test: '+qs.join(' ')+' | message: '+s3.errors.length);
 console.log(log.join('\n')); console.log('erreurs JS:', s.errors, s2.errors, s3.errors);
})();
