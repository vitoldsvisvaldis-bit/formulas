// ── DATA ──
const GG = {
  products: [
    {sku:"ACT-BIO-001",name:"Activille BIO Microactiville",line:"Activille",lineCls:"b-activille",cat:"Биология",price:79,unit:"л",dose:"5мл/10л",freq:"Каждый полив",short:"Живая пробиотическая биосистема для корней. Биоплёнка, защита ризосферы, иммунитет.",desc:"С момента внесения смесь начинает колонизировать ризосферу — живую зону вокруг корней. Microactiville создаёт биоплёнку, покрывающую корни защитным слоем, физически блокирует патогены, удерживает влагу и питание в зоне корневых волосков, нормализует pH и ОВП воды.",specs:{Объём:"1 л",Концентрация:"Высокая",Применение:"Полив / замачивание",Совместимость:"Все системы",Хранение:"до +8°C"},stageKeys:[0,1,2]},
    {sku:"ACT-BIO-002",name:"Activille BIO Starter Pack",line:"Activille",lineCls:"b-activille",cat:"Биология",price:129,unit:"компл",dose:"10мл/10л",freq:"Первые 2 нед.",short:"Стартовый набор микробиоты для быстрого запуска ризосферы при пересадке.",desc:"Комплект для старта нового цикла: повышенная доза микроорганизмов для быстрой колонизации субстрата и прикорневой зоны. Включает три специализированных препарата: бактерии, микоризу и микроводоросли.",specs:{Состав:"3 флакона × 250 мл",Объём:"250мл × 3",Применение:"Старт цикла / пересадка",Совместимость:"Все системы"},stageKeys:[0]},
    {sku:"HRM-TX-001",name:"Hormotix Root",line:"Hormotix",lineCls:"b-hormotix",cat:"Биостимуляторы",price:49,unit:"л",dose:"3мл/10л",freq:"1× в 7–10 дней",short:"Гормональная формула укоренения. Ауксины + цитокинины + витамины.",desc:"Hormotix Root использует точное сочетание ауксинов, витаминов полного спектра и аминокислотных матриц для стимуляции корнеобразования и быстрого старта вегетации. Повышает стрессоустойчивость молодых растений.",specs:{Основа:"Ауксины + ЦК",Объём:"1 л",Стадия:"Ювенильная–Вега",Метод:"Полив / листовой"},stageKeys:[0,1]},
    {sku:"HRM-TX-002",name:"Hormotix Bloom",line:"Hormotix",lineCls:"b-hormotix",cat:"Биостимуляторы",price:54,unit:"л",dose:"4мл/10л",freq:"1× в 7 дней",short:"Гормональная архитектура цветения. Гиббереллины + цитокинины.",desc:"Работает как архитектор гормонального перехода: снижает ауксины, увеличивает гиббереллины и цитокинины в нужный момент. Инициирует смену меристемы, закладывает цветочные почки, усиливает бутонизацию.",specs:{Основа:"Гиббереллины + ЦК",Объём:"1 л",Стадия:"Предцвет–Цветение",Метод:"Полив / листовой"},stageKeys:[3,4]},
    {sku:"HRM-TX-003",name:"Hormotix Grow",line:"Hormotix",lineCls:"b-hormotix",cat:"Биостимуляторы",price:47,unit:"л",dose:"3мл/10л",freq:"1× в 7 дней",short:"Вегетативная гормональная поддержка. Максимальный фотосинтез и рост.",desc:"Стимулирует деление и удлинение клеток в вегетативной фазе: ускоряет рост листьев, удлинение стебля, ветвление. Содержит органические биостимуляторы и специализированные аминокислоты.",specs:{Основа:"Ауксины + ГК",Объём:"1 л",Стадия:"Вегетация",Метод:"Листовой / полив"},stageKeys:[1,2]},
    {sku:"ALC-BASE-001",name:"Alchemic Base Complex",line:"Alchemic",lineCls:"b-alchemic",cat:"Питание",price:24.50,unit:"кг",dose:"2 г/л",freq:"Каждый полив",short:"Базовое NPK питание. Фундамент стабильного роста без засоления.",desc:"Структурированная основа питания: обеспечивает стабильный азотный обмен, мощную листовую массу, здоровую корневую систему. Формула исключает накопление солей и перекосы питания при любых схемах полива.",specs:{NPK:"20-10-10 (база)",Форма:"Растворимый порошок",Объём:"1 кг",EC_влияние:"~0.4 мС/г/л"},stageKeys:[1,2,3,4,5,6]},
    {sku:"ALC-CORR-001",name:"Alchemic Weekly Corrector",line:"Alchemic",lineCls:"b-alchemic",cat:"Питание",price:32,unit:"л",dose:"5мл/10л",freq:"Еженедельно",short:"Недельный корректор питания. Точная настройка по фазам без смены раствора.",desc:"Точечная коррекция питания по фазам роста. Корректирует без полной замены раствора, контролирует морфологию и метаболизм. Содержит хелатированные микроэлементы и осмотические регуляторы.",specs:{Тип:"Микро/макро коррект.",Объём:"1 л",Частота:"1× в неделю",Совместимость:"Все линейки"},stageKeys:[0,1,2,3,4,5,6,7]},
    {sku:"ALC-FOL-001",name:"Alchemic Foliar",line:"Alchemic",lineCls:"b-alchemic",cat:"Питание",price:28,unit:"л",dose:"3мл/л воды",freq:"По ситуации",short:"Листовая подкормка. Быстрая помощь при стрессе и дефицитах.",desc:"Сигнальная регуляция через листовой аппарат. Быстрая коррекция дефицитов без вмешательства в корневую зону. Поддержка фотосинтеза, иммунитета и адаптации к стрессу.",specs:{Метод:"Листовое опрыскивание",Объём:"1 л",Время:"Утро или вечер",Температура:"< 25°C"},stageKeys:[1,2,3,4,5]},
    {sku:"STR-ENV-001",name:"Stereell Environment Shield",line:"Stereell",lineCls:"b-stereell",cat:"Санитария",price:45,unit:"л",dose:"1:10 разведение",freq:"1× в 2 нед.",short:"Защита среды. HOCl дезинфекция воздуха, поверхностей, помещений.",desc:"Профессиональная санитарная обработка среды выращивания: воздух, поверхности, стены, оборудование. Уничтожает бактерии, грибы и споры. Мягкая дезинфекция HOCl — безопасна для персонала и растений.",specs:{"Активное в-во":"HOCl 0.5%",Объём:"5 л",Метод:"Опрыскивание / туман","pH":"5.5–7.0"},stageKeys:[0,7,8]},
    {sku:"STR-INF-001",name:"Stereell DeepClean",line:"Stereell",lineCls:"b-stereell",cat:"Санитария",price:59,unit:"л",dose:"100мл/м²",freq:"Между циклами",short:"H₂O₂ протокол. Глубокая санитария резервуаров, труб, шлангов.",desc:"Промышленная глубокая очистка инфраструктуры: резервуары, трубопроводы, шланги, системы орошения. Удаляет органику, слизь, биоплёнки патогенов. Протоколы DeepClean™ и HeavyClean™.",specs:{"Активное в-во":"H₂O₂ 35%",Объём:"1 л",Метод:"Залив / замачивание",Воздействие:"20–60 мин"},stageKeys:[8]},
    {sku:"HOCL-01",name:"HOCl Дезинфектант 5L",line:"Stereell",lineCls:"b-stereell",cat:"Санитария",price:38,unit:"л",dose:"5мл/л",freq:"Перед циклом",short:"Мягкая биоцидная дезинфекция. Безопасен, без запаха.",desc:"Биоцидный дезинфектант на основе гипохлорита. Мягкий, без запаха, безопасен для персонала в рекомендованных концентрациях. Применяется для поверхностей и оборудования перед запуском цикла.",specs:{"Активное в-во":"HOCl 0.05%",Объём:"5 л","pH":"6.0–7.0",Безопасность:"Класс 4"},stageKeys:[0]},
    {sku:"AST-LED-200",name:"AsterX LED 200W",line:"AsterX",lineCls:"b-asterx",cat:"Освещение",price:420,unit:"шт",dose:"—",freq:"—",short:"Премиальный LED с регулируемым спектром. DMX / 1-10V управление.",desc:"Суперсвет с полным контролем: сверхточная настройка спектра, интеграция с Bulldoser® и Vydra Buckets®. Превращает свет в полноценный инструмент управления растением.",specs:{Мощность:"200 Вт",PPFD:"≥ 800 µmol/m²/s",Спектр:"Full / регул.",Управление:"DMX / 1-10V"},stageKeys:[0,1,2,3,4,5,6,7]},
    {sku:"AST-LED-100",name:"AsterX LED 100W",line:"AsterX",lineCls:"b-asterx",cat:"Освещение",price:260,unit:"шт",dose:"—",freq:"—",short:"Компактный LED для малых модулей. Полный спектр, высокий КПД.",desc:"Compact-версия для малых модулей и рассадных зон. Полный спектр, высокий КПД. Совместим с системами управления SB Holder.",specs:{Мощность:"100 Вт",PPFD:"≥ 400 µmol/m²/s",Спектр:"Full",Управление:"1-10V"},stageKeys:[0,1]},
    {sku:"AST-LED-BOT",name:"AsterX Bottom Light",line:"AsterX",lineCls:"b-asterx",cat:"Освещение",price:180,unit:"шт",dose:"—",freq:"—",short:"Нижняя досветка. Интеграция с Vydra Buckets®.",desc:"Нижняя и боковая досветка для максимального использования световой мощи. Специально разработана для совместной работы с горшками Vydra Buckets®.",specs:{Мощность:"60 Вт",Тип:"Bottom / Side",Интеграция:"Vydra Buckets","IP":"IP54"},stageKeys:[0,1,2,3,4,5,6]},
    {sku:"BLD-DOS-001",name:"Bulldoser Mini",line:"Bulldoser",lineCls:"b-bulldoser",cat:"Автоматика",price:290,unit:"шт",dose:"—",freq:"—",short:"Умный 4-канальный дозатор. WiFi / App управление.",desc:"Интеллектуальная система управления питательным раствором. Программируемый дозатор для малых и средних систем. Точное управление pH и EC в реальном времени.",specs:{Насосов:"4 канала",Расход:"до 0.5 л/мин",Управление:"WiFi / App",Интеграция:"SB Holder"},stageKeys:[]},
    {sku:"BLD-DOS-003",name:"Bulldoser Pro",line:"Bulldoser",lineCls:"b-bulldoser",cat:"Автоматика",price:590,unit:"шт",dose:"—",freq:"—",short:"8-канальный профессиональный дозатор. Modbus / REST интеграция.",desc:"Профессиональная система для ферм любого масштаба. 8 независимых каналов, PID-регулирование pH и EC, интеграция с SB Holder PLC через Modbus RTU.",specs:{Насосов:"8 каналов",Расход:"до 2 л/мин",Управление:"Modbus / REST",Интеграция:"SB Holder PLC"},stageKeys:[]},
    {sku:"GVG-SEN-001",name:"GVagon Sensor Kit",line:"GVagon",lineCls:"b-gvagon",cat:"Сенсоры",price:340,unit:"компл",dose:"—",freq:"—",short:"Полный набор: Темп / EC / pH / CO₂. Plug&Play для SB Holder.",desc:"Комплект из четырёх прецизионных сенсоров для мониторинга всех ключевых параметров среды. Plug&Play подключение к контроллеру SB Holder. RS485 шина, калибровка в комплекте.",specs:{Сенсоров:"4 типа",Шина:"RS485 / I2C",Совместимость:"SB Holder",Точность:"±0.01 pH"},stageKeys:[]},
    {sku:"GVG-EC",name:"GVagon EC Sensor",line:"GVagon",lineCls:"b-gvagon",cat:"Сенсоры",price:89,unit:"шт",dose:"—",freq:"—",short:"Высокоточный датчик EC питательного раствора.",desc:"Прецизионный датчик электропроводности. Широкий диапазон, компенсация температуры, цифровой RS485 выход.",specs:{Диапазон:"0–20 мС/см",Точность:"±0.02 мС",Шина:"RS485",Калибровка:"В комплекте"},stageKeys:[]},
    {sku:"GVG-PH",name:"GVagon pH Sensor",line:"GVagon",lineCls:"b-gvagon",cat:"Сенсоры",price:79,unit:"шт",dose:"—",freq:"—",short:"Прецизионный датчик pH с компенсацией температуры.",desc:"Измерение pH с автокомпенсацией температуры. Сменный электрод, долгий ресурс, цифровой интерфейс.",specs:{Диапазон:"0–14 pH",Точность:"±0.01 pH",Шина:"RS485",Электрод:"Сменный"},stageKeys:[]},
    {sku:"GVG-CO2",name:"GVagon CO₂ Sensor",line:"GVagon",lineCls:"b-gvagon",cat:"Сенсоры",price:120,unit:"шт",dose:"—",freq:"—",short:"Датчик CO₂ для управления газовым составом атмосферы.",desc:"NDIR-датчик CO₂ для точного контроля газового состава. Автокалибровка, цифровой RS485 выход, интеграция с системами вентиляции через SB Holder.",specs:{Диапазон:"0–5000 ppm",Точность:"±30 ppm",Прогрев:"< 2 мин",Шина:"RS485"},stageKeys:[]},
    {sku:"VYD-BKT-01",name:"Vydra Bucket Single",line:"Vydra Buckets",lineCls:"b-vydra",cat:"Орошение",price:35,unit:"шт",dose:"—",freq:"—",short:"Гибридный горшок с автоорошением. Совместим с Bulldoser® и AsterX®.",desc:"Высокотехнологичное гибридное посадочное место с нижней системой автополива. Точная подача раствора непосредственно в корневую зону, интеграция с системами Bulldoser® и нижней досветкой AsterX®.",specs:{Объём:"20 л",Материал:"PP пищевой",Интеграция:"Bulldoser / AsterX",Порт:"3/4 дюйм"},stageKeys:[]},
    {sku:"VYD-BKT-08",name:"Vydra Bucket Set ×8",line:"Vydra Buckets",lineCls:"b-vydra",cat:"Орошение",price:249,unit:"компл",dose:"—",freq:"—",short:"Модульный комплект ×8 с распределительным коллектором.",desc:"Готовое решение для одного модуля ситифермы: 8 горшков + распределительный коллектор. Пространственная компоновка для вертикальных ферм, полная интеграция с Bulldoser® и AsterX®.",specs:{Состав:"8 шт + коллектор",Объём:"20 л × 8",Интеграция:"Bulldoser / AsterX",Скидка:"~11% vs 8×Single"},stageKeys:[]},
    {sku:"SBH-PLC-001",name:"SB Holder PLC Core",line:"SB Holder",lineCls:"b-sb",cat:"Контроллер",price:890,unit:"шт",dose:"—",freq:"—",short:"Центральный мозг фермы. PLC + IoT сервер + SSD. Modbus/REST.",desc:"Центральная управляющая система фермы: промышленный PLC, встроенный IoT-сервер с SSD, 32 цифровых входа. Удалённое управление всеми компонентами через Web-интерфейс и мобильное приложение.",specs:{Протоколы:"Modbus / REST / MQTT",Хранение:"SSD 256 ГБ",Входов:"32 цифровых",Управление:"Web / App / VPN"},stageKeys:[]},
    {sku:"SBH-IOT-001",name:"SB Holder IoT Module",line:"SB Holder",lineCls:"b-sb",cat:"Контроллер",price:290,unit:"шт",dose:"—",freq:"—",short:"Модуль расширения IoT. Wi-Fi / Ethernet / Облако.",desc:"Расширительный модуль для подключения фермы к облачным сервисам. Wi-Fi/Ethernet, MQTT broker, REST API, интеграция с внешними платформами агромониторинга.",specs:{Подключение:"WiFi / ETH",Облако:"Да",Протокол:"MQTT / REST",Совместимость:"SB Holder PLC"},stageKeys:[]},
    {sku:"RO-100",name:"РО-установка 100 л/ч",line:"Инфраструктура",lineCls:"b-infra",cat:"Вода/Воздух",price:450,unit:"шт",dose:"—",freq:"—",short:"Система обратного осмоса. Удаление солей, хлора, примесей.",desc:"Трёхступенчатая система водоподготовки: механический фильтр, угольный блок, RO-мембрана. Подготовка воды с нулевым TDS для точного контроля питания.",specs:{Производит:"100 л/ч",Мембрана:"RO 75 GPD",Фильтров:"3 ступени",Ресурс:"12 мес."},stageKeys:[]},
    {sku:"VENT-200",name:"Вентилятор HEPA 200",line:"Инфраструктура",lineCls:"b-infra",cat:"Вода/Воздух",price:280,unit:"шт",dose:"—",freq:"—",short:"Вентилятор с HEPA + угольным фильтром. Споры, бактерии, запахи.",desc:"Система воздухоочистки для замкнутых пространств: HEPA фильтр удаляет 99.97% частиц ≥ 0.3 мкм, угольный блок нейтрализует запахи. IP44, бесшумный двигатель.",specs:{Поток:"200 м³/ч",Фильтры:"HEPA + уголь","Шум":"< 45 дБ","IP":"IP44"},stageKeys:[]},
  ],

  stages: [
    {key:"juvenile",name:"Ювенильная",emoji:"🌱",npk:"3-1-2",ec:"0.5–1.0",ph:"5.5–6.2",temp:"22–26",rh:"65–75",co2:"400–600",light:"100–200",photo:"16–18ч",products:["ACT-BIO-001","ACT-BIO-002","HRM-TX-001"],hormones:{Ауксины:40,Гиббереллины:35,Цитокинины:75,Этилен:10,АБК:10}},
    {key:"vegetative",name:"Вегетация",emoji:"🌿",npk:"20-10-10",ec:"1.2–2.0",ph:"5.5–6.2",temp:"24–28",rh:"60–70",co2:"800–1200",light:"300–600",photo:"18–24ч",products:["ALC-BASE-001","HRM-TX-003","ACT-BIO-001"],hormones:{Ауксины:80,Гиббереллины:50,Цитокинины:80,Этилен:15,АБК:10}},
    {key:"late_veg",name:"Поздняя вега",emoji:"🍃",npk:"12-12-12",ec:"1.4–2.2",ph:"5.5–6.0",temp:"24–27",rh:"55–65",co2:"800–1000",light:"400–700",photo:"16–18ч",products:["ALC-BASE-001","ALC-CORR-001","HRM-TX-003"],hormones:{Ауксины:50,Гиббереллины:50,Цитокинины:50,Этилен:15,АБК:15}},
    {key:"preflower",name:"Предцвет",emoji:"🌸",npk:"10-30-20",ec:"1.2–1.8",ph:"5.6–6.0",temp:"22–26",rh:"50–60",co2:"600–800",light:"300–600",photo:"12–14ч",products:["HRM-TX-002","ALC-BASE-001","ACT-BIO-001"],hormones:{Ауксины:25,Гиббереллины:75,Цитокинины:75,Этилен:15,АБК:10}},
    {key:"early_flower",name:"Цветение",emoji:"🌺",npk:"12-12-36",ec:"1.4–2.0",ph:"5.6–6.2",temp:"22–26",rh:"50–60",co2:"600–900",light:"600–900",photo:"12ч",products:["HRM-TX-002","ALC-BASE-001","ALC-CORR-001"],hormones:{Ауксины:20,Гиббереллины:40,Цитокинины:45,Этилен:45,АБК:15}},
    {key:"fruit_set",name:"Завязь",emoji:"🍈",npk:"5-10-10",ec:"1.2–1.8",ph:"5.6–6.2",temp:"20–26",rh:"50–65",co2:"600–800",light:"400–800",photo:"12ч",products:["ALC-BASE-001","ALC-CORR-001","ALC-FOL-001"],hormones:{Ауксины:40,Гиббереллины:20,Цитокинины:40,Этилен:25,АБК:15}},
    {key:"fruit_fill",name:"Налив",emoji:"🍑",npk:"6-12-36",ec:"1.4–2.2",ph:"5.5–6.2",temp:"20–26",rh:"50–60",co2:"600–900",light:"400–900",photo:"12ч",products:["ALC-BASE-001","ALC-CORR-001","ACT-BIO-001"],hormones:{Ауксины:20,Гиббереллины:15,Цитокинины:20,Этилен:55,АБК:20}},
    {key:"ripening",name:"Созревание",emoji:"🍊",npk:"3-5-30",ec:"1.0–1.6",ph:"5.6–6.5",temp:"18–25",rh:"45–60",co2:"400–800",light:"300–600",photo:"12ч",products:["ALC-CORR-001","STR-ENV-001"],hormones:{Ауксины:15,Гиббереллины:10,Цитокинины:15,Этилен:80,АБК:50}},
    {key:"finish",name:"Финиш",emoji:"✅",npk:"1-3-6",ec:"0.8–1.4",ph:"5.5–6.5",temp:"18–24",rh:"45–60",co2:"400–600",light:"200–400",photo:"12ч",products:["STR-INF-001","HOCL-01","STR-ENV-001"],hormones:{Ауксины:10,Гиббереллины:10,Цитокинины:10,Этилен:50,АБК:80}},
  ],

  lineColors: {
    "Activille":"#88D49A","Hormotix":"#90CAF9","Alchemic":"#FFD54F",
    "Stereell":"#FFB74D","AsterX":"#F48FB1","Bulldoser":"#B0BEC5",
    "GVagon":"#81D4FA","Vydra Buckets":"#CE93D8","SB Holder":"#80CBC4","Инфраструктура":"#90A4AE"
  }
};

