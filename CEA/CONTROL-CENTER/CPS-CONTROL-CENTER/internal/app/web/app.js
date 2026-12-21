'use strict';

const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => Array.from(root.querySelectorAll(s));
const app = { state: null, page: 'overview', selectedRoomId: 'room-living', mapMode: 'rooms', deviceQuery: '', deviceStatus: 'ALL', roomQuery: '', eventQuery: '', settingsTab: 'general', modalReturnFocus: null, lastLoad: null };

const NAV_LABELS = { overview: 'Обзор', spaces: 'Пространство', devices: 'Устройства', control: 'Управление', security: 'Безопасность', environment: 'Среда / CEA', resources: 'Ресурсы', automation: 'Автоматизация', events: 'Журнал событий', system: 'Состояние системы', settings: 'Настройки' };
const TYPE_ICONS = { 'Температура':'i-thermo', 'Влажность':'i-water', 'Освещение':'i-grid', 'Климат':'i-thermo', 'Вентиляция':'i-wind', 'Насос':'i-water', 'Контакт двери':'i-shield', 'Движение':'i-shield', 'Протечка':'i-water', 'Освещённость':'i-grid', 'Камера':'i-camera' };

function esc(value) { return String(value ?? '').replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c])); }
function icon(name, cls = '') { return `<svg${cls ? ` class="${esc(cls)}"` : ''} aria-hidden="true"><use href="#${esc(name)}"></use></svg>`; }
function statusClass(status) {
  const s = String(status || 'UNKNOWN').toUpperCase();
  if (['CRITICAL','FAULT','FAILED','ACTIVE','OFFLINE'].includes(s)) return 'critical';
  if (['WARNING','NEW','DEGRADED','STALE'].includes(s)) return 'warning';
  if (['UNKNOWN','STOPPED','CONNECTING'].includes(s)) return 'unknown';
  if (['PAUSED','ACKNOWLEDGED'].includes(s)) return 'neutral';
  return '';
}
function statusLabel(status) {
  const map = { ONLINE:'ONLINE', OFFLINE:'OFFLINE', UNKNOWN:'UNKNOWN', WARNING:'WARNING', STALE:'STALE', CRITICAL:'CRITICAL', FAULT:'FAULT', RUNNING:'RUNNING', STOPPED:'STOPPED', STARTING:'STARTING', DEGRADED:'DEGRADED', FAILED:'FAILED', ACTIVE:'АКТИВНА', New:'НОВОЕ', Acknowledged:'ПОДТВЕРЖДЕНО', Resolved:'УСТРАНЕНО', Suppressed:'ПОДАВЛЕНО', IDLE:'ОЖИДАНИЕ', PAUSED:'ПАУЗА', WAITING:'ОЖИДАНИЕ', SIMULATED:'СИМУЛЯЦИЯ', DEMO:'DEMO' };
  return map[status] || String(status || 'UNKNOWN').toUpperCase();
}
function pill(status, label = statusLabel(status), extra = '') { return `<span class="status-pill ${statusClass(status)} ${extra}">${esc(label)}</span>`; }
function fmtNum(v, digits = 1) { if (v === null || v === undefined || v === '') return '—'; const n = Number(v); return Number.isFinite(n) ? n.toLocaleString('ru-RU', { minimumFractionDigits: digits, maximumFractionDigits: digits }) : '—'; }
function fmtTime(value) { if (!value) return 'Нет данных'; const d = new Date(value); if (Number.isNaN(d.getTime())) return 'Нет данных'; return d.toLocaleTimeString('ru-RU', {hour:'2-digit',minute:'2-digit',second:'2-digit'}); }
function fmtDate(value) { if (!value) return '—'; const d = new Date(value); if (Number.isNaN(d.getTime())) return '—'; return d.toLocaleDateString('ru-RU', {day:'2-digit',month:'short'}); }
function age(value) { if (!value) return 'нет данных'; const sec = Math.max(0, Math.floor((Date.now() - new Date(value).getTime()) / 1000)); if (!Number.isFinite(sec)) return 'нет данных'; if (sec < 60) return `${sec} с назад`; if (sec < 3600) return `${Math.floor(sec/60)} мин назад`; if (sec < 86400) return `${Math.floor(sec/3600)} ч назад`; return `${Math.floor(sec/86400)} д назад`; }
function roomById(id) { return app.state?.rooms?.find(r => r.id === id); }
function deviceById(id) { return app.state?.devices?.find(d => d.id === id); }
function roomDevices(roomId) { return (app.state?.devices || []).filter(d => !roomId || d.room_id === roomId); }
function activeAlarms() { return (app.state?.alarms || []).filter(a => !['Resolved','Suppressed'].includes(a.state)); }
function pendingAlarms() { return activeAlarms().filter(a => a.state !== 'Acknowledged'); }
function iconForDevice(d) { return TYPE_ICONS[d.type] || 'i-device'; }
function labelForRoom(room) { return room ? `${room.building} / ${room.floor}` : 'Без помещения'; }
function lastSeenLabel(d) { return d.last_seen && new Date(d.last_seen).getTime() > 0 ? age(d.last_seen) : 'Нет телеметрии'; }
function eventLevelClass(level) { return ['CRITICAL','ERROR'].includes(String(level).toUpperCase()) ? 'critical' : ['WARNING','WARN'].includes(String(level).toUpperCase()) ? 'warning' : ''; }

