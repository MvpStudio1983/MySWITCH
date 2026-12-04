// Display only existing original screenshots, without broken image placeholders.
const root = new URL('.', document.currentScript.src);
const gallery = document.getElementById('screenshots');
for(let i=1;i<=8;i++){const img=new Image();img.alt='MySWITCH Android — screenshot '+i;img.loading='lazy';const slot=document.createElement('div');slot.hidden=true;gallery.append(slot);img.onload=()=>{slot.hidden=false;slot.append(img)};img.onerror=()=>slot.remove();img.src=new URL('assets/screen-'+String(i).padStart(2,'0')+'.webp',root).href;}