// ── CART ──
const Cart = {
  items: [],
  load() { try { this.items = JSON.parse(localStorage.getItem('gg_cart')||'[]'); } catch(e){this.items=[];} },
  save() { try { localStorage.setItem('gg_cart', JSON.stringify(this.items)); } catch(e){} },
  add(sku) {
    this.load();
    const p = GG.products.find(x=>x.sku===sku);
    if(!p) return;
    const ex = this.items.find(x=>x.sku===sku);
    if(ex) ex.qty++; else this.items.push({sku,qty:1});
    this.save(); this.updateUI(); this.toast(`✓ ${p.name} добавлен в корзину`);
  },
  remove(sku) { this.load(); this.items = this.items.filter(x=>x.sku!==sku); this.save(); this.updateUI(); this.renderDrawer(); },
  count() { this.load(); return this.items.reduce((a,x)=>a+x.qty,0); },
  total() { this.load(); return this.items.reduce((a,x)=>{ const p=GG.products.find(g=>g.sku===x.sku); return a+(p?p.price*x.qty:0); },0); },
  updateUI() {
    const cnt = this.count();
    document.querySelectorAll('.cart-count').forEach(el=>el.textContent=cnt);
  },
  renderDrawer() {
    this.load();
    const el = document.getElementById('cart-items');
    if(!el) return;
    if(!this.items.length){ el.innerHTML='<div class="cart-empty-msg">🛒 Корзина пуста<br><br>Добавьте товары из каталога</div>'; }
    else {
      el.innerHTML = this.items.map(item=>{
        const p = GG.products.find(x=>x.sku===item.sku);
        if(!p) return '';
        return `<div class="cart-item">
          <div class="cart-item-info">
            <div class="cart-item-name">${p.name} ×${item.qty}</div>
            <div class="cart-item-sku">${p.sku}</div>
          </div>
          <div style="display:flex;align-items:center;gap:8px">
            <div class="cart-item-price">€${(p.price*item.qty).toFixed(2)}</div>
            <button class="cart-item-remove" onclick="Cart.remove('${p.sku}')">×</button>
          </div>
        </div>`;
      }).join('');
    }
    const tv = document.getElementById('cart-total-val');
    if(tv) tv.textContent = `€${this.total().toFixed(2)}`;
  },
  toggle() {
    this.renderDrawer();
    document.getElementById('cart-drawer').classList.toggle('open');
    document.getElementById('drawer-overlay').classList.toggle('open');
  },
  close() {
    document.getElementById('cart-drawer').classList.remove('open');
    document.getElementById('drawer-overlay').classList.remove('open');
  },
  toast(msg) {
    const t = document.getElementById('gg-toast');
    if(!t) return;
    t.textContent = msg; t.classList.add('show');
    clearTimeout(t._timer);
    t._timer = setTimeout(()=>t.classList.remove('show'), 2800);
  }
};

// ── NAV HIGHLIGHT ──
function setActiveNav() {
  const path = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links a').forEach(a=>{
    const href = a.getAttribute('href')||'';
    a.classList.toggle('active', href.includes(path) || (path===''&&href.includes('index')));
  });
}

document.addEventListener('DOMContentLoaded',()=>{
  Cart.updateUI();
  setActiveNav();
});