async function request(path, method = 'GET', payload) {
  const options = { method, headers: { 'Accept':'application/json' } };
  if (payload !== undefined) { options.headers['Content-Type'] = 'application/json'; options.body = JSON.stringify(payload); }
  let response;
  try { response = await fetch(path, options); }
  catch (e) { throw new Error('Сервер недоступен. Проверьте, запущен ли CPS Control Center.'); }
  const type = response.headers.get('content-type') || '';
  const data = type.includes('application/json') ? await response.json() : null;
  if (!response.ok) throw new Error(data?.error?.message || `HTTP ${response.status}`);
  return data;
}
async function loadState({ quiet = false } = {}) {
  try {
    const next = await request('/api/state');
    app.state = next; app.lastLoad = new Date();
    if (!quiet || !$('#modalRoot').firstElementChild) render(); else updateGlobalIndicators();
    return true;
  } catch (err) {
    if (!quiet) $('#pageContent').innerHTML = `<div class="panel empty-state">${icon('i-alert')}<b>Не удалось загрузить состояние</b><p>${esc(err.message)}</p><button class="btn btn-primary" data-action="reload-state">Повторить</button></div>`;
    return false;
  }
}
async function mutate(path, method, payload, successMessage) {
  try { await request(path, method, payload); await loadState({quiet:true}); if ($('#modalRoot').firstElementChild) closeModal(); render(); toast(successMessage || 'Изменения сохранены.', 'success'); return true; }
  catch (err) { toast(err.message, 'error'); return false; }
}
function toast(message, type = 'success') {
  const node = document.createElement('div'); node.className = `toast${type === 'error' ? ' error' : type === 'warning' ? ' warning' : ''}`;
  node.innerHTML = `${icon(type === 'error' ? 'i-alert' : type === 'warning' ? 'i-alert' : 'i-check')}<span>${esc(message)}</span><button aria-label="Закрыть уведомление">×</button>`;
  $('#toastStack').append(node);
  const close = () => node.remove(); node.querySelector('button').addEventListener('click', close); window.setTimeout(close, 5000);
}
function updateGlobalIndicators() {
  if (!app.state) return;
  $('#sidebarSite').textContent = app.state.site.name;
  $('#navRoomCount').textContent = app.state.rooms.length;
  $('#navDeviceCount').textContent = app.state.devices.length;
  $('#navAlarmCount').textContent = pendingAlarms().length;
  $('#notificationDot').classList.toggle('on', pendingAlarms().length > 0);
  $('#footerUpdated').textContent = `Модель обновлена: ${fmtTime(app.state.updated_at)} · DEMO`;
  $('#hubStatus').textContent = 'ONLINE';
}
function render() {
  if (!app.state) return;
  updateGlobalIndicators();
  $('#currentSection').textContent = NAV_LABELS[app.page] || 'Обзор';
  $$('#mainNav [data-page], #mobileBottomNav [data-page]').forEach(b => b.classList.toggle('active', b.dataset.page === app.page));
  const page = ({ overview: overviewPage, spaces: spacesPage, devices: devicesPage, control: controlPage, security: securityPage, environment: environmentPage, resources: resourcesPage, automation: automationPage, events: eventsPage, system: systemPage, settings: settingsPage })[app.page] || overviewPage;
  $('#pageContent').innerHTML = page();
}
function heading(eyebrow, title, subtitle, actions = '') {
  return `<div class="page-heading"><div><p class="eyebrow"><span class="eyebrow-line"></span>${esc(eyebrow)}</p><h1 class="page-title">${esc(title)}</h1><p class="page-subtitle">${esc(subtitle)}</p></div><div class="heading-actions">${actions}</div></div>`;
}
function sectionHead(title, meta = '', action = '') { return `<div class="section-title-row"><h2 class="section-title">${esc(title)}</h2><span class="spacer"></span>${meta ? `<span class="section-meta">${esc(meta)}</span>` : ''}${action}</div>`; }
function panel(title, content, meta = '', action = '', extra = '') { return `<section class="panel ${extra}"><div class="panel-head"><h2>${esc(title)}</h2><span class="spacer"></span>${meta ? `<span class="section-meta">${esc(meta)}</span>` : ''}${action}</div><div class="panel-body">${content}</div></section>`; }
function kpi(label, value, unit, foot, iconName, tint = '') { return `<article class="kpi-card"><div class="kpi-top"><span>${esc(label)}</span><span class="kpi-icon ${tint}">${icon(iconName)}</span></div><div class="kpi-value-row"><strong class="kpi-value">${esc(value)}</strong>${unit ? `<span class="kpi-unit">${esc(unit)}</span>` : ''}</div><div class="kpi-foot">${foot}</div></article>`; }
function roomStatus(room) { if (room.status === 'OFFLINE') return 'critical'; if (room.status === 'WARNING') return 'warning'; return ''; }
function roomCard(room, compact = false) {
  const ds = roomDevices(room.id); const alarms = activeAlarms().filter(a => a.room_id === room.id); const sel = app.selectedRoomId === room.id;
  return `<article class="room-card ${sel ? 'selected' : ''}" data-action="select-room" data-id="${esc(room.id)}" tabindex="0" role="button" aria-label="Открыть помещение ${esc(room.name)}"><div class="room-card-top"><div><h3>${esc(room.name)}</h3><small>${esc(labelForRoom(room))} · ${fmtNum(room.area_m2,1)} м²</small></div>${pill(room.status, statusLabel(room.status))}</div><div class="room-mini-plan"><i></i><i></i><i></i><i></i></div><div class="room-card-metrics"><span>Темп.<b>${fmtNum(room.temperature,1)}°</b></span><span>RH<b>${fmtNum(room.humidity,0)}%</b></span><span>Устр.<b>${ds.length}</b></span>${alarms.length ? `<span class="danger-text">Тревоги <b>${alarms.length}</b></span>` : ''}</div></article>`;
}
function roomMap() {
  const rooms = app.state.rooms;
  return `<div class="room-map"><div class="map-rooms">${rooms.map(r => {
    const alarms = activeAlarms().filter(a => a.room_id === r.id); const cls = alarms.some(a=>a.severity==='CRITICAL') ? 'critical' : alarms.length || r.status==='WARNING' ? 'warning' : '';
    return `<button class="map-room ${cls} ${app.selectedRoomId===r.id?'selected':''}" data-action="select-room" data-id="${esc(r.id)}"><span class="map-room-name">${esc(r.name)}</span><span class="map-room-foot"><span class="map-room-temp">${r.temperature ? `${fmtNum(r.temperature,1)} °C` : '—'} · ${r.humidity ? `${fmtNum(r.humidity,0)}%` : '—'}</span><i class="room-dot ${cls}"></i></span></button>`;
  }).join('')}</div></div><div class="map-legend"><span><i></i> В норме</span><span><i class="warn"></i> Предупреждение</span><span><i class="crit"></i> Тревога / OFFLINE</span><span class="muted">Все значения DEMO</span></div>`;
}
function selectedRoomDetail() {
  const room = roomById(app.selectedRoomId) || app.state.rooms[0]; if (!room) return `<div class="room-detail">Помещения не созданы.</div>`;
  const devices = roomDevices(room.id); const alerts = activeAlarms().filter(a => a.room_id === room.id);
  return `<div class="room-detail"><div class="room-detail-head"><div><h3>${esc(room.name)}</h3><p>${esc(labelForRoom(room))} · ${fmtNum(room.area_m2,1)} м² · ${devices.length} устройств</p></div><button class="btn btn-xs btn-subtle" data-action="room-details" data-id="${esc(room.id)}">Открыть комнату ${icon('i-chevron')}</button></div><div class="room-metrics"><div class="room-metric"><span>Температура</span><b>${room.temperature ? fmtNum(room.temperature,1)+'°' : '—'}</b></div><div class="room-metric"><span>Влажность</span><b>${room.humidity ? fmtNum(room.humidity,0)+'%' : '—'}</b></div><div class="room-metric"><span>Освещение</span><b>${esc(room.light || 'UNKNOWN')}</b></div></div><div class="room-devices-row"><span>${alerts.length ? `<b class="amber-text">${alerts.length} события требуют внимания</b>` : 'Событий по помещению нет'}</span><button class="text-link" data-action="show-room-devices" data-id="${esc(room.id)}">Устройства (${devices.length}) →</button></div></div>`;
}
function cameraPanel() { return `<div class="camera-preview"><span class="camera-badge">DEMO · NO STREAM</span><div class="camera-center">${icon('i-camera')}<strong>Видеопоток не подключён</strong><small>Камеры не интегрированы в прототип</small></div><span class="camera-time">CAM-01 · Main entrance</span><span class="camera-lock">${icon('i-shield')} NO SIGNAL</span></div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-camera')}</span><span class="resource-copy"><b>Входная зона</b><small>Видеоканал · демонстрационная карточка</small></span></div>${pill('OFFLINE','NOT CONNECTED')}</div><button class="btn btn-subtle btn-full mt-7" data-action="camera-info">Конфигурация камер ${icon('i-chevron')}</button>`; }
function alarmRow(a, compact = false) {
  const severity = a.severity === 'CRITICAL' ? 'critical' : a.severity === 'WARNING' ? 'warning' : '';
  return `<div class="mini-row"><span class="mini-row-icon ${severity}">${icon(a.severity==='CRITICAL'?'i-alert':'i-shield')}</span><div class="mini-row-content"><strong>${esc(a.title)}</strong><p>${esc(a.description)}</p><small>${esc(a.source)} · ${age(a.raised_at)} · ${esc(a.state)}</small>${a.state !== 'Acknowledged' && a.state !== 'Resolved' ? `<button class="mini-row-action" data-action="ack-alarm" data-id="${esc(a.id)}">Подтвердить</button>` : `<small class="teal-text">Оператор подтвердил · причина не считается устранённой</small>`}</div>${pill(a.severity, statusLabel(a.severity))}</div>`;
}
function weatherPanel() {
  const w = app.state.weather;
  return `<div class="weather-summary"><div><div class="weather-temp">${fmtNum(w.temperature,1)}<small> °C</small></div><div class="weather-note">Наружная температура · ${esc(w.status)} <br>Обновлено ${age(w.updated_at)}</div></div><span class="weather-icon">${icon('i-wind')}</span></div><div class="weather-grid"><div class="weather-item"><span>Влажность</span><b>${fmtNum(w.humidity,0)} %</b></div><div class="weather-item"><span>Давление</span><b>${fmtNum(w.pressure,1)} hPa</b></div><div class="weather-item"><span>Ветер</span><b>${fmtNum(w.wind_ms,1)} м/с</b></div><div class="weather-item"><span>Направление</span><b>${esc(w.wind_direction)}</b></div></div><div class="callout-inline mt-11">${icon('i-alert')}Внешняя погода и реальная метеостанция не подключены; значения синтетические.</div>`;
}
function sparkline(values) {
  if (!values?.length) return '';
  const max = Math.max(...values, 1), min = Math.min(...values, 0), range = Math.max(1, max-min);
  const pts = values.map((v,i) => `${(i/(values.length-1||1))*220},${38-((v-min)/range)*31}`).join(' ');
  const area = `0,42 ${pts} 220,42`;
  return `<svg class="sparkline" viewBox="0 0 220 44" preserveAspectRatio="none" aria-label="Демонстрационный график мощности"><polygon class="area" points="${area}"></polygon><polyline points="${pts}"></polyline></svg>`;
}
function eventLine(e) {
  return `<div class="event-line"><span class="event-marker"><i class="${eventLevelClass(e.level)}"></i></span><div class="event-line-content"><b>${esc(e.message)}</b><small><span>${fmtTime(e.time)}</span><span>${esc(e.category)}</span><span>${esc(e.source)}</span></small></div>${pill(e.level, statusLabel(e.level))}</div>`;
}
function automationRow(a) {
  return `<div class="automation-row"><span class="automation-icon ${a.enabled?'active':''}">${icon('i-sliders')}</span><div class="automation-copy"><b>${esc(a.name)}</b><small>${esc(a.trigger)} · ${esc(a.status)}</small></div><button class="mini-switch" data-action="toggle-automation" data-id="${esc(a.id)}" aria-label="${a.enabled?'Приостановить':'Включить'} сценарий ${esc(a.name)}" aria-checked="${a.enabled}"></button></div>`;
}
function chartSVG(values, opts = {}) {
  const width=720,height=190,left=38,right=12,top=10,bottom=25,plotW=width-left-right,plotH=height-top-bottom;
  const max=Math.max(...values,1)*1.12,min=0,range=max-min;
  const points=values.map((v,i)=>`${left+(i/(values.length-1||1))*plotW},${top+plotH-((v-min)/range)*plotH}`).join(' ');
  const area=`${left},${top+plotH} ${points} ${left+plotW},${top+plotH}`;
  const grids=[0,1,2,3].map(i=>{const y=top+i*(plotH/3);return `<line class="gridline" x1="${left}" y1="${y}" x2="${width-right}" y2="${y}"></line><text x="${left-7}" y="${y+3}" text-anchor="end">${Math.round(max*(1-i/3))}</text>`;}).join('');
  const labels=['−19ч','−14ч','−9ч','−4ч','сейчас'];
  return `<svg class="large-chart" viewBox="0 0 ${width} ${height}" role="img" aria-label="Синтетический ряд измерений"><g>${grids}</g><polygon class="area" points="${area}"></polygon><polyline class="line" points="${points}"></polyline>${labels.map((l,i)=>`<text x="${left+(i/4)*plotW}" y="${height-5}" text-anchor="${i===0?'start':i===4?'end':'middle'}">${l}</text>`).join('')}</svg>`;
}
function overviewPage() {
  const devices=app.state.devices, online=devices.filter(d=>d.status==='ONLINE').length, alarms=pendingAlarms().length, rooms=app.state.rooms;
  const critical=activeAlarms().filter(a=>a.severity==='CRITICAL').length;
  const actions=`<button class="btn btn-subtle" data-action="add-room">${icon('i-plus')} Помещение</button><button class="btn btn-primary" data-action="add-device">${icon('i-plus')} Устройство</button>`;
  const left = `<div class="stack">${panel('Видеонаблюдение',cameraPanel(),'0/0 каналов')}${panel('Охрана и события',activeAlarms().length?activeAlarms().slice(0,3).map(a=>alarmRow(a,true)).join(''):`<div class="empty-state">${icon('i-shield')}Нет активных событий</div>`,`${alarms} требуют внимания`,'<button class="text-link" data-page="security">Все события →</button>')}</div>`;
  const center = `<div class="stack">${panel('План объекта',`<div class="map-toolbar"><div class="segmented"><button class="${app.mapMode==='site'?'active':''}" data-action="map-mode" data-mode="site">Участок</button><button class="${app.mapMode==='buildings'?'active':''}" data-action="map-mode" data-mode="buildings">Строения</button><button class="${app.mapMode==='rooms'?'active':''}" data-action="map-mode" data-mode="rooms">Комнаты</button></div><span class="section-meta">${rooms.length} зон · интерактивная схема</span></div>${app.mapMode==='rooms'?roomMap():mapModePlaceholder(app.mapMode)}${app.mapMode==='rooms'?selectedRoomDetail():''}`,'Схема DEMO')}${panel('Активные процессы',app.state.automations.slice(0,3).map(automationRow).join(''),`${app.state.automations.filter(a=>a.enabled).length} включено`,'<button class="text-link" data-page="automation">Управление →</button>')}</div>`;
  const right = `<div class="stack right-stack">${panel('Метеогеостанция',weatherPanel(),'DEMO')}${panel('Энергия и вода',`<div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-bolt')}</span><span class="resource-copy"><b>Текущая мощность</b><small>Синтетическое измерение</small></span></div><div class="resource-value">${fmtNum(app.state.resources.power_w,0)} <small>W</small></div></div>${sparkline(app.state.resources.power_history_w)}<div class="resource-line"><div class="resource-left"><span class="resource-icon water">${icon('i-water')}</span><span class="resource-copy"><b>Вода за сегодня</b><small>Демонстрационный расход</small></span></div><div class="resource-value">${fmtNum(app.state.resources.water_today_l,0)} <small>литров</small></div></div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-chart')}</span><span class="resource-copy"><b>Энергия сегодня</b><small>Демонстрационный счётчик</small></span></div><div class="resource-value">${fmtNum(app.state.resources.energy_today_kwh,1)} <small>kWh</small></div></div><button class="btn btn-subtle btn-full mt-8" data-page="resources">Подробная аналитика ${icon('i-chevron')}</button>`,'Счётчики DEMO')}</div>`;
  const lower=`<div class="lower-grid"><div class="panel"><div class="panel-head"><h2>Последние события</h2><span class="spacer"></span><span class="section-meta">${app.state.events.length} записей</span><button class="text-link" data-page="events">Открыть журнал →</button></div><div class="panel-body">${app.state.events.slice(0,5).map(eventLine).join('')}</div></div><div class="panel"><div class="panel-head"><h2>Контур готовности</h2><span class="spacer"></span>${pill('DEMO','SIMULATION ONLY','warning')}</div><div class="panel-body"><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-device')}</span><span class="resource-copy"><b>Локальный API</b><small>Модель состояния / JSON</small></span></div>${pill('RUNNING')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon water">${icon('i-water')}</span><span class="resource-copy"><b>Физические адаптеры</b><small>Ни один не подключён</small></span></div>${pill('STOPPED')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-shield')}</span><span class="resource-copy"><b>Авторизация</b><small>Предварительный локальный прототип</small></span></div>${pill('UNKNOWN','NOT IMPLEMENTED','unknown')}</div><div class="callout-inline">${icon('i-alert')}Не публикуйте сервер в недоверенную сеть: аутентификация пока не реализована.</div></div></div></div>`;
  return `${heading('Оперативная картина','Ситуационный центр','Единый обзор пространства, устройств, тревог и инженерных ресурсов. Все значения в этом прототипе синтетические.',actions)}<div class="kpi-grid">${kpi('Помещения',rooms.length,`/ ${rooms.filter(r=>r.status==='ONLINE').length} ONLINE`,`<strong>${rooms.filter(r=>r.status==='WARNING'||r.status==='OFFLINE').length} требуют проверки</strong>`,'i-home')}${kpi('Устройства ONLINE',online,`/ ${devices.length} зарегистрировано`,`<strong>${devices.length-online} offline / unknown</strong>`,'i-device','purple')}${kpi('Активные тревоги',alarms,critical?`/ ${critical} critical`:'в очереди оператора',critical?`<strong class="amber-text">${critical} критическое событие</strong>`:'<strong>Оперативный контроль</strong>','i-alert',critical?'red':'amber')}${kpi('Мощность',fmtNum(app.state.resources.power_w,0),'W',`<strong class="amber-text">DEMO</strong> синтетическое измерение`,'i-bolt','amber')}</div><div class="dashboard-grid">${left}${center}${right}</div>${lower}`;
}
function mapModePlaceholder(mode) {
  const title=mode==='site'?'Участок · обзор зон':'Строения · группы помещений';
  const groups=mode==='site'?[['Главное здание','4 помещения'],['Тепличный блок','1 зона CEA'],['Мастерская','1 инженерная зона']]:[['Главное здание','3 комнаты'],['Мастерская','1 помещение'],['Тепличный блок','1 зона CEA'],['Инженерный контур','1 помещение']];
  return `<div class="room-map"><div class="map-rooms">${groups.map((g,i)=>`<button class="map-room ${i===2?'warning':''}" data-action="map-mode" data-mode="rooms"><span class="map-room-name">${esc(g[0])}</span><span class="map-room-foot"><span>${esc(g[1])}</span><i class="room-dot ${i===2?'warning':''}"></i></span></button>`).join('')}</div></div><div class="callout-inline mt-10">${icon('i-map')}${esc(title)} · схематическое представление, не геопривязанная карта</div>`;
}
function spacesPage() {
  const q=app.roomQuery.toLowerCase(); const rooms=app.state.rooms.filter(r=>`${r.name} ${r.building} ${r.floor} ${r.type}`.toLowerCase().includes(q));
  const actions=`<button class="btn btn-primary" data-action="add-room">${icon('i-plus')} Добавить помещение</button>`;
  const room=roomById(app.selectedRoomId); const right=room?`<div class="panel"><div class="panel-head"><h2>Помещение</h2><span class="spacer"></span>${pill(room.status)}</div><div class="panel-body"><h3 class="detail-title">${esc(room.name)}</h3><p class="muted room-subtitle">${esc(labelForRoom(room))} · ${fmtNum(room.area_m2,1)} м² · ${esc(room.type)}</p><div class="room-detail mt-15">${selectedRoomDetail()}</div><div class="divider"></div><h3 class="subsection-title">Устройства в помещении</h3>${roomDevices(room.id).length?roomDevices(room.id).map(d=>`<div class="resource-line"><div class="resource-left"><span class="table-icon">${icon(iconForDevice(d))}</span><span class="resource-copy"><b>${esc(d.name)}</b><small>${esc(d.type)} · ${esc(d.protocol)}</small></span></div><button class="btn btn-xs btn-subtle" data-action="device-details" data-id="${esc(d.id)}">Открыть</button></div>`).join(''):`<div class="empty-state">Устройства не назначены</div>`}<button class="btn btn-subtle btn-full mt-8" data-action="add-device" data-room-id="${esc(room.id)}">${icon('i-plus')} Добавить устройство</button><div class="divider"></div><div class="table-actions"><button class="btn btn-xs" data-action="edit-room" data-id="${esc(room.id)}">Изменить</button><button class="btn btn-xs btn-danger" data-action="delete-room" data-id="${esc(room.id)}">Удалить</button></div></div></div>`:`<div class="panel empty-state">Выберите помещение, чтобы открыть детали.</div>`;
  return `${heading('Пространственная модель','Территории и помещения','Демонстрационная иерархия объектов. Вы можете добавлять комнаты и назначать им записи устройств.',actions)}<div class="filter-row"><label class="filter-search">${icon('i-search')}<input id="roomSearch" type="search" placeholder="Найти помещение, здание или тип…" value="${esc(app.roomQuery)}"></label><span class="section-meta">${rooms.length} из ${app.state.rooms.length} помещений</span><button class="btn btn-subtle" data-action="map-mode" data-mode="rooms">${icon('i-map')} Схема</button></div><div class="page-split"><div><div class="room-grid">${rooms.map(r=>roomCard(r)).join('')}</div>${rooms.length===0?'<div class="empty-state">Помещения не найдены.</div>':''}</div><aside class="side-summary">${right}<div class="notice-box">${icon('i-alert')}<p><strong>Пространственная модель DEMO</strong>Планы и площади — редактируемые демонстрационные записи. Геометрический редактор плана и реальные CAD-подложки ещё не реализованы.</p></div></aside></div>`;
}
function deviceRow(d) {
  const room=roomById(d.room_id); const actionButton=d.commandable?`<button class="btn btn-xs" data-action="device-control-open" data-id="${esc(d.id)}">${d.capability==='switch'?(d.value==='ON'?'Выключить':'Включить'):'Настроить'}</button>`:'';
  return `<tr><td><div class="table-primary"><span class="table-icon ${statusClass(d.status)}">${icon(iconForDevice(d))}</span><span><b>${esc(d.name)}</b><small>${esc(d.id)}</small></span></div></td><td>${esc(d.type)}</td><td>${esc(room?.name || '—')}<small class="table-muted table-subtext">${esc(d.protocol)}</small></td><td>${pill(d.status)}</td><td><span class="state-label">${esc(d.value)}${d.unit?' '+esc(d.unit):''}</span>${d.target?`<small class="table-muted table-subtext">Цель: ${esc(d.target)}${d.unit?' '+esc(d.unit):''}</small>`:''}</td><td class="table-muted">${lastSeenLabel(d)}</td><td><div class="table-actions">${actionButton}<button class="btn btn-xs btn-subtle" data-action="device-details" data-id="${esc(d.id)}">${icon('i-settings')}</button></div></td></tr>`;
}
function devicesPage() {
  let devices=app.state.devices.filter(d=>`${d.name} ${d.type} ${d.id} ${d.protocol} ${roomById(d.room_id)?.name||''}`.toLowerCase().includes(app.deviceQuery.toLowerCase()));
  if (app.deviceStatus!=='ALL') devices=devices.filter(d=>d.status===app.deviceStatus);
  const roomOptions=app.state.rooms.map(r=>`<option value="${esc(r.id)}">${esc(r.name)}</option>`).join('');
  return `${heading('Реестр оборудования','Устройства','Единый реестр сенсоров, исполнительных механизмов и узлов. Ни один реальный протокол сейчас не подключён.',`<button class="btn btn-primary" data-action="add-device">${icon('i-plus')} Добавить устройство</button>`)}<div class="kpi-grid">${kpi('Всего записей',app.state.devices.length,'устройств','<strong>DEMO</strong> локальный реестр','i-device')}${kpi('ONLINE',app.state.devices.filter(d=>d.status==='ONLINE').length,'устройств','<strong>Синтетическое состояние</strong>','i-check')}${kpi('Не в норме',app.state.devices.filter(d=>['OFFLINE','WARNING','FAULT'].includes(d.status)).length,'устройств','<strong class="amber-text">Требуют проверки</strong>','i-alert','amber')}${kpi('Адаптеры',0,'подключено','<strong class="amber-text">MQTT / Modbus: STOPPED</strong>','i-sliders','purple')}</div><div class="panel"><div class="panel-head"><h2>Инвентаризация</h2><span class="spacer"></span><span class="section-meta">${devices.length} записей</span><button class="btn btn-xs btn-subtle" data-action="export-devices">Экспорт JSON</button></div><div class="panel-body"><div class="filter-row"><label class="filter-search">${icon('i-search')}<input id="deviceSearch" type="search" placeholder="Поиск по имени, ID, комнате…" value="${esc(app.deviceQuery)}"></label><select class="select-control" id="deviceStatusFilter" aria-label="Фильтр по состоянию"><option value="ALL">Все состояния</option>${['ONLINE','WARNING','OFFLINE','UNKNOWN'].map(s=>`<option value="${s}" ${app.deviceStatus===s?'selected':''}>${s}</option>`).join('')}</select></div><div class="table-wrap mobile-scroll"><table class="data-table"><thead><tr><th>Устройство</th><th>Тип</th><th>Расположение / протокол</th><th>Связь</th><th>Значение / цель</th><th>Последний контакт</th><th></th></tr></thead><tbody>${devices.map(deviceRow).join('')}</tbody></table>${devices.length===0?'<div class="empty-state">Устройства не найдены.</div>':''}</div><div class="callout-inline mt-12">${icon('i-alert')}Новые записи имеют статус UNKNOWN до появления подтверждённой телеметрии. Сканирование сети здесь не выполняется.</div></div></div>`;
}
function controlDeviceCard(d) {
  const canSwitch=d.capability==='switch'; const setpoint=d.capability==='setpoint';
  return `<article class="control-device"><div class="control-device-top"><span class="table-icon">${icon(iconForDevice(d))}</span><div><b>${esc(d.name)}</b><small>${esc(roomById(d.room_id)?.name||'Без помещения')} · ${esc(d.type)}</small></div>${pill(d.status)}</div><div class="control-current"><strong>${esc(d.value)}</strong><span>${esc(d.unit||'')}</span></div><div class="control-device-foot"><small>Цель: ${esc(d.target||'—')}</small>${canSwitch?`<button class="btn btn-xs ${d.value==='ON'?'btn-danger':'btn-primary'}" data-action="command" data-id="${esc(d.id)}" data-value="${d.value==='ON'?'OFF':'ON'}" ${d.status!=='ONLINE'?'disabled':''}>${d.value==='ON'?'Выключить':'Включить'}</button>`:setpoint?`<button class="btn btn-xs" data-action="device-details" data-id="${esc(d.id)}">Уставка</button>`:`<button class="btn btn-xs btn-subtle" data-action="device-details" data-id="${esc(d.id)}">Детали</button>`}</div></article>`;
}
function controlPage() {
  const items=app.state.devices.filter(d=>d.commandable);
  return `${heading('Операционный контур','Управление','Команды обрабатываются только демонстрационным адаптером. UI показывает симуляцию, а не выполнение на физическом устройстве.',`<button class="btn btn-subtle" data-action="command-policy">${icon('i-shield')} Политика команд</button>`)}<div class="notice-box mb-13">${icon('i-alert')}<p><strong>Безопасная граница управления</strong>Запрос → серверная валидация → демонстрационная модель. В этой сборке нет транспорта к актуаторам, контроллера безопасности или аппаратных interlock.</p></div><div class="section-title-row"><h2 class="section-title">Доступные демонстрационные регуляторы</h2><span class="section-meta">${items.length} управляющих записей</span></div><div class="control-device-grid">${items.map(controlDeviceCard).join('') || '<div class="empty-state">Нет командуемых записей. Добавьте демонстрационное устройство с возможностью switch или setpoint.</div>'}</div><div class="lower-grid"><div class="panel"><div class="panel-head"><h2>Последние команды</h2><span class="spacer"></span>${pill('DEMO','НЕ ОТПРАВЛЯЮТСЯ')}</div><div class="panel-body">${(app.state.commands||[]).slice(0,8).map(c=>`<div class="event-line"><span class="event-marker"><i></i></span><div class="event-line-content"><b>${esc(deviceById(c.device_id)?.name||c.device_id)} → ${esc(c.requested)}</b><small><span>${fmtTime(c.created_at)}</span><span>${esc(c.status)}</span><span>физическое выполнение: false</span></small></div>${pill(c.status,'SIMULATED','warning')}</div>`).join('') || '<div class="empty-state">Команд ещё нет.</div>'}</div></div><div class="panel"><div class="panel-head"><h2>Состояния команды</h2></div><div class="panel-body"><div class="resource-line"><span class="resource-copy"><b>Запрос принят сервером</b><small>Валидация синтетического домена</small></span>${pill('VERIFIED','LOCAL ONLY')}</div><div class="resource-line"><span class="resource-copy"><b>Передача устройству</b><small>Транспортный адаптер не реализован</small></span>${pill('STOPPED')}</div><div class="resource-line"><span class="resource-copy"><b>Физический результат</b><small>Нет подтверждения от оборудования</small></span>${pill('UNKNOWN')}</div></div></div></div>`;
}
function securityPage() {
  const all=[...app.state.alarms].sort((a,b)=>new Date(b.raised_at)-new Date(a.raised_at));
  const active=all.filter(a=>!['Resolved','Suppressed'].includes(a.state));
  return `${heading('Защитный контур','Безопасность и тревоги','События сохраняются в журнале. Подтверждение оператором отделено от фактического устранения причины.',`<button class="btn btn-subtle" data-action="export-events">${icon('i-clock')} Экспорт журнала</button>`)}<div class="kpi-grid">${kpi('Открытые события',active.length,'всего',`<strong class="amber-text">${active.filter(a=>a.state!=='Acknowledged').length} не подтверждено</strong>`,'i-alert','amber')}${kpi('Критические',active.filter(a=>a.severity==='CRITICAL').length,'события','<strong class="amber-text">Требуют проверки</strong>','i-shield','red')}${kpi('Подтверждено',all.filter(a=>a.state==='Acknowledged').length,'оператором','<strong>Причина может оставаться активной</strong>','i-check')}${kpi('Реальные датчики',0,'подключено','<strong class="amber-text">Только DEMO</strong>','i-device','purple')}</div><div class="page-split"><div class="panel"><div class="panel-head"><h2>Журнал событий безопасности</h2><span class="spacer"></span><span class="section-meta">${all.length} записей</span></div><div class="panel-body">${all.map(alarmRow).join('')||'<div class="empty-state">Нет событий.</div>'}</div></div><aside class="side-summary">${panel('Состояние периметра',`<div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-camera')}</span><span class="resource-copy"><b>Камеры</b><small>Нет видеопотоков</small></span></div>${pill('OFFLINE','NOT CONNECTED')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-shield')}</span><span class="resource-copy"><b>Охранная система</b><small>Контроллер не подключён</small></span></div>${pill('UNKNOWN')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon water">${icon('i-water')}</span><span class="resource-copy"><b>Датчик протечки</b><small>Инженерная · последнее сообщение неактуально</small></span></div>${pill('OFFLINE')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-home')}</span><span class="resource-copy"><b>Контакт двери</b><small>Синтетическое состояние</small></span></div>${pill('ONLINE')}</div>`)}<div class="notice-box">${icon('i-alert')}<p><strong>Не считать UNKNOWN безопасным</strong>Потеря связи с датчиком не доказывает отсутствие опасности. Реальные interlock и средства оповещения должны жить независимо от веб-интерфейса.</p></div></aside></div>`;
}
function environmentPage() {
  const w=app.state.weather; const sensors=app.state.devices.filter(d=>['Температура','Влажность','Освещённость'].includes(d.type));
  const cea=app.state.rooms.filter(r=>r.type==='CEA');
  return `${heading('Среда и CEA','Инженерная среда','Телеметрия, климатические условия и параметры выращивания. Все значения — синтетическая демонстрация, не агрономические рекомендации.',`<button class="btn btn-subtle" data-action="add-device">${icon('i-plus')} Добавить сенсор</button>`)}<div class="metric-cards">${`<article class="metric-card"><span>Наружная температура</span><strong>${fmtNum(w.temperature,1)} °C</strong><small>Источник: demo weather adapter</small></article><article class="metric-card"><span>Относительная влажность</span><strong>${fmtNum(w.humidity,0)} %</strong><small>Источник: demo weather adapter</small></article><article class="metric-card"><span>Атмосферное давление</span><strong>${fmtNum(w.pressure,1)}</strong><small>hPa · синтетическое</small></article><article class="metric-card"><span>Ветер</span><strong>${fmtNum(w.wind_ms,1)} м/с</strong><small>Направление ${esc(w.wind_direction)}</small></article><article class="metric-card"><span>Сенсоры среды</span><strong>${sensors.length}</strong><small>Записи в демонстрационном реестре</small></article><article class="metric-card"><span>CEA-зоны</span><strong>${cea.length}</strong><small>Настройки выращивания ещё не заданы</small></article>`}</div><div class="lower-grid"><div class="panel"><div class="panel-head"><h2>Сенсоры и измерения</h2><span class="spacer"></span><span class="section-meta">DEMO values</span></div><div class="panel-body"><div class="table-wrap"><table class="data-table"><thead><tr><th>Источник</th><th>Значение</th><th>Статус</th><th>Обновление</th></tr></thead><tbody>${app.state.devices.filter(d=>['Температура','Влажность','Освещённость'].includes(d.type)).map(d=>`<tr><td><div class="table-primary"><span class="table-icon">${icon(iconForDevice(d))}</span><span><b>${esc(d.name)}</b><small>${esc(roomById(d.room_id)?.name||'—')}</small></span></div></td><td><b>${esc(d.value)} ${esc(d.unit||'')}</b></td><td>${pill(d.status)}</td><td class="table-muted">${lastSeenLabel(d)}</td></tr>`).join('')}</tbody></table></div></div></div><div class="panel"><div class="panel-head"><h2>CEA / параметры зоны</h2></div><div class="panel-body">${cea.map(r=>`<div class="automation-row"><span class="automation-icon active">${icon('i-thermo')}</span><div class="automation-copy"><b>${esc(r.name)}</b><small>${fmtNum(r.temperature,1)} °C · RH ${fmtNum(r.humidity,0)}% · ${roomDevices(r.id).length} устройств</small></div><button class="btn btn-xs" data-action="select-room" data-id="${esc(r.id)}">Открыть</button></div>`).join('')||'<div class="empty-state">CEA-зоны не созданы. Добавьте помещение типа CEA.</div>'}<div class="divider"></div><div class="notice-box">${icon('i-alert')}<p><strong>Уставки не заданы</strong>VPD, PPFD и DLI не вычисляются без валидированных источников данных и явно выбранного метода расчёта. Рецептуры не предзаполнены.</p></div></div></div></div>`;
}
function resourcesPage() {
  const r=app.state.resources;
  return `${heading('Ресурсы','Энергия и вода','Показатели приборов учёта и тенденции использования ресурсов. Источники и тарифы не подключены; экономическая стоимость не рассчитывается.',`<button class="btn btn-subtle" data-action="resource-info">${icon('i-alert')} Источники данных</button>`)}<div class="metric-cards"><article class="metric-card"><span>Текущая мощность</span><strong>${fmtNum(r.power_w,0)} W</strong><small>Мгновенная мощность · DEMO</small></article><article class="metric-card"><span>Энергия сегодня</span><strong>${fmtNum(r.energy_today_kwh,1)} kWh</strong><small>Синтетический счётчик</small></article><article class="metric-card"><span>Энергия за месяц</span><strong>${fmtNum(r.energy_month_kwh,1)} kWh</strong><small>Демонстрационный период</small></article><article class="metric-card"><span>Вода сегодня</span><strong>${fmtNum(r.water_today_l,0)} L</strong><small>Суммарный объём · DEMO</small></article><article class="metric-card"><span>Вода за месяц</span><strong>${fmtNum(r.water_month_l,0)} L</strong><small>Демонстрационный период</small></article><article class="metric-card"><span>Реальные счётчики</span><strong>0</strong><small>Адаптеры измерения не подключены</small></article></div><div class="lower-grid"><div class="panel"><div class="panel-head"><h2>Профиль мощности</h2><span class="spacer"></span>${pill('DEMO','СИНТЕТИЧЕСКИЙ РЯД','warning')}</div><div class="panel-body"><div class="chart-heading"><div><b>Мощность нагрузки</b><small>Условная выборка · W · без реальных временных меток</small></div></div><div class="chart-box">${chartSVG(r.power_history_w)}<div class="chart-legend"><span><i></i>Power · DEMO</span><span>Период условный</span></div></div></div></div><div class="panel"><div class="panel-head"><h2>Счётчики и потребители</h2></div><div class="panel-body"><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-bolt')}</span><span class="resource-copy"><b>Главное здание</b><small>Распределение нагрузки не измеряется</small></span></div>${pill('UNKNOWN')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-water')}</span><span class="resource-copy"><b>Водоснабжение</b><small>Зональные расходомеры не подключены</small></span></div>${pill('UNKNOWN')}</div><div class="resource-line"><div class="resource-left"><span class="resource-icon">${icon('i-device')}</span><span class="resource-copy"><b>Пиковая нагрузка</b><small>Только синтетический ряд</small></span></div><span class="state-label">${Math.max(...r.power_history_w)} W</span></div><div class="notice-box">${icon('i-alert')}<p><strong>Нет коммерческих расчётов</strong>Тарифы, стоимость и экономия не оцениваются без подтверждённого счётчика, тарифной модели и измеренной базы.</p></div></div></div></div>`;
}
function automationPage() {
  return `${heading('Детерминированные сценарии','Автоматизация','Сценарии сохраняются как конфигурация. Исполнительный движок, расписания в реальном времени и физические действия пока не выполняются.',`<button class="btn btn-primary" data-action="add-automation">${icon('i-plus')} Новый сценарий</button>`)}<div class="notice-box mb-13">${icon('i-alert')}<p><strong>Модель сценария: EVENT → CONDITIONS → RULES → ACTIONS → VERIFICATION → RESULT</strong>Переключение «включено» меняет конфигурационный статус; запуск автоматики и управление реальными приводами отсутствуют.</p></div><div class="automation-grid">${app.state.automations.map(a=>`<article class="automation-card"><div class="automation-card-head"><span class="automation-icon ${a.enabled?'active':''}">${icon('i-sliders')}</span><div class="automation-card-title"><h3>${esc(a.name)}</h3><p>${esc(a.trigger)}</p></div>${pill(a.status)}</div><div class="automation-step"><span>УСЛОВИЕ</span><b>${esc(a.rule)}</b></div><div class="automation-step"><span>ДЕЙСТВИЕ</span><b>${esc(a.action)}</b></div><div class="automation-card-foot"><small>Последний запуск: ${esc(a.last_run)}</small><div class="device-control"><button class="btn btn-xs btn-subtle" data-action="edit-automation" data-id="${esc(a.id)}">Настроить</button><button class="mini-switch" data-action="toggle-automation" data-id="${esc(a.id)}" aria-label="${a.enabled?'Приостановить':'Включить'} сценарий" aria-checked="${a.enabled}"></button></div></div></article>`).join('') || '<div class="empty-state">Сценариев нет.</div>'}</div><div class="panel mt-13"><div class="panel-head"><h2>Журнал запусков</h2><span class="spacer"></span><span class="section-meta">Запуски не исполняются в DEMO</span></div><div class="panel-body">${app.state.events.filter(e=>e.category==='AUTOMATION'||e.category==='CONFIG').slice(0,10).map(eventLine).join('') || '<div class="empty-state">Нет событий сценариев.</div>'}</div></div>`;
}
function eventsPage() {
  const q=app.eventQuery.toLowerCase(); const events=app.state.events.filter(e=>`${e.level} ${e.category} ${e.message} ${e.source}`.toLowerCase().includes(q));
  return `${heading('Журналирование и аудит','События системы','События конфигурации, демонстрационных команд, связи и операторских действий. Записи остаются локально в JSON-модели.',`<button class="btn btn-subtle" data-action="export-events">${icon('i-clock')} Экспорт JSON</button>`)}<div class="filter-row"><label class="filter-search">${icon('i-search')}<input id="eventSearch" type="search" value="${esc(app.eventQuery)}" placeholder="Поиск по тексту, источнику или уровню…"></label><span class="section-meta">${events.length} событий</span></div><div class="panel"><div class="table-wrap mobile-scroll"><table class="data-table"><thead><tr><th>Время</th><th>Уровень</th><th>Категория</th><th>Событие</th><th>Источник</th><th>Режим</th></tr></thead><tbody>${events.map(e=>`<tr><td class="nowrap table-muted">${fmtDate(e.time)} ${fmtTime(e.time)}</td><td>${pill(e.level,statusLabel(e.level))}</td><td>${esc(e.category)}</td><td>${esc(e.message)}</td><td class="table-muted">${esc(e.source)}</td><td>${pill('DEMO')}</td></tr>`).join('')}</tbody></table>${events.length===0?'<div class="empty-state">События не найдены.</div>':''}</div></div>`;
}
function systemPage() {
  const online=app.state.devices.filter(d=>d.status==='ONLINE').length;
  return `${heading('Наблюдаемость','Состояние системы','Проверки процесса и прикладных модулей. Метрики CPU, памяти и сети не собираются, поэтому не симулируются на системной панели.',`<button class="btn btn-subtle" data-action="check-health">${icon('i-check')} Проверить API</button>`)}<div class="kpi-grid">${kpi('API','RUNNING','process','<strong>Go / net/http</strong>','i-device')}${kpi('Хранилище','JSON','local file','<strong>Атомарная замена файла</strong>','i-chart','purple')}${kpi('Устройства ONLINE',online,`/ ${app.state.devices.length}`,'<strong>DEMO model</strong>','i-check')}${kpi('Физические адаптеры',0,'running','<strong class="amber-text">Нет подключений</strong>','i-alert','amber')}</div><div class="system-grid"><div class="panel"><div class="panel-head"><h2>Модули</h2><span class="spacer"></span><span class="section-meta">${app.state.modules.length} компонентов</span></div><div class="panel-body">${app.state.modules.map(m=>`<div class="module-row"><span class="module-state-icon ${m.status==='STOPPED'?'stopped':''}">${icon('i-device')}</span><span class="module-meta"><b>${esc(m.name)}</b><small>${esc(m.detail)}</small></span><span class="version">${esc(m.version)}</span>${pill(m.status)}</div>`).join('')}</div></div><div class="panel"><div class="panel-head"><h2>Диагностика</h2></div><div class="panel-body"><div class="resource-line"><span class="resource-copy"><b>GET /healthz</b><small>Проверка процесса</small></span><button class="btn btn-xs" data-action="check-health">Проверить</button></div><div class="resource-line"><span class="resource-copy"><b>GET /readyz</b><small>Проверка модели состояния</small></span><button class="btn btn-xs" data-action="check-ready">Проверить</button></div><div class="resource-line"><span class="resource-copy"><b>Последняя загрузка UI</b><small>Локальный fetch /api/state</small></span><span class="state-label">${app.lastLoad?fmtTime(app.lastLoad):'—'}</span></div><div class="resource-line"><span class="resource-copy"><b>Последнее обновление модели</b><small>Сохраняемое состояние</small></span><span class="state-label">${fmtTime(app.state.updated_at)}</span></div><div class="divider"></div><div id="healthResult" class="callout-inline">${icon('i-check')}Нажмите проверку для чтения статуса HTTP API.</div></div></div><div class="panel"><div class="panel-head"><h2>Текущие ограничения</h2></div><div class="panel-body"><div class="resource-line"><span class="resource-copy"><b>Authentication / RBAC</b><small>Серверная модель прав не реализована</small></span>${pill('UNKNOWN','NOT IMPLEMENTED','unknown')}</div><div class="resource-line"><span class="resource-copy"><b>Telemetry transport</b><small>MQTT / WebSocket / Modbus отключены</small></span>${pill('STOPPED')}</div><div class="resource-line"><span class="resource-copy"><b>Execution safety</b><small>Нет реального управления</small></span>${pill('DEMO')}</div><div class="resource-line"><span class="resource-copy"><b>Persistence integrity</b><small>JSON + временный файл + rename</small></span>${pill('LOCAL')}</div></div></div><div class="panel"><div class="panel-head"><h2>Ресурсы хоста</h2></div><div class="panel-body"><div class="notice-box">${icon('i-alert')}<p><strong>Не собираются в приложении</strong>CPU, RAM, диск, сетевой трафик и задержка устройства намеренно не отображаются как числа. Следующий этап может подключить локальный node exporter / Prometheus через read-only адаптер.</p></div></div></div></div>`;
}
function settingsPage() {
  const tabs=[['general','Общие'],['data','Данные'],['integration','Интеграции'],['safety','Безопасность']];
  let section='';
  if(app.settingsTab==='data') section=`<h3>Хранилище модели</h3><p>Сохраняется конфигурация демонстрационного объекта. Это не база промышленной телеметрии.</p><div class="settings-value"><div><strong>Хранилище</strong><small>JSON-файл с атомарной записью и rollback памяти при ошибке записи.</small></div><code>state.json</code></div><div class="settings-value"><div><strong>Путь</strong><small>Задаётся переменной CPS_DATA_DIR при запуске.</small></div><code>var/cps-control-center</code></div><div class="settings-value"><div><strong>Резервная копия</strong><small>Остановите приложение и скопируйте каталог данных. Автоматическая ротация бэкапов пока не реализована.</small></div><button class="btn btn-xs" data-action="export-state">Скачать JSON</button></div><div class="notice-box">${icon('i-alert')}<p><strong>Сброс модели необратим для текущих DEMO-изменений</strong>Созданные помещения, устройства и сценарии будут заменены исходным демонстрационным набором.</p></div><button class="btn btn-danger mt-13" data-action="reset-demo">Сбросить DEMO-модель</button>`;
  else if(app.settingsTab==='integration') section=`<h3>Адаптеры оборудования</h3><p>Подключение реальных устройств отсутствует. Это раздел планирования интеграций, а не список обнаруженного оборудования.</p>${app.state.modules.filter(m=>m.name.includes('Adapter')).map(m=>`<div class="settings-value"><div><strong>${esc(m.name)}</strong><small>${esc(m.detail)}</small></div>${pill(m.status)}</div>`).join('')}<div class="settings-value"><div><strong>Предлагаемые контракты</strong><small>DeviceAdapter: Discover / Read / Command / Health. Команды только через валидатор, authorization и safety gateway.</small></div><code>DeviceAdapter</code></div><div class="settings-value"><div><strong>Телеметрия</strong><small>HTTP polling сейчас; SSE/WebSocket можно добавить при необходимости. MQTT и Modbus должны быть отдельными адаптерами.</small></div><code>UNVERIFIED</code></div>`;
  else if(app.settingsTab==='safety') section=`<h3>Границы безопасности</h3><p>Текущая сборка демонстрационная. Не использовать как единственный контур безопасности.</p><div class="settings-value"><div><strong>Область привязки</strong><small>Сервер по умолчанию слушает только 127.0.0.1. При смене CPS_HOST требуется отдельная защита периметра.</small></div><code>127.0.0.1</code></div><div class="settings-value"><div><strong>Аутентификация и RBAC</strong><small>Не реализованы. Никакие пользовательские роли не создаются и сервером не проверяются.</small></div>${pill('UNKNOWN','NOT IMPLEMENTED','unknown')}</div><div class="settings-value"><div><strong>Команды</strong><small>Меняют только DEMO-модель. Ни один запрос не отправляется на физический привод.</small></div>${pill('SIMULATED')}</div><div class="settings-value"><div><strong>AI</strong><small>В текущей сборке не используется. В целевой архитектуре AI — advisory only, без прямого доступа к safety-critical actuators.</small></div>${pill('STOPPED')}</div>`;
  else section=`<h3>Конфигурация приложения</h3><p>Локальный прототип CPS Control Center. Значения ниже описывают известную конфигурацию проекта.</p><div class="settings-value"><div><strong>Режим работы</strong><small>Все сущности, созданные в интерфейсе, остаются синтетическими.</small></div>${pill('DEMO')}</div><div class="settings-value"><div><strong>Слушающий адрес по умолчанию</strong><small>Не открывайте порт в публичную или недоверенную сеть.</small></div><code>127.0.0.1:8088</code></div><div class="settings-value"><div><strong>Backend</strong><small>Go standard library · net/http · method-aware ServeMux · html/static embed.</small></div><code>Go</code></div><div class="settings-value"><div><strong>Frontend</strong><small>HTML, CSS, vanilla JavaScript; без внешних CDN и обязательной сборки Node.js.</small></div><code>Local assets</code></div><div class="settings-value"><div><strong>Состояние приложения</strong><small>Статус health/readiness доступен по локальным адресам.</small></div><span><a href="/healthz" target="_blank" rel="noreferrer">/healthz</a> · <a href="/readyz" target="_blank" rel="noreferrer">/readyz</a></span></div>`;
  return `${heading('Конфигурация','Настройки платформы','Локальные параметры, состояние хранилища и границы интеграций.',`<button class="btn btn-subtle" data-action="check-ready">${icon('i-check')} Проверить готовность</button>`)}<div class="settings-grid"><nav class="panel settings-menu">${tabs.map(([id,label])=>`<button class="settings-tab ${app.settingsTab===id?'active':''}" data-action="settings-tab" data-id="${id}">${esc(label)}</button>`).join('')}</nav><section class="panel settings-section">${section}</section></div>`;
}

