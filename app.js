const $=(s)=>document.querySelector(s);
const dateFmt=(v)=>{try{return new Intl.DateTimeFormat('en',{day:'2-digit',month:'short',year:'numeric'}).format(new Date(v))}catch{return 'Recent'}};
let all=[];
function safe(s=''){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function editorialBody(x){
 const e=x.editorial||{};
 const details=Array.isArray(e.key_details)?e.key_details.map(v=>'<li>'+safe(v)+'</li>').join(''):'';
 return '<div class="editorial-body"><section><h4>What happened?</h4><p>'+safe(e.what_happened)+'</p></section><section><h4>Key details</h4><ul>'+details+'</ul></section><section><h4>Why it matters</h4><p>'+safe(e.why_it_matters)+'</p></section><section><h4>What to watch</h4><p>'+safe(e.what_next)+'</p></section><section class="takeaway"><h4>NeuralBrief takeaway</h4><p>'+safe(e.takeaway)+'</p></section></div>';
}
function storyCard(x,featured=false){
 const e=x.editorial||{};
 const title=safe(e.headline||x.title);
 const dek=safe(e.dek||'');
 const body=editorialBody(x);
 const tag=safe(x.category||'AI & TECHNOLOGY');
 const meta=safe(x.source)+' · '+dateFmt(x.date);
 if(featured){
  return '<article class="feature-card"><div class="feature-art" aria-hidden="true"><div class="orb"></div></div><div class="feature-copy"><span class="tag">'+tag+'</span><h2>'+title+'</h2><p>'+dek+'</p><div class="story-meta">'+meta+' · <a href="'+safe(x.url)+'" target="_blank" rel="noopener">ORIGINAL SOURCE ↗</a></div><details class="article-expand"><summary>Read the full NeuralBrief report</summary>'+body+'</details></div></article>';
 }
 return '<article class="story-card"><span class="tag">'+tag+'</span><h3>'+title+'</h3><p>'+dek+'</p><div class="story-meta">'+meta+' · <a href="'+safe(x.url)+'" target="_blank" rel="noopener">SOURCE ↗</a></div><details class="article-expand"><summary>Read the report</summary>'+body+'</details></article>';
}
function render(items){
 const featured=items[0];
 if(featured){$('#featured').innerHTML=storyCard(featured,true)}
 else{$('#featured').innerHTML='<div class="empty-state">The next edition is being prepared. Check back soon.</div>'}
 $('#story-count').textContent=items.length;
 $('#updated').textContent='EDITORIAL EDITION · '+new Date().toLocaleDateString('en',{day:'2-digit',month:'short'});
 $('#story-grid').innerHTML=items.slice(1).map(x=>storyCard(x)).join('')||'<div class="empty-state">No additional rewritten stories in this edition.</div>';
}
document.querySelectorAll('.filter').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.filter').forEach(x=>x.classList.remove('active'));b.classList.add('active');const f=b.dataset.filter;const filtered=f==='all'?all:all.filter(x=>x.category===f);render(filtered);$('#empty').classList.toggle('hidden',filtered.length>0)}));
$('#today').textContent=new Intl.DateTimeFormat('en',{weekday:'long',day:'numeric',month:'long'}).format(new Date()).toUpperCase();
$('#year').textContent=new Date().getFullYear();
fetch('/data/stories.json').then(r=>{if(!r.ok)throw Error('Edition not published');return r.json()}).then(d=>{all=Array.isArray(d.stories)?d.stories.filter(x=>x.editorial_status==='published'&&x.editorial):[];render(all)}).catch(()=>{$('#featured').innerHTML='<div class="empty-state">The first editorial edition is being prepared. Check back soon.</div>';$('#story-grid').innerHTML='<div class="empty-state">No rewritten stories are available yet.</div>'});
