const $ = selector => document.querySelector(selector);
const bar = $('#bar'), page = $('#page'), modal = $('#modal');
const paths = {
  plane: '<path fill="currentColor" stroke="none" d="M1 10.1 22 2l-6.1 20-5.8-7.3 7.3-8-9 6.4z"/>',
  cap: '<path d="m2 9 10-5 10 5-10 5zM6 11v6q6 4 12 0v-6m4-2v7"/>',
  shield: '<path d="m12 2 9 4v5q0 7-9 11Q3 18 3 11V6Z"/><path d="m8 12 3 3 5-6"/>',
  expert: '<circle cx="12" cy="9" r="7"/><path d="m9 9 2 2 4-4M7 14 6 22l6-3 6 3-1-8"/>',
  bell: '<path d="M4 17q-2 0 0-3c1-1 1-3 1-5a7 7 0 0 1 14 0c0 2 0 4 1 5q2 3 0 3zM10 21q2 2 4 0"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  plus: '<path d="M5 12h14M12 5v14"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
  list: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  wifi: '<path d="M2 8q10-9 20 0M5 12q7-6 14 0M8 16q4-3 8 0"/><circle cx="12" cy="19" r="1"/>',
  building: '<path d="M3 21h18M5 21V4q0-2 2-2h10q2 0 2 2v17M9 6h1m4 0h1m-6 4h1m4 0h1m-6 4h1m4 0h1m-4 7v-3h2v3"/>',
  home: '<path d="M3 10 12 3l9 7v9q0 2-2 2h-5v-8h-4v8H5q-2 0-2-2Z"/>',
  cup: '<path d="M3 9h14v6q0 5-5 5H8q-5 0-5-5ZM17 10h2a3 3 0 0 1 0 6h-2M6 3v2m4-2v2m4-2v2"/>',
  other: '<circle cx="12" cy="12" r="9"/><path stroke-width="2.8" d="M8 12h.1m3.9 0h.1m3.9 0h.1"/>',
  sort: '<path d="M7 3v18m-4-4 4 4 4-4M17 21V3m-4 4 4-4 4 4"/>',
  like: '<path d="M7 10v11H3V10zm0 0 4-4 1-4c3 0 4 2 3 6l-.3 1H20q2 0 1.5 3l-1.6 7q-.5 2-3 2H7"/>',
  chat: '<path d="M21 11.5a9.3 9 0 0 1-13 8.3L3 21l1.2-5A9.2 9 0 1 1 21 11.5Z"/>',
  smile: '<path d="M21 11a9 9 0 1 1-10-8M16 5h6M19 2v6M8 14q4 5 8 0M9 10h.1m5.9 0h.1"/>',
  idea: '<path d="M9 17c0-3-4-4-4-8a7 7 0 1 1 14 0c0 4-4 5-4 8ZM10 21h4"/>',
  issue: '<path d="M10.3 4a2 2 0 0 1 3.4 0l8 14a1.8 1.8 0 0 1-1.6 2.7H3.9A1.8 1.8 0 0 1 2.3 18Z M12 9v4m0 4h.01"/>',
  check: '<path d="m4 12 5 5L20 6"/>',
  arrow: '<path d="M4 12h16m-6-6 6 6-6 6"/>',
  filter: '<path d="M3 7h3m4 0h11m-18 10h11m4 0h3"/><circle cx="8" cy="7" r="2.4"/><circle cx="16" cy="17" r="2.4"/>'
};
function icon(name, size = 18) {
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;
}
function esc(s) {
  return String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
}
const categories = ['Все категории','Учебный процесс','Инфраструктура','IT и связь','Общежитие','Питание','Другое'];
const symbols = ['list','cap','building','wifi','home','cup','other'];
const statuses = ['На модерации','На рассмотрении','В работе','Реализовано','Отклонено'];
const roles = ['Студент','Модератор','Эксперт'];
const reactions = ['❤️','🔥','👏','😢','🤔'];
const publicPost = p => [1,2,3].includes(p.state);
const count = p => p.votes;
const brand = `<button class="brand" data-act="home"><span class="logo">${icon('plane',26)}</span>Платформа идей</button>`;
const defaultUnit = [0,1,2,3,2,5,6];
let db={me:null,posts:[]}, names={}, units={}, role=0, student=null;
let tab=0, category=0, status=-1, sort=0, query='', current=null, busy=false, loading=false;
let requestId=0;
let lastSnapshot='', toastTimer;