function openModal(title, subtitle, content, actions = '', options = {}) {
  app.modalReturnFocus = document.activeElement;
  const cls = options.wide ? ' wide' : '';
  $('#modalRoot').innerHTML = `<div class="modal-backdrop" data-action="backdrop-close"><section class="modal-window${cls}" role="dialog" aria-modal="true" aria-label="${esc(title)}"><header class="modal-head"><div><h2>${esc(title)}</h2><p>${esc(subtitle || '')}</p></div><button class="modal-close" data-action="close-modal" aria-label="Закрыть">${icon('i-x')}</button></header><div class="modal-content">${content}</div>${actions?`<footer class="modal-actions">${actions}</footer>`:''}</section></div>`;
  const first = $('#modalRoot input, #modalRoot button, #modalRoot select, #modalRoot textarea'); if(first) first.focus();
}
function closeModal() { $('#modalRoot').innerHTML=''; if(app.modalReturnFocus?.focus) app.modalReturnFocus.focus(); }
function roomFields(room = {}) {
  return `<form id="roomForm" data-form="room" data-id="${esc(room.id||'')}"><div class="form-grid"><div class="form-field full"><label for="roomName">Название помещения *</label><input class="text-control" id="roomName" name="name" maxlength="80" required value="${esc(room.name||'')}" placeholder="Например, Лаборатория A"></div><div class="form-field"><label for="roomBuilding">Строение</label><input class="text-control" id="roomBuilding" name="building" maxlength="80" value="${esc(room.building||'Главное здание')}" required></div><div class="form-field"><label for="roomFloor">Этаж / зона</label><input class="text-control" id="roomFloor" name="floor" maxlength="40" value="${esc(room.floor||'1 этаж')}" required></div><div class="form-field"><label for="roomType">Тип</label><select class="select-control" id="roomType" name="type"><option ${room.type==='Жилая'?'selected':''}>Жилая</option><option ${room.type==='Инженерная'?'selected':''}>Инженерная</option><option ${room.type==='Техническая'?'selected':''}>Техническая</option><option ${room.type==='CEA'?'selected':''}>CEA</option><option ${room.type==='Общее'?'selected':''}>Общее</option><option>Другое</option></select></div><div class="form-field"><label for="roomArea">Площадь, м²</label><input class="number-control" id="roomArea" name="area_m2" type="number" min="0" max="100000" step="0.1" value="${room.area_m2||0}"></div></div><p class="muted form-note">Новое помещение создаётся в состоянии UNKNOWN; никакие сенсоры не предполагаются подключёнными.</p></form>`;
}
function openRoomModal(roomId) {
  const room=roomId?roomById(roomId):null; const title=room?'Настройки помещения':'Добавить помещение';
  const actions=`<button class="btn btn-subtle" data-action="close-modal">Отмена</button><button class="btn btn-primary" data-action="submit-form" data-form-id="roomForm">${room?'Сохранить изменения':'Создать помещение'}</button>`;
  openModal(title,room?'Редактирование пространственной записи':'Новая запись в локальной DEMO-модели',roomFields(room||{}),actions);
}
function openDeviceModal(deviceId = '', roomId = '') {
  const device=deviceId?deviceById(deviceId):null;
  const roomOptions=app.state.rooms.map(r=>`<option value="${esc(r.id)}" ${(device?.room_id||roomId)===r.id?'selected':''}>${esc(r.name)} · ${esc(r.building)}</option>`).join('');
  const content=`<form id="deviceForm" data-form="device" data-id="${esc(device?.id||'')}"><div class="form-grid"><div class="form-field full"><label for="deviceName">Название *</label><input class="text-control" id="deviceName" name="name" required maxlength="80" value="${esc(device?.name||'')}" placeholder="Например, Насос контура A"></div><div class="form-field"><label for="deviceType">Тип *</label><select class="select-control" id="deviceType" name="type" required><option value="">Выберите тип</option>${['Температура','Влажность','CO₂','Освещённость','Движение','Протечка','Контакт двери','Освещение','Климат','Вентиляция','Насос','Клапан','Счётчик электричества','Счётчик воды','Камера','Контроллер','Другое'].map(t=>`<option ${device?.type===t?'selected':''}>${t}</option>`).join('')}</select></div><div class="form-field"><label for="deviceCapability">Возможности</label><select class="select-control" id="deviceCapability" name="capability">${[['unknown','Только запись / неизвестно'],['telemetry','Телеметрия'],['binary_sensor','Двоичный сенсор'],['contact','Контакт'],['switch','Демо-переключатель ON/OFF'],['setpoint','Демо-уставка температуры'],['camera','Камера (без видеопотока)'],['controller','Контроллер']].map(([v,l])=>`<option value="${v}" ${device?.capability===v?'selected':''}>${l}</option>`).join('')}</select></div><div class="form-field full"><label for="deviceRoom">Помещение</label><select class="select-control" id="deviceRoom" name="room_id"><option value="">Не назначено</option>${roomOptions}</select></div></div><div class="notice-box mt-13">${icon('i-alert')}<p><strong>Никакого discovery не выполняется</strong>Будет создана только локальная демонстрационная запись со статусом UNKNOWN. Поля производителя, прошивки и адреса можно заполнить после появления реального адаптера.</p></div></form>`;
  const actions=`<button class="btn btn-subtle" data-action="close-modal">Отмена</button><button class="btn btn-primary" data-action="submit-form" data-form-id="deviceForm">${device?'Сохранить':'Добавить запись'}</button>`;
  openModal(device?'Настройки устройства':'Добавить устройство',device?'Редактирование реестровой записи':'Создание DEMO-записи — не обнаружение сети',content,actions,{wide:true});
}
function openAutomationModal(id='') {
  const a=id?app.state.automations.find(v=>v.id===id):null;
  const content=`<form id="automationForm" data-form="automation" data-id="${esc(a?.id||'')}"><div class="form-grid"><div class="form-field full"><label for="autoName">Название сценария *</label><input class="text-control" id="autoName" name="name" required maxlength="100" value="${esc(a?.name||'')}" placeholder="Например, Контроль климата"></div><div class="form-field full"><label for="autoTrigger">Событие / триггер *</label><input class="text-control" id="autoTrigger" name="trigger" required maxlength="120" value="${esc(a?.trigger||'')}" placeholder="Изменение показания сенсора"></div><div class="form-field full"><label for="autoRule">Условие *</label><textarea class="textarea-control" id="autoRule" name="rule" rows="2" required maxlength="240" placeholder="Явное условие с диапазоном и временем">${esc(a?.rule||'')}</textarea></div><div class="form-field full"><label for="autoAction">Действие *</label><textarea class="textarea-control" id="autoAction" name="action" rows="2" required maxlength="240" placeholder="Команда в DEMO, сообщение или задача">${esc(a?.action||'')}</textarea><small>Конструктор сохраняет описание; движок исполнения и проверка результата не реализованы.</small></div></div></form>`;
  const actions=`<button class="btn btn-subtle" data-action="close-modal">Отмена</button><button class="btn btn-primary" data-action="submit-form" data-form-id="automationForm">${a?'Сохранить':'Создать сценарий'}</button>`;
  openModal(a?'Настройки сценария':'Новый сценарий',a?'Изменение конфигурации':'Сценарий создаётся выключенным — PAUSED',content,actions,{wide:true});
}
function openDeviceDetails(id) {
  const d=deviceById(id); if(!d) return toast('Устройство не найдено.','error');
  const room=roomById(d.room_id); const cmd=d.commandable?`<div class="divider"></div><h3 class="subsection-title">Демонстрационное управление</h3><div class="device-control">${d.capability==='switch'?`<button class="btn ${d.value==='ON'?'btn-danger':'btn-primary'}" data-action="command" data-id="${esc(d.id)}" data-value="${d.value==='ON'?'OFF':'ON'}" ${d.status!=='ONLINE'?'disabled':''}>${d.value==='ON'?'Выключить':'Включить'}</button>`:`<form id="setpointForm" data-form="setpoint" data-id="${esc(d.id)}" class="device-control"><label for="setpoint" class="muted">Целевая температура, °C</label><input class="number-control narrow-input" id="setpoint" name="value" type="number" min="-10" max="60" step="0.5" value="${esc(d.target||'22')}"><button class="btn btn-primary" type="submit">Применить</button></form>`}<span class="muted small-text">Изменится только DEMO-модель</span></div>`:'';
  const content=`<div class="device-modal-grid"><div class="device-property"><span>Текущее значение (DEMO)</span><b>${esc(d.value)} ${esc(d.unit||'')}</b></div><div class="device-property"><span>Цель</span><b>${esc(d.target||'—')} ${esc(d.target&&d.unit?d.unit:'')}</b></div><div class="device-property"><span>Состояние связи</span><b>${esc(d.status)}</b></div><div class="device-property"><span>Последний контакт</span><b>${esc(lastSeenLabel(d))}</b></div><div class="device-property"><span>Помещение</span><b>${esc(room?.name||'Не назначено')}</b></div><div class="device-property"><span>Протокол</span><b>${esc(d.protocol)} · DEMO</b></div><div class="device-property"><span>ID / capability</span><b>${esc(d.id)} / ${esc(d.capability)}</b></div><div class="device-property"><span>Прошивка</span><b>${esc(d.firmware||'Неизвестно')}</b></div></div>${cmd}<div class="divider"></div><form id="deviceConfigForm" data-form="device" data-id="${esc(d.id)}"><div class="form-grid"><div class="form-field"><label for="detailDeviceName">Название</label><input class="text-control" id="detailDeviceName" name="name" required value="${esc(d.name)}"></div><div class="form-field"><label for="detailDeviceRoom">Помещение</label><select class="select-control" id="detailDeviceRoom" name="room_id"><option value="">Не назначено</option>${app.state.rooms.map(r=>`<option value="${esc(r.id)}" ${d.room_id===r.id?'selected':''}>${esc(r.name)}</option>`).join('')}</select></div></div></form><div class="callout-inline mt-13">${icon('i-alert')}При отсутствии подтверждённой телеметрии реальное состояние устройства остаётся UNKNOWN. Команда имеет статус SIMULATED.</div>`;
  const actions=`<button class="btn btn-subtle" data-action="close-modal">Закрыть</button><button class="btn" data-action="submit-form" data-form-id="deviceConfigForm">Сохранить конфигурацию</button>`;
  openModal(d.name,`${d.type} · ${d.id}`,content,actions,{wide:true});
}
function openInfoModal(kind) {
  const data={
    info:['Режим DEMO','Эта сборка — интерактивный прототип CPS Control Center. Все измерения синтетические; управление изменяет только локальный JSON state. Физические адаптеры, аутентификация, RBAC, потоковое видео и safety gateway не реализованы.'],
    camera:['Камеры и видеопотоки','Карточка видеонаблюдения показывает состояние отсутствующей интеграции. Реальные RTSP/WebRTC потоки, архив, запись и доступ к камере не подключены. Не считается, что камера обнаружена.'],
    command:['Политика команд','Перед командами выполняется серверная проверка наличия записи, capability, ONLINE-состояния и допустимого диапазона. Результат маркируется SIMULATED. Физическая передача, applied-state feedback и safety interlock отсутствуют.'],
    resource:['Источники измерений','Энергетические и водные показатели — синтетические числа из локальной demo-модели. Нет подключения счётчика, тарифа, профиля нагрузки по зонам или подтверждённой временной серии.'],
  }[kind] || ['Информация','Данные относятся к локальной демонстрационной модели.'];
  openModal(data[0],'Границы текущей реализации',`<div class="notice-box">${icon('i-alert')}<p><strong>${esc(data[0])}</strong>${esc(data[1])}</p></div>`,`<button class="btn btn-primary" data-action="close-modal">Понятно</button>`);
}
function confirmModal(title, detail, confirmLabel, action) {
  openModal(title,'Требуется подтверждение',`<div class="notice-box">${icon('i-alert')}<p><strong>Проверьте действие</strong>${esc(detail)}</p></div>`,`<button class="btn btn-subtle" data-action="close-modal">Отмена</button><button class="btn btn-danger" data-action="${action}">${esc(confirmLabel)}</button>`);
}
function triggerDownload(name, data) {
  const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'}); const url=URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download=name; document.body.append(a); a.click(); a.remove(); URL.revokeObjectURL(url); toast('JSON экспортирован из локальной модели.');
}
function navigate(page) {
  if(!NAV_LABELS[page]) return;
  app.page=page;
  if(page==='spaces' && !roomById(app.selectedRoomId)) app.selectedRoomId=app.state.rooms[0]?.id || '';
  $('#sidebar').classList.remove('mobile-open'); render(); window.scrollTo({top:0,behavior:'smooth'});
}

