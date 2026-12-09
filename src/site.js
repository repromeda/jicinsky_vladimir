(function(){
  var header=document.querySelector('.site-header'),btn=document.querySelector('.menu-btn'),menu=document.getElementById('menu');
  function setMenu(open){btn.setAttribute('aria-expanded',open);btn.setAttribute('aria-label',open?'Zavřít menu':'Otevřít menu');menu.classList.toggle('open',open);}
  btn.addEventListener('click',function(){setMenu(btn.getAttribute('aria-expanded')!=='true');});
  menu.addEventListener('click',function(e){if(e.target.closest('a'))setMenu(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&menu.classList.contains('open')){setMenu(false);btn.focus();}});
  document.addEventListener('click',function(e){if(menu.classList.contains('open')&&!e.target.closest('.nav'))setMenu(false);});
  matchMedia('(min-width:861px)').addEventListener('change',function(m){if(m.matches)setMenu(false);});
  var onScroll=function(){header.classList.toggle('scrolled',window.scrollY>8);};
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();

  // "add text here" notes: visible on previews and localhost, never on the live domain
  if(location.hostname!=='www.jicinskyvladimir.cz')document.querySelectorAll('.todo').forEach(function(t){t.hidden=false;});

  var form=document.getElementById('contact-form');
  if(!form)return;
  var topic=document.getElementById('f-tema');
  // CTA on audience pages links to /?tema=<option text>#kontakt
  var want=new URLSearchParams(location.search).get('tema');
  if(want&&[].some.call(topic.options,function(o){return o.value===want;}))topic.value=want;

  /* Web3Forms: vložte svůj Access Key z https://web3forms.com (zdarma). Dokud je prázdný, formulář otevře e-mailový program. */
  var WEB3FORMS_KEY='ac1ef45f-38ed-4d50-b54c-66e3534cf9e1';
  var status=document.getElementById('form-status');
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var bad=[].slice.call(form.querySelectorAll('[required]')).filter(function(f){return !f.value.trim()||(f.type==='email'&&!/^\S+@\S+\.\S+$/.test(f.value));});
    form.querySelectorAll('.input').forEach(function(f){f.removeAttribute('aria-invalid');});
    if(bad.length){bad.forEach(function(f){f.setAttribute('aria-invalid','true');});bad[0].focus();status.textContent='Vyplňte prosím jméno, platný e-mail a zprávu.';return;}
    var v=function(n){return form.elements[n].value.trim();};
    var body='Jméno: '+v('jmeno')+'\nE-mail: '+v('email')+(v('telefon')?'\nTelefon: '+v('telefon'):'')+'\nTéma: '+v('tema')+'\n\n'+v('zprava');
    if(form.elements.botcheck&&form.elements.botcheck.checked)return;
    if(!WEB3FORMS_KEY){
      window.location.href='mailto:kontext@JicinskyVladimir.cz?subject='+encodeURIComponent('Dotaz z webu – '+v('tema'))+'&body='+encodeURIComponent(body);
      status.textContent='Otevírám váš e-mailový program se připravenou zprávou. Pokud se neotevře, napište prosím přímo na kontext@JicinskyVladimir.cz.';
      return;
    }
    var submit=form.querySelector('button[type="submit"]'),label=submit.textContent;
    submit.disabled=true;submit.textContent='Odesílám…';status.textContent='';
    fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({
      access_key:WEB3FORMS_KEY,subject:'Dotaz z webu – '+v('tema'),from_name:'Web Vladimír Jičínský',
      name:v('jmeno'),email:v('email'),replyto:v('email'),telefon:v('telefon')||'—',tema:v('tema'),message:v('zprava')
    })}).then(function(r){return r.json();}).then(function(d){
      if(!d.success)throw new Error(d.message);
      form.reset();status.textContent='Děkuji, zpráva byla odeslána. Ozvu se vám obvykle do dvou pracovních dnů.';
    }).catch(function(){
      status.textContent='Zprávu se nepodařilo odeslat. Napište prosím přímo na kontext@JicinskyVladimir.cz nebo zavolejte na +420 602 158 759.';
    }).finally(function(){submit.disabled=false;submit.textContent=label;});
  });
})();

// old homepage anchors (shared links) moved to /o-mne
if(location.pathname==='/'&&(location.hash==='#kontakt'||location.hash==='#o-mne'))location.replace('/o-mne'+location.search+location.hash);

// left topic nav: highlight the section in view
(function(){
  var links=[].slice.call(document.querySelectorAll('.toc a[href^="#"]'));if(!links.length)return;
  var map={};links.forEach(function(a){var el=document.getElementById(a.getAttribute('href').slice(1));if(el)map[el.id]=a;});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){a.classList.remove('active');});var a=map[e.target.id];if(a){a.classList.add('active');a.scrollIntoView({block:'nearest',inline:'nearest'});}}});},{rootMargin:'-30% 0px -60% 0px'});
  Object.keys(map).forEach(function(id){io.observe(document.getElementById(id));});
})();
