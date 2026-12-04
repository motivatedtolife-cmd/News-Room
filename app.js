const $=(s)=>document.querySelector(s);
const dateFmt=(v)=>{try{return new Intl.DateTimeFormat('en',{day:'2-digit',month:'short',year:'numeric'}).format(new Date(v))}catch{return 'Recent'}};
let all=[];
function safe(s=''){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function render(items){
 const featured=items[0];
 if(featured){
  $('#featured').innerHTML='<article class="feature-card"><div class="feature-art" aria-hidden="true"><div class="orb"></div></div><div class="feature-copy"><span class="tag">'+safe(featured.category||'AI & TECHNOLOGY')+'</span><h2><a href="'+safe(featured.url)+'" target="_blank" rel="noopener">'+safe(featured.title)+'</a></h2><p>'+safe(featured.summary||'Open the original report for the full details and context.')+'</p><div class="story-meta">'+safe(featured.source)+' · '+dateFmt(featured.date)+' · <a href="'+safe(featured.url)+'" target="_blank" rel="noopener">READ SOURCE ↗</a></div></div></article>';
 }else{$('#featured').innerHTML='<div class="empty-state">The next edition is being prepared. Check back soon.</div>'}
 $('#story-count').textContent=items.length;
 $('#updated').textContent='SOURCE CHECK · '+new Date().toLocaleDateString('en',{day:'2-digit',month:'short'});
 $('#story-grid').innerHTML=items.slice(1).map((x,i)=>'<article class="story-card"><span class="tag">'+safe(x.category||'Technology')+'</span><h3><a href="'+safe(x.url)+'" target="_blank" rel="noopener">'+safe(x.title)+'</a></h3><p>'+safe(x.summary||'Open the original report for more information and context.')+'</p><div class="story-meta">'+safe(x.source)+' · '+dateFmt(x.date)+' · <a href="'+safe(x.url)+'" target="_blank" rel="noopener">SOURCE ↗</a></div></article>').join('')||'<div class="empty-state">No additional stories in this edition.</div>';
}
document.querySelectorAll('.filter').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.filter').forEach(x=>x.classList.remove('active'));b.classList.add('active');const f=b.dataset.filter;const filtered=f==='all'?all:all.filter(x=>x.category===f);render(filtered);$('#empty').classList.toggle('hidden',filtered.length>0)}));
$('#today').textContent=new Intl.DateTimeFormat('en',{weekday:'long',day:'numeric',month:'long'}).format(new Date()).toUpperCase();
$('#year').textContent=new Date().getFullYear();
fetch('/data/stories.json').then(r=>{if(!r.ok)throw Error('Feed not published');return r.json()}).then(d=>{all=Array.isArray(d.stories)?d.stories:[];render(all)}).catch(()=>{$('#featured').innerHTML='<div class="empty-state">The first edition is being prepared. News collection runs automatically once the site is live.</div>';$('#story-grid').innerHTML='<div class="empty-state">No verified stories are available yet.</div>'});