async function api(path, data) {
  const options={cache:'no-store',signal:AbortSignal.timeout(15000)};
  if(data){
    const token=document.cookie.split('; ').find(x=>x.startsWith('csrftoken='))?.split('=')[1];
    options.method='POST';
    options.headers={'X-CSRFToken':token||''};
    options.body=data instanceof FormData ? data : new URLSearchParams(data);
  }
  let response;
  try {
    response=await fetch('/api/'+path+'/',options);
  } catch {
    throw new Error('Нет связи с сервером. Проверьте подключение и обновите страницу.');
  }
  const result=await response.json().catch(()=>({}));
  if(response.status===429) throw new Error('Слишком много попыток. Попробуйте через минуту.');
  if(!response.ok){
    if(response.status===401 && db.me) authPage();
    throw new Error(result.error||(response.status===403?'Обновите страницу для подтверждения сеанса.':'Сервер временно недоступен.'));
  }
  return result;
}

function report(error){
  const area=modal.open?$('#modal .error'):$('#auth-error');
  if(area){area.textContent=error.message;if(modal.open) modal.scrollTop=0;}
  else toast(error.message);
}

async function change(path, data, done){
  if(busy) return;
  busy=true;
  document.body.setAttribute('aria-busy','true');
  try{
    const result=await api(path,data);
    if(path==='logout'){
      lastSnapshot='';
      authPage();
      return;
    }
    await refresh(true);
    if(db.me && done) done(result);
  }catch(error){
    report(error);
  }finally{
    busy=false;
    document.body.removeAttribute('aria-busy');
  }
}

async function refresh(force=false){
  if(!force && (busy||loading||document.hidden||$('.picker'))) return;
  const id=++requestId;
  loading=true;
  try {
    const next=await api('session');
    if(id!==requestId || (!force && busy)) return;
    const snapshot=JSON.stringify(next);
    if(!force && snapshot===lastSnapshot) return;
    const switched=next.me?.id!==db.me?.id || next.me?.role!==db.me?.role || next.me?.unit!==db.me?.unit;
    lastSnapshot=snapshot;
    if(!next.me){authPage();return;}
    if(switched){modal.close();current=null;tab=0;resetFilters();}
    db=next;
    names=db.names;
    units=db.units;
    role=db.me.role;
    student=db.me.id;
    const search=$('#query');
    const focused=search && document.activeElement===search;
    const pos=focused?search.selectionStart:0;
    render();
    if(focused && !switched){$('#query').focus({preventScroll:true});$('#query').setSelectionRange(pos,pos);}
    if(modal.open && current){
      const p=db.posts.find(x=>x.id===current);
      if(!p) modal.close();
      else if(!force && !modal.querySelector('form:focus-within') &&
          !Array.from(modal.querySelectorAll('textarea,input')).some(i=>i.value)){
        const y=modal.scrollTop;
        detail(p);
        modal.scrollTop=y;
      }
    }
  }finally{if(id===requestId) loading=false;}
}

function authPage(signup=false){
  modal.close();current=null;
  db={me:null,posts:[]};student=null;names={};units={};
  modal.replaceChildren();
  bar.innerHTML=brand+'<span class="campus-name">СибГУТИ</span>';
  page.innerHTML=`<section class="welcome">
    <div class="intro"><h1>Улучшим <em>СибГУТИ</em><br> вместе</h1>
    <p>Сообщайте о проблемах, предлагайте идеи и следите за ответами университета.</p></div>
    <div class="authbox">
    <h2>${signup?'Регистрация студента':'Вход на платформу'}</h2>
    <p class="hint">${signup?'Имя увидят участники платформы.':'Войдите под своей учётной записью.'}</p>
    <form id="${signup?'register':'login'}">
    ${signup?'<label>Имя и фамилия<input name="display" placeholder="Как вас представить?" autocomplete="name" maxlength="64" required></label>':''}
    <label>Логин<input name="username" autocomplete="username" maxlength="150" required></label>
    <label>Пароль<input type="password" name="${signup?'password1':'password'}" autocomplete="${signup?'new':'current'}-password" ${signup?'minlength="8" placeholder="Не менее 8 символов"':''} required></label>
    ${signup?'<label>Повторите пароль<input type="password" name="password2" autocomplete="new-password" required></label>':''}
    <p id="auth-error" class="error" role="alert"></p>
    <button class="primary">${signup?'Зарегистрироваться':'Войти'} ${icon('arrow')}</button>
    </form>
    <button class="link switch" data-act="${signup?'login':'register'}">${signup?'Уже есть аккаунт? Войти':'Создать аккаунт студента'}</button>
    </div></section>`;
}

