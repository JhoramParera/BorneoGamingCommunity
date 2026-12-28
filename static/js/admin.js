document.addEventListener('DOMContentLoaded',()=>{
 const body=document.body,side=document.getElementById('adminSidebar'),toggle=document.getElementById('sidebarToggle');
 const profileToggle=document.getElementById('profileToggle'),profileDropdown=document.getElementById('profileDropdown');
 const date=document.getElementById('adminDate');
 if(date) date.textContent=new Intl.DateTimeFormat('id-ID',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'}).format(new Date());
 if(toggle&&side){
  const mobile=()=>window.matchMedia('(max-width: 760px)').matches;
  toggle.setAttribute('aria-expanded',String(!body.classList.contains('sidebar-collapsed')));
  toggle.addEventListener('click',()=>{
   if(mobile()){side.classList.toggle('open');toggle.setAttribute('aria-expanded',String(side.classList.contains('open')));}
   else{body.classList.toggle('sidebar-collapsed');toggle.setAttribute('aria-expanded',String(!body.classList.contains('sidebar-collapsed')));}
  });
  window.addEventListener('resize',()=>{if(!mobile())side.classList.remove('open');});
 }
 document.querySelectorAll('.side-group').forEach(group=>{
  const link=group.querySelector(':scope > .side-group-head > .side-link'),submenu=group.querySelector(':scope > .side-sub'),button=group.querySelector(':scope > .side-group-head > .submenu-toggle');
  if(!submenu||!button)return;
  const active=!!(link&&link.classList.contains('active'));
  group.classList.toggle('submenu-closed',!active);
  button.setAttribute('aria-expanded',String(active));
  button.setAttribute('aria-label',active?'Tutup submenu':'Buka submenu');
  button.addEventListener('click',event=>{
   event.preventDefault();event.stopPropagation();
   const opening=group.classList.contains('submenu-closed');
   group.classList.toggle('submenu-closed',!opening);
   button.setAttribute('aria-expanded',String(opening));
   button.setAttribute('aria-label',opening?'Tutup submenu':'Buka submenu');
  });
 });
 if(profileToggle&&profileDropdown){
  profileToggle.addEventListener('click',event=>{event.stopPropagation();const opening=profileDropdown.hidden;profileDropdown.hidden=!opening;profileToggle.setAttribute('aria-expanded',String(opening));});
  document.addEventListener('click',event=>{if(!event.target.closest('.profile-menu')){profileDropdown.hidden=true;profileToggle.setAttribute('aria-expanded','false');}});
  document.addEventListener('keydown',event=>{if(event.key==='Escape'){profileDropdown.hidden=true;profileToggle.setAttribute('aria-expanded','false');}});
 }
 const pass=document.getElementById('adminPassword'),show=document.getElementById('togglePassword');
 if(pass&&show)show.addEventListener('click',()=>{pass.type=pass.type==='password'?'text':'password';});
 const search=document.getElementById('tableSearch');
 if(search)search.addEventListener('input',()=>{const q=search.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(row=>row.hidden=!row.innerText.toLowerCase().includes(q));});
});