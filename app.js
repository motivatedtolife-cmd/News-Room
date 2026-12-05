const $=(s)=>document.querySelector(s);
const dateFmt=(v)=>{try{return new Intl.DateTimeFormat('en-IN',{day:'2-digit',month:'short',year:'numeric',timeZone:'Asia/Kolkata'}).format(new Date(v))}catch{return 'Recent'}};
let all=[];
let allEditionUpdatedAt=null;
function safe(s=''){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function editorialBody(x){
 const e=x.editorial||{};
 const details=Array.isArray(e.key_details)?e.key_details.map(v=>'<li>'+safe(v)+'</li>').join(''):'';
 return '<div class="editorial-body"><section><h4>What happened?</h4><p>'+safe(e.what_happened)+'</p></section><section><h4>Key details</h4><ul>'+details+'</ul></section><section><h4>Why it matters</h4><p>'+safe(e.why_it_matters)+'</p></section><section><h4>What to watch</h4><p>'+safe(e.what_next)+'</p></section><section class="takeaway"><h4>NeuralBrief takeaway</h4><p>'+safe(e.takeaway)+'</p></section><p class="source-note"><a href="'+safe(x.url)+'" target="_blank" rel="noopener">Source: ↗</a></p></div>';
}
function storyCard(x,featured=false){
 const e=x.editorial||{};
 const title=safe(e.headline||x.title);
 const articleUrl=x.slug?'/articles/'+encodeURIComponent(x.slug)+'/':'#';
 const dek=safe(e.dek||'');
 const body=editorialBody(x);
 const tag=safe(x.category||'AI & TECHNOLOGY');
 const meta='NEURALBRIEF EDITION · '+dateFmt(x.edition_published_at||allEditionUpdatedAt);
 const image='/assets/story-art/'+encodeURIComponent(x.slug||'default')+'.svg';
 const alt='Abstract editorial illustration for '+(e.headline||x.title||'AI technology news');
 if(featured){
  return '<article class="feature-card" tabindex="0" aria-expanded="false" aria-label="Open report: '+title+'"><div class="feature-art"><img src="'+image+'" alt="'+safe(alt)+'" fetchpriority="high" decoding="async"></div><div class="feature-copy"><span class="tag">'+tag+'</span><h2><a href="'+articleUrl+'">'+title+'</a></h2><p>'+dek+'</p><div class="story-meta">'+meta+'</div><details class="article-expand">'+body+'</details></div></article>';
 }
 return '<article class="story-card" tabindex="0" aria-expanded="false" aria-label="Open report: '+title+'"><img class="story-art" src="'+image+'" alt="'+safe(alt)+'" loading="lazy" decoding="async"><div class="story-card-copy"><span class="tag">'+tag+'</span><h3><a href="'+articleUrl+'">'+title+'</a></h3><p>'+dek+'</p><div class="story-meta">'+meta+'</div><details class="article-expand">'+body+'</details></div></article>';
}
function toggleStory(card){
 const details=card.querySelector('.article-expand');
 if(!details)return;
 const shouldOpen=!details.open;
 document.querySelectorAll('.feature-card .article-expand[open],.story-card .article-expand[open]').forEach(d=>{
  d.open=false;
  const parent=d.closest('.feature-card,.story-card');
  if(parent)parent.setAttribute('aria-expanded','false');
 });
 if(shouldOpen){
  details.open=true;
  card.setAttribute('aria-expanded','true');
 }
}
document.addEventListener('click',event=>{
 const card=event.target.closest('.feature-card,.story-card');
 if(!card||event.target.closest('a'))return;
 toggleStory(card);
});
document.addEventListener('keydown',event=>{
 if(event.key!=='Enter'&&event.key!==' ')return;
 const card=event.target.closest('.feature-card,.story-card');
 if(!card||event.target!==card)return;
 event.preventDefault();
 toggleStory(card);
});
function render(items){
 const stamp=allEditionUpdatedAt;
 const updatedEl=$('#last-updated');
 if(updatedEl){updatedEl.textContent='LAST UPDATED: '+new Intl.DateTimeFormat('en-IN',{day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit',hour12:true,timeZone:'Asia/Kolkata'}).format(new Date(stamp)).toUpperCase()+' IST';}

 const featured=items[0];
 if(featured){$('#featured').innerHTML=storyCard(featured,true)}
 else{$('#featured').innerHTML='<div class="empty-state">The next edition is being prepared. Check back soon.</div>'}
 $('#story-count').textContent=items.length;
 $('#updated').textContent='EDITORIAL EDITION · '+new Intl.DateTimeFormat('en-IN',{day:'2-digit',month:'short',timeZone:'Asia/Kolkata'}).format(new Date());
 $('#story-grid').innerHTML=items.slice(1).map(x=>storyCard(x)).join('')||'<div class="empty-state">No additional rewritten stories in this edition.</div>';
}
document.querySelectorAll('.filter').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.filter').forEach(x=>x.classList.remove('active'));b.classList.add('active');const f=b.dataset.filter;const filtered=f==='all'?all:all.filter(x=>x.category===f);render(filtered);$('#empty').classList.toggle('hidden',filtered.length>0)}));
$('#today').textContent=new Intl.DateTimeFormat('en-IN',{weekday:'long',day:'numeric',month:'long',timeZone:'Asia/Kolkata'}).format(new Date()).toUpperCase();
$('#year').textContent=new Date().getFullYear();
fetch('/data/stories.json').then(r=>{if(!r.ok)throw Error('Edition not published');return r.json()}).then(d=>{allEditionUpdatedAt=d.generated_at||new Date().toISOString();all=Array.isArray(d.stories)?d.stories.filter(x=>x.editorial_status==='published'&&x.editorial).sort((a,b)=>new Date(b.edition_published_at||b.date||0)-new Date(a.edition_published_at||a.date||0)):[];render(all)}).catch(()=>{$('#featured').innerHTML='<div class="empty-state">The first editorial edition is being prepared. Check back soon.</div>';$('#story-grid').innerHTML='<div class="empty-state">No rewritten stories are available yet.</div>'});