// Delegated interactions keep the UI independent from re-render cycles.
document.addEventListener('click', async (event) => {
  const pageTarget=event.target.closest('[data-page]');
  if(pageTarget) { event.preventDefault(); navigate(pageTarget.dataset.page); return; }
  const el=event.target.closest('[data-action]'); if(!el) return;
  const action=el.dataset.action, id=el.dataset.id;
  switch(action) {
    case 'select-room': app.selectedRoomId=id; app.page='spaces'; render(); break;
    case 'room-details': app.selectedRoomId=id; app.page='spaces'; render(); break;
    case 'show-room-devices': app.selectedRoomId=id; app.deviceQuery=''; app.deviceStatus='ALL'; app.page='devices'; render(); break;
    case 'add-room': openRoomModal(); break;
    case 'edit-room': openRoomModal(id); break;
    case 'delete-room': confirmModal('Удалить помещение?',`Помещение «${roomById(id)?.name||id}» будет удалено из DEMO-модели. Удаление заблокируется, если к комнате привязаны устройства.`,'Удалить','confirm-delete-room'); $('#modalRoot [data-action="confirm-delete-room"]')?.setAttribute('data-id',id); break;
    case 'add-device': openDeviceModal('',el.dataset.roomId||''); break;
    case 'edit-device': openDeviceModal(id); break;
    case 'device-details': openDeviceDetails(id); break;
    case 'device-control-open': { const d=deviceById(id); if(d?.capability==='switch') await mutate('/api/commands','POST',{device_id:id,action:d.value==='ON'?'OFF':'ON'},'Демонстрационная команда обработана; физическое устройство не затронуто.'); else openDeviceDetails(id); break; }
    case 'command': { const d=deviceById(id); const value=el.dataset.value; if(!d) return; if(!confirm(`Выполнить DEMO-команду ${value} для «${d.name}»? Физическое устройство не получит команду.`)) return; await mutate('/api/commands','POST',{device_id:id,action:value},'Команда симулирована. Физическое исполнение не выполнялось.'); break; }
    case 'ack-alarm': await mutate(`/api/alarms/${encodeURIComponent(id)}/ack`,'POST',{},'Событие подтверждено оператором; устранение причины не подтверждено.'); break;
    case 'toggle-automation': { const a=app.state.automations.find(x=>x.id===id); if(a) await mutate(`/api/automations/${encodeURIComponent(id)}`,'PATCH',{enabled:!a.enabled},`Сценарий ${!a.enabled?'включён в конфигурации':'приостановлен'}; исполнительный движок не запускается.`); break; }
    case 'add-automation': openAutomationModal(); break;
    case 'edit-automation': openAutomationModal(id); break;
    case 'map-mode': app.mapMode=el.dataset.mode; render(); break;
    case 'close-modal': closeModal(); break;
    case 'backdrop-close': if(event.target===el) closeModal(); break;
    case 'submit-form': { const form=$(`#${el.dataset.formId}`); if(form) form.requestSubmit(); break; }
    case 'camera-info': openInfoModal('camera'); break;
    case 'banner-info': case 'info': openInfoModal('info'); break;
    case 'command-policy': openInfoModal('command'); break;
    case 'resource-info': openInfoModal('resource'); break;
    case 'settings-tab': app.settingsTab=id; render(); break;
    case 'export-devices': triggerDownload('cps-demo-devices.json',app.state.devices); break;
    case 'export-events': triggerDownload('cps-demo-events.json',{alarms:app.state.alarms,events:app.state.events,commands:app.state.commands}); break;
    case 'export-state': triggerDownload('cps-control-center-demo-state.json',app.state); break;
    case 'reset-demo': confirmModal('Сбросить DEMO-модель?','Все изменения, созданные в текущем интерфейсе, будут заменены первоначальными тестовыми данными. Реальное оборудование не затрагивается.','Сбросить модель','confirm-reset-demo'); break;
    case 'confirm-reset-demo': await mutate('/api/demo/reset','POST',{},'DEMO-модель сброшена к исходным данным.'); break;
    case 'confirm-delete-room': await mutate(`/api/rooms/${encodeURIComponent(el.dataset.id)}`,'DELETE',undefined,'Помещение удалено из DEMO-модели.'); break;
    case 'check-health': await checkEndpoint('/healthz'); break;
    case 'check-ready': await checkEndpoint('/readyz'); break;
    case 'reload-state': await loadState(); break;
    default: break;
  }
});

