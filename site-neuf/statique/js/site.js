/* Papier Pivoine · petits compléments. Le site fonctionne sans. */
(function(){
  /* Inscription Kit : mêmes messages et même protection contre le double envoi
     que les pages « Ma petite parenthèse ». */
  document.querySelectorAll('form.optin').forEach(function(f){
    f.addEventListener('submit',function(ev){
      var p=f.querySelector('[name="fields[first_name]"]'),e=f.querySelector('[name=email_address]'),err=f.querySelector('.err');
      if(err)err.textContent='';
      if(p&&!p.value.trim()){if(err)err.textContent='Il manque ton prénom\u202f: c’est pour savoir comment t’appeler.';p.focus();ev.preventDefault();return}
      if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e.value.trim())){if(err)err.textContent='Il manque quelque chose dans ton adresse e-mail\u202f: elle ressemble à prenom@exemple.fr.';e.focus();ev.preventDefault();return}
      if(f.dataset.sent){ev.preventDefault();return}
      f.dataset.sent='1';
      var b=f.querySelector('button');if(b){b.textContent='Un instant…';b.setAttribute('aria-busy','true')}
      try{if(p)sessionStorage.setItem('pp_prenom',p.value.trim())}catch(_){}
    });
  });

  /* Compteurs de caractères (prénom, message cadeau) */
  document.querySelectorAll('[data-compteur]').forEach(function(champ){
    var sortie=document.getElementById(champ.getAttribute('data-compteur'));
    var max=+champ.getAttribute('maxlength');
    function maj(){var n=champ.value.length;sortie.textContent=n+' / '+max;sortie.classList.toggle('limite',n>=max)}
    champ.addEventListener('input',maj);maj();
  });

  /* Aperçu en direct (personnalisation) */
  document.querySelectorAll('[data-apercu]').forEach(function(champ){
    var cible=document.getElementById(champ.getAttribute('data-apercu'));
    var defaut=cible.textContent;
    champ.addEventListener('input',function(){cible.textContent=champ.value.trim()||defaut});
  });

  /* Apparition douce (désactivée si l'on préfère moins d'animations) */
  var els=document.querySelectorAll('.apparait');
  if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('visible')});return}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('visible');io.unobserve(e.target)}})},{threshold:.12});
  els.forEach(function(e){io.observe(e)});
})();