function toast(message){
  clearTimeout(toastTimer);
  $('#toast').textContent=message;
  $('#toast').className='shown';
  toastTimer=setTimeout(()=>$('#toast').className='',3000);
}
function when(t){
  const mins=Math.floor((Date.now()-t)/60000);
  if(mins<1) return 'только что';
  if(mins<60) return mins+' мин назад';
  if(mins<1440) return Math.floor(mins/60)+' ч назад';
  return fullDate(t);
}
function fullDate(t){
  return new Date(t).toLocaleString('ru-RU',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'});
}
function avatar(id){
  const initials=names[id].trim().split(/\s+/).slice(0,2).map(s=>s[0]).join('').toUpperCase();
  return `<span class="avatar a${id%8}">${esc(initials)}</span>`;
}
function badge(state){
  return `<span class="badge s${state}">${statuses[state]}</span>`;
}
function opts(labels,selected,offset=0){
  return labels.map((x,i)=>`<option value="${i+offset}" ${selected===i+offset?'selected':''}>${x}</option>`).join('');
}
function resetFilters(){
  category=0;status=-1;sort=0;query='';
}
function setView(t=0){
  modal.close();current=null;tab=t;resetFilters();render();window.scrollTo(0,0);
}
function tabs(){
  return [['Все обращения','Мои обращения','Поддержанные'],['На модерации','Опубликованные','Отклонённые'],['На рассмотрении','В работе','Реализовано']][role];
}
function collection(){
  return db.posts.filter(p=>{
    if(role===1) return [p.state===0,publicPost(p),p.state===4][tab];
    if(role===2) return p.state===tab+1;
    return [publicPost(p),p.author===student,publicPost(p)&&p.supported][tab];
  });
}
function renderBar(){
  const unread=db.notices.some(n=>!n.read);
  const title=role===2?units[db.me.unit]:roles[role];
  bar.innerHTML=`${brand}
    <div class="account">
    <span class="role">${icon(['cap','shield','expert'][role])}${esc(title)}</span>
    ${role?'':`<button data-act="notices" class="bell ${unread?'unread':''}" aria-label="Уведомления">${icon('bell',22)}</button>`}
    <button class="profile" data-act="account" aria-label="Мой профиль">${avatar(student)}<span>${esc(names[student])}</span>${icon('down',16)}</button></div>`;
}

function stats(){
  const total=db.posts.length;
  const done=db.posts.filter(p=>p.state===3).length;
  return `<div class="pilot"><span>Студентов <b>${db.students}</b></span>
    <span>Обращений <b>${total}</b></span><span>С итоговым ответом <b>${done} из ${total} · ${total?Math.round(done*100/total):0}%</b></span></div>`;
}

function render(){
  renderBar();
  const data=collection();
  const available=role===0&&tab===1?[0,1,2,3,4]:[1,2,3];
  page.innerHTML=`
    ${!role?`<section class="hero"><h1>Улучшим <em>СибГУТИ</em> вместе</h1>
    <p>Сообщайте о проблемах, предлагайте идеи<br> и поддерживайте инициативы студентов.</p>
    <button class="primary" data-act="new">${icon('plus',21)}Создать обращение</button></section>`:
    `<section class="desk"><h1>${role===1?'Модерация обращений':'Кабинет эксперта'}</h1>
    <p>${role===1?'Проверьте обращение и выберите, кто его рассмотрит.':'Откройте обращение, чтобы взять его в работу или сообщить о решении.'}</p>${role===1?stats():''}</section>`}
    <div class="layout"><section class="feed">
    <div class="tools"><div class="tabs">${tabs().map((t,i)=>`<button data-act="tab" data-id="${i}" aria-pressed="${i===tab}">${t}</button>`).join('')}</div>
    <label class="sorting">${icon('sort',16)}<select id="sort" aria-label="Порядок обращений">${opts(['Сначала новые','Популярные','Сначала старые'],sort)}</select>${icon('down',14)}</label></div>
    <div id="cards"></div></section>
    <aside><div class="filters">
    <div class="row"><h2>${icon('filter',20)}Фильтры</h2><button class="link" data-act="reset">Сбросить</button></div>
    <label class="search">${icon('search',19)}<input type="search" id="query" placeholder="Поиск обращений" aria-label="Поиск обращений" value="${esc(query)}"></label>
    <h3>Категории</h3><div class="categories">
    ${categories.map((name,i)=>`<button data-act="category" data-id="${i}" aria-pressed="${i===category}">${icon(symbols[i],18)}${name}<span>${data.filter(p=>!i||i===p.cat).length}</span></button>`).join('')}</div>
    ${(!role||role===1&&tab===1)?`<label class="statusfilter">Статус<select id="status"><option value="-1">Все статусы</option>${available.map(i=>`<option value="${i}" ${status===i?'selected':''}>${statuses[i]}</option>`).join('')}</select></label>`:''}</div></aside></div>
    <footer>СибГУТИ · Платформа идей <button data-act="refresh">Обновить ленту</button></footer>`;
  renderCards();
}
function renderCards(){
  const q=query.trim().toLowerCase();
  const posts=collection().filter(p=>(!category||p.cat===category)&&(status<0||status===p.state)&&
    (p.title+' '+p.body+' #'+p.id+' '+names[p.author]).toLowerCase().includes(q));
  posts.sort((a,b)=>sort===1?count(b)-count(a):sort===2?a.time-b.time:b.time-a.time);
  $('#cards').innerHTML=posts.map(p=>`<article data-post="${p.id}">
    ${meta(p)}
    <h2><button class="open" data-act="detail" data-id="${p.id}">${esc(p.title)}</button></h2>
    <p class="excerpt">${esc(p.body)}</p>
    ${role&&p.unit?`<p class="unit">${icon('building',16)}${p.unit}</p>`:''}
    <div class="foot">${actions(p)}${tags(p)}</div></article>`).join('')||
    `<div class="empty">${icon('search',28)}<h2>Здесь пока нет обращений</h2>
    ${category||status!==-1||q?'<button class="link" data-act="reset">Сбросить фильтры</button>':
    !role&&tab!==2?'<button class="link" data-act="new">Создать обращение</button>':
    !role&&tab===2?'<button class="link" data-act="home">Перейти ко всем обращениям</button>':''}</div>`;
}
function meta(p){
  return `<div class="row"><div class="person">${avatar(p.author)}<div><b>${esc(names[p.author])}</b><span class="time">${when(p.time)}</span></div></div>${badge(p.state)}</div>`;
}
function tags(p){
  return `<div class="tags"><span class="${p.idea?'idea':'issue'}">${icon(p.idea?'idea':'issue',15)}${p.idea?'Идея':'Проблема'}</span><span>${categories[p.cat]}</span></div>`;
}
function actions(p,detail=false){
  const values=p.emojis;
  if(!publicPost(p)||role){
    const stats=publicPost(p)?`<span class="stats" aria-label="Поддержка, комментарии и реакции">
      ${icon('like',16)}${count(p)} ${icon('chat',16)}${p.comments.length}
      ${reactions.map((e,i)=>values[i]>0?e+' '+values[i]:'').join(' ')}
    </span>`:'';
    if(detail) return stats;
    const action=role===1&&p.state===0?'Проверить':role===2&&p.state===1?'Рассмотреть':role===2&&p.state===2?'Сообщить решение':'Подробнее';
    return `<div class="actions"><button class="link" data-act="detail" data-id="${p.id}">${action}${icon('arrow',16)}</button>${stats}</div>`;
  }
  const voted=p.supported;
  return `<div class="actions">
    <button class="support" ${p.author===student?'disabled title="Своё обращение поддержать нельзя"':''} data-act="like" data-id="${p.id}" aria-pressed="${voted}">${icon(voted?'check':'like',17)}${p.author===student?'Поддержали':voted?'Поддержано':'Поддержать'} <b>${count(p)}</b></button>
    <button data-act="comments" data-id="${p.id}" aria-label="Комментарии, ${p.comments.length}">${icon('chat',18)}${p.comments.length}</button>
    ${reactions.map((e,i)=>values[i]>0?`<button class="emoji" data-act="emoji" data-id="${p.id}" data-emoji="${i}" aria-pressed="${p.myEmoji===i}">${e} ${values[i]}</button>`:'').join('')}
    <button data-act="react" data-id="${p.id}" aria-label="Добавить реакцию" title="Добавить реакцию">${icon('smile',20)}</button>
    </div>`;
}
function show(title,body){
  modal.innerHTML=`<div class="row modalhead"><h2 id="modal-title">${title}</h2><button class="close" data-act="close" aria-label="Закрыть">${icon('close',22)}</button></div><div class="inside"><p class="error" role="alert"></p>${body}</div>`;
  if(!modal.open) modal.showModal();
  modal.scrollTop=0;
}
function createForm(){
  show('Новое обращение',`<form id="create">
    <div class="choice"><label><input type="radio" name="type" value="issue" checked>${icon('issue')}Проблема</label>
    <label><input type="radio" name="type" value="idea">${icon('idea')}Идея</label></div>
    <label>Категория<select name="cat" required><option value="">Выберите категорию</option>${opts(categories.slice(1),-1,1)}</select></label>
    <label>Заголовок<input name="title" placeholder="Например, не работает проектор в аудитории 305" maxlength="100" required></label>
    <label>Описание<textarea name="body" rows="4" placeholder="Что произошло и где? Какое решение вы предлагаете?" maxlength="1500" required></textarea></label>
    <p class="hint">После проверки модератором обращение появится в общей ленте. Статус можно отслеживать в разделе «Мои обращения».</p>
    <button class="primary">Отправить на модерацию ${icon('arrow')}</button>
    </form>`);
}
function workflow(p){
  if(role===1&&p.state===0) return `<form class="workflow" id="moderate"><h3>Решение модератора</h3>
    <fieldset class="recipients"><legend>Кто рассмотрит обращение?</legend>
    ${Object.entries(units).map(([id,label])=>`<label><input type="radio" name="unit" value="${id}" ${Number(id)===defaultUnit[p.cat]?'checked':''} required><span>${esc(label)}</span></label>`).join('')}
    </fieldset>
    <label>Комментарий модератора<textarea rows="2" name="reply" placeholder="Обязателен при отклонении" maxlength="800"></textarea></label>
    <p class="hint">После публикации комментарий увидят все участники. Причину отклонения увидят только автор и модераторы.</p>
    <div class="buttons"><button class="primary" value="publish">Опубликовать и передать</button>
    <button class="reject" value="reject">Отклонить</button></div></form>`;
  if(role===2&&[1,2].includes(p.state)) return `<form class="workflow" id="expert" data-action="${p.state===1?'start':'finish'}">
    <label>${p.state===1?'План работы':'Ответ автору'}<textarea rows="3" name="reply" placeholder="${p.state===1?'Что вы планируете сделать и когда?':'Что именно сделано? Укажите результат.'}" maxlength="1000" ${p.state===2?'required':''}></textarea></label>
    <button class="primary">${p.state===1?'Взять в работу':'Отправить ответ и завершить'} ${icon('check')}</button></form>`;
  return '';
}
function detail(p,comments=false){
  current=p.id;
  show('Обращение №'+p.id,`${meta(p)}<h2 class="title">${esc(p.title)}</h2>
    <p class="body">${esc(p.body)}</p>
    <div class="foot">${actions(p,true)}${tags(p)}</div>
    ${p.unit?`<p class="unit">${icon('building',17)} Исполнитель · ${esc(p.unit)}</p>`:''}
    ${workflow(p)}
    <section class="history"><h3>История обращения</h3>
    ${p.history.slice().reverse().map(item=>`<div class="event s${item.state}"><b>${statuses[item.state]}</b><small>${fullDate(item.time)}</small>
    <p>${item.state>=2&&item.state<=3?'<strong>Ответ эксперта</strong> · ':''}${esc(item.text)}</p></div>`).join('')}</section>
    ${publicPost(p)?`<section class="discussion"><h3>Комментарии · ${p.comments.length}</h3>
    ${p.comments.map(c=>`<div class="comment">${avatar(c.by)}<div><b>${esc(names[c.by])}</b><small>${when(c.time)}</small><p>${esc(c.text)}</p></div></div>`).join('')}
    <form id="comment"><input aria-label="Комментарий" name="text" required maxlength="500" placeholder="Добавить комментарий"><button class="primary" aria-label="Отправить комментарий">${icon('plane',20)}</button></form></section>`:''}`);
  if(comments&&$('#comment')) $('#comment input').focus();
}

function account(){
  const description=role===2?roles[role]+' · '+units[db.me.unit]:roles[role];
  show('Мой профиль',`<div class="person">${avatar(student)}<div><b>${esc(names[student])}</b>
    <p class="hint">@${esc(db.me.username)} · ${esc(description)}</p></div></div>
    <div class="buttons">${db.me.admin?'<a class="link" href="/admin/">Управление ролями</a>':''}
    <button class="reject" data-act="logout">Выйти из аккаунта</button></div>`);
}

function notifications(){
  const list=db.notices;
  show('Уведомления',list.map(n=>`<button class="notice menuitem ${n.read?'':'fresh'}" data-act="detail" data-id="${n.id}"><b>${esc(n.text)}</b><span>№${n.id} · ${esc(db.posts.find(p=>p.id===n.id)?.title||'Обращение')}</span><small>${fullDate(n.time)}</small></button>`).join('')||'<p>Новых уведомлений пока нет.</p>');
  if(list.some(n=>!n.read)) change('read',{last:list[0].noticeId});
}

document.addEventListener('submit',event=>{
  event.preventDefault();
  const form=event.target;
  const data=new FormData(form);
  if(form.id==='login'||form.id==='register'){
    change(form.id,data);
    return;
  }
  if(form.id==='create'){
    change('posts',data,result=>{
      setView(1);
      detail(db.posts.find(p=>p.id===result.id));
    });
    return;
  }
  const action=form.id==='expert'?form.dataset.action:
    form.id==='moderate'?event.submitter?.value||'publish':'comment';
  change('posts/'+current+'/'+action,data,result=>{
    const p=db.posts.find(x=>x.id===result.id);
    if(!p) return;
    if(action!=='comment') setView(role===1?(p.state===4?2:1):p.state-1);
    detail(p,action==='comment');
  });
});

document.addEventListener('input',e=>{
  if(e.target.setCustomValidity) e.target.setCustomValidity('');
  if(e.target.id==='query'){query=e.target.value;renderCards();}
});
document.addEventListener('change',e=>{
  if(e.target.id==='status') status=Number(e.target.value);
  else if(e.target.id==='sort') sort=Number(e.target.value);
  else return;
  renderCards();
});
document.addEventListener('click',e=>{
  const button=e.target.closest('[data-act]');
  const act=button?.dataset.act;
  if(act!=='react') $('.picker')?.remove();
  if(!button) return;
  const id=Number(button.dataset.id);
  const p=db.posts.find(x=>x.id===id);
  switch(act){
    case 'home': db.me?setView():authPage();break;
    case 'login': authPage();break;
    case 'register': authPage(true);break;
    case 'logout': change('logout',{});break;
    case 'refresh': refresh(true).then(()=>toast('Лента обновлена')).catch(report);break;
    case 'tab': tab=id;resetFilters();render();break;
    case 'account': account();break;
    case 'notices': notifications();break;
    case 'new': createForm();break;
    case 'close': modal.close();break;
    case 'detail': case 'comments': detail(p,act==='comments');break;
    case 'category': category=id;render();break;
    case 'reset': resetFilters();render();break;
    case 'like': case 'emoji': {
      const emoji=Number(button.dataset.emoji);
      const value=act==='like'?Number(!p.supported):p.myEmoji===emoji?-1:emoji;
      change('posts/'+id+'/'+act,{value},()=>{
        const post=db.posts.find(x=>x.id===id);
        const area=$('#modal .actions');
        if(modal.open && area && current===id && post) area.outerHTML=actions(post,true);
      });
      break;
    }
    case 'react': {
      const wasOpen=button.parentElement.querySelector('.picker');
      $('.picker')?.remove();
      if(wasOpen) break;
      button.insertAdjacentHTML('afterend',`<div class="picker">${reactions.map((v,i)=>`<button data-act="emoji" data-id="${id}" data-emoji="${i}" aria-pressed="${p.myEmoji===i}">${v}</button>`).join('')}</div>`);
      break;
    }
  }
});
modal.addEventListener('close',()=>{if(!modal.open) current=null;});
modal.addEventListener('click',e=>{
  if(e.target!==modal) return;
  const r=modal.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) modal.close();
});

refresh(true).catch(error=>{
  page.innerHTML='<div class="empty"><p>Сервер недоступен. Откройте платформу через адрес сервера.</p><button class="link" data-act="refresh">Попробовать снова</button></div>';
  report(error);
});
setInterval(()=>{
  if(db.me) refresh().catch(()=>toast('Связь прервана. Повторим через 10 секунд.'));
},10000);
document.addEventListener('visibilitychange',()=>{
  if(!document.hidden && db.me) refresh().catch(report);
});