document.addEventListener('submit', async (event) => {
  const form=event.target.closest('form[data-form]'); if(!form) return;
  event.preventDefault(); const type=form.dataset.form, id=form.dataset.id; const fd=new FormData(form); const payload=Object.fromEntries(fd.entries());
  if(type==='room') {
    payload.area_m2=Number(payload.area_m2||0);
    const ok=await mutate(id?`/api/rooms/${encodeURIComponent(id)}`:'/api/rooms',id?'PATCH':'POST',payload,id?'Помещение обновлено.':'Помещение создано в DEMO-модели.');
    if(ok) { const matching=app.state.rooms.find(r=>r.id===id) || [...app.state.rooms].reverse().find(r=>r.name===payload.name); if(matching) app.selectedRoomId=matching.id; navigate('spaces'); }
  } else if(type==='device') {
    if(id) { const ok=await mutate(`/api/devices/${encodeURIComponent(id)}`,'PATCH',{name:payload.name,room_id:payload.room_id},'Конфигурация устройства сохранена.'); if(ok) navigate('devices'); }
    else { const req={name:payload.name,type:payload.type,room_id:payload.room_id,capability:payload.capability,protocol:'DEMO'}; const ok=await mutate('/api/devices','POST',req,'Демонстрационная запись устройства создана; обнаружения сети не было.'); if(ok) navigate('devices'); }
  } else if(type==='automation') {
    const req={name:payload.name,trigger:payload.trigger,rule:payload.rule,action:payload.action}; const ok=await mutate(id?`/api/automations/${encodeURIComponent(id)}`:'/api/automations',id?'PATCH':'POST',id?req:req,id?'Сценарий обновлён.':'Сценарий создан в состоянии PAUSED.'); if(ok) navigate('automation');
  } else if(type==='setpoint') {
    await mutate('/api/commands','POST',{device_id:id,action:String(payload.value)},'Уставка изменена только в DEMO-модели.');
  }
});

