document.addEventListener('DOMContentLoaded',()=>{const side=document.getElementById('adminSidebar'),toggle=document.getElementById('sidebarToggle');if(toggle&&side)toggle.addEventListener('click',()=>side.classList.toggle('open'));const date=document.getElementById('adminDate');if(date)date.textContent=new Intl.DateTimeFormat('id-ID',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'}).format(new Date());const pass=document.getElementById('adminPassword'),show=document.getElementById('togglePassword');if(pass&&show)show.addEventListener('click',()=>{pass.type=pass.type==='password'?'text':'password';});const search=document.getElementById('tableSearch');if(search)search.addEventListener('input',()=>{const q=search.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(row=>row.hidden=!row.innerText.toLowerCase().includes(q));});});

document.addEventListener('DOMContentLoaded',()=>{
 const body=document.body;
 const side=document.getElementById('adminSidebar');
 const toggle=document.getElementById('sidebarToggle');
 const profileToggle=document.getElementById('profileToggle');
 const profileDropdown=document.getElementById('profileDropdown');
 if(toggle&&side){
  toggle.setAttribute('aria-expanded','true');
  toggle.addEventListener('click',()=>{
   if(window.matchMedia('(max-width: 760px)').matches){
    side.classList.toggle('open');
    toggle.setAttribute('aria-expanded',side.classList.contains('open')?'true':'false');
   }else{
    body.classList.toggle('sidebar-collapsed');
    toggle.setAttribute('aria-expanded',body.classList.contains('sidebar-collapsed')?'false':'true');
   }
  });
 }
 if(profileToggle&&profileDropdown){
  profileToggle.addEventListener('click',event=>{
   event.stopPropagation();
   const isOpen=!profileDropdown.hidden;
   profileDropdown.hidden=isOpen;
   profileToggle.setAttribute('aria-expanded',String(!isOpen));
  });
  document.addEventListener('click',event=>{
   if(!event.target.closest('.profile-menu')){
    profileDropdown.hidden=true;
    profileToggle.setAttribute('aria-expanded','false');
   }
  });
  document.addEventListener('keydown',event=>{
   if(event.key==='Escape'){
    profileDropdown.hidden=true;
    profileToggle.setAttribute('aria-expanded','false');
   }
  });
 }
});