document.addEventListener('input', (event) => {
  if(event.target.id==='globalSearch') showSearchResults(event.target.value);
  if(event.target.id==='deviceSearch') { app.deviceQuery=event.target.value; const pos=event.target.selectionStart; render(); const input=$('#deviceSearch'); if(input){input.focus();input.setSelectionRange(pos,pos);} }
  if(event.target.id==='roomSearch') { app.roomQuery=event.target.value; const pos=event.target.selectionStart; render(); const input=$('#roomSearch'); if(input){input.focus();input.setSelectionRange(pos,pos);} }
  if(event.target.id==='eventSearch') { app.eventQuery=event.target.value; const pos=event.target.selectionStart; render(); const input=$('#eventSearch'); if(input){input.focus();input.setSelectionRange(pos,pos);} }
});
document.addEventListener('change', (event) => {
  if(event.target.id==='deviceStatusFilter') { app.deviceStatus=event.target.value; render(); }
});
document.addEventListener('keydown', (event) => {
  if(event.key==='Tab' && $('#modalRoot .modal-window')) {
    const modal=$('#modalRoot .modal-window');
    const focusable=$$('button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])',modal).filter(el=>el.offsetParent!==null);
    if(focusable.length) {
      const first=focusable[0], last=focusable[focusable.length-1];
      if(event.shiftKey && document.activeElement===first) { event.preventDefault(); last.focus(); }
      else if(!event.shiftKey && document.activeElement===last) { event.preventDefault(); first.focus(); }
    } else event.preventDefault();
  }
  if(event.key==='Escape') { if($('#modalRoot').firstElementChild) closeModal(); else { $('#sidebar').classList.remove('mobile-open'); $('#searchResults').hidden=true; } }
  if((event.metaKey||event.ctrlKey)&&event.key.toLowerCase()==='k') { event.preventDefault(); const s=$('#globalSearch'); s.focus(); s.select(); }
  if(event.key==='Enter' && event.target.matches('.room-card,.map-room')) { event.target.click(); }
});

function showSearchResults(query) {
  const box=$('#searchResults'); const q=query.trim().toLowerCase();
  if(!q) { box.hidden=true; box.innerHTML=''; return; }
  const results=[];
  app.state.rooms.forEach(r=>{ if(`${r.name} ${r.building} ${r.floor}`.toLowerCase().includes(q)) results.push({type:'room',id:r.id,name:r.name,sub:`Помещение · ${labelForRoom(r)}`,page:'spaces'}); });
  app.state.devices.forEach(d=>{ if(`${d.name} ${d.id} ${d.type}`.toLowerCase().includes(q)) results.push({type:'device',id:d.id,name:d.name,sub:`Устройство · ${d.type}`,page:'devices'}); });
  app.state.alarms.forEach(a=>{ if(`${a.title} ${a.description}`.toLowerCase().includes(q)) results.push({type:'alarm',id:a.id,name:a.title,sub:`Событие · ${a.severity}`,page:'security'}); });
  app.state.automations.forEach(a=>{ if(`${a.name} ${a.trigger}`.toLowerCase().includes(q)) results.push({type:'automation',id:a.id,name:a.name,sub:'Сценарий',page:'automation'}); });
  box.innerHTML=results.slice(0,8).map(r=>`<button class="search-result" data-action="search-result" data-type="${r.type}" data-id="${esc(r.id)}" data-target-page="${r.page}">${icon(r.type==='room'?'i-home':r.type==='device'?'i-device':r.type==='alarm'?'i-alert':'i-sliders')}<span>${esc(r.name)}<small>${esc(r.sub)}</small></span></button>`).join('') || '<div class="empty-state empty-search-result">Ничего не найдено.</div>';
  box.hidden=false;
}
// Search result branch is handled separately to preserve predictable page context.
document.addEventListener('click', (event) => {
  const item=event.target.closest('[data-action="search-result"]'); if(!item) return;
  event.preventDefault(); const {type,id,targetPage}=item.dataset; $('#searchResults').hidden=true; $('#globalSearch').value='';
  if(type==='room') app.selectedRoomId=id;
  const page=targetPage || 'overview'; navigate(page);
  if(type==='device') setTimeout(()=>openDeviceDetails(id),0);
  if(type==='automation') setTimeout(()=>openAutomationModal(id),0);
  if(type==='alarm') setTimeout(()=>{const node=$(`[data-action="ack-alarm"][data-id="${CSS.escape(id)}"]`);node?.scrollIntoView({behavior:'smooth',block:'center'});},0);
});
async function checkEndpoint(path) {
  const target=$('#healthResult'); if(target) target.innerHTML=`${icon('i-clock')}Проверка ${esc(path)}…`;
  try { const data=await request(path); if(target) target.innerHTML=`${icon('i-check')}${esc(path)}: ${esc(data.status)} · ${esc(data.mode||'LOCAL')}`; toast(`${path}: ${data.status}`); }
  catch(err) { if(target) target.innerHTML=`${icon('i-alert')}${esc(path)}: ${esc(err.message)}`; toast(err.message,'error'); }
}
function updateClock() { const now=new Date(); const time=$('#clockTime'); const date=$('#clockDate'); if(time)time.textContent=now.toLocaleTimeString('ru-RU',{hour:'2-digit',minute:'2-digit',second:'2-digit'}); if(date)date.textContent=now.toLocaleDateString('ru-RU',{weekday:'short',day:'2-digit',month:'short'}); }
$('#collapseSidebar').addEventListener('click',()=>{ $('#appShell').classList.toggle('sidebar-collapsed'); });
$('#mobileMenu').addEventListener('click',()=>$('#sidebar').classList.toggle('mobile-open'));
$('#mobileMore').addEventListener('click',()=>$('#sidebar').classList.toggle('mobile-open'));
$('#notificationButton').addEventListener('click',()=>navigate('security'));
$('#bannerInfo').addEventListener('click',()=>openInfoModal('info'));
window.addEventListener('click',(e)=>{ if(!e.target.closest('.global-search')) $('#searchResults').hidden=true; });
window.addEventListener('focus',()=>loadState({quiet:true}));
updateClock(); window.setInterval(updateClock,1000);
loadState().then(ok=>{if(ok)window.setInterval(()=>loadState({quiet:true}),15000);});
