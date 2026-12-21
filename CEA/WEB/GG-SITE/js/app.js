// ═══════════════════════════════
//   GOLDEN GREENS CROP® — SHARED
// ═══════════════════════════════

// ── PRODUCTS DATA ──────────────
const GG_PRODUCTS = [
  {sku:"ACT-BIO-001",name:"Activille BIO Microactiville",line:"Activille",cat:"Биология",price:79,unit:"л",dose:"5 мл / 10 л",freq:"Каждый полив",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Живая пробиотическая биосистема для корней нового поколения. Формирует биоплёнку в ризосфере, блокирует патогены, нормализует ОВП. Ключевой элемент защиты и питания растений.",
   full:"Microactiville создаёт биоплёнку из полезных микроорганизмов, покрывающую корни защитным слоем. Физически блокирует патогены, удерживает влагу и питание, нормализует pH и ОВП. Включает ISR — системную устойчивость к болезням и стрессу.",
   specs:{Объём:"1 л",Концентрация:"Высокая",Применение:"Полив / замачивание",Совместимость:"Все системы",Хранение:"+4…+15°C",Срок_годности:"12 мес."}},
  {sku:"ACT-BIO-002",name:"Activille BIO Starter Pack",line:"Activille",cat:"Биология",price:129,unit:"компл",dose:"10 мл / 10 л",freq:"Первые 2 нед.",stages:[0,1],
   desc:"Стартовый набор микробиоты — комплект 3 флаконов. Повышенная доза для быстрого запуска ризосферы при пересадке или старте нового цикла.",
   full:"Комплект для максимально быстрого колонизирования корневой зоны при запуске нового цикла выращивания. Включает три специализированных концентрата разных штаммов.",
   specs:{Состав:"Комплект 3 фл.",Объём:"250 мл × 3",Применение:"Старт цикла",Совместимость:"Все системы",Хранение:"+4…+15°C",Срок_годности:"12 мес."}},
  {sku:"HRM-TX-001",name:"Hormotix Root",line:"Hormotix",cat:"Биостимуляторы",price:49,unit:"л",dose:"3 мл / 10 л",freq:"1 × 7–10 дней",stages:[0,1],
   desc:"Гормональная формула укоренения. Ауксины + цитокинины + витамины. Мощная корневая система, быстрый старт вегетации, минимальный стресс пересадки.",
   full:"Точная смесь ауксинов и цитокининов активирует меристему корня, ускоряя ризогенез. Витаминная матрица поддерживает клеточный метаболизм в критической фазе.",
   specs:{Основа:"Ауксины + Цитокинины",Объём:"1 л",Стадия:"Ювенильная — Вега",Метод:"Полив / листовой",Срок_пост:"5 дней",Совместимость:"Все системы"}},
  {sku:"HRM-TX-002",name:"Hormotix Bloom",line:"Hormotix",cat:"Биостимуляторы",price:54,unit:"л",dose:"4 мл / 10 л",freq:"1 × 7 дней",stages:[3,4],
   desc:"Гормональная архитектура цветения. Гиббереллины + цитокинины. Индукция бутонов, закладка цветочных почек, плотная архитектура соцветий.",
   full:"Пиковые концентрации гиббереллинов и цитокининов обеспечивают переключение меристемы с вегетативной на репродуктивную программу. Критически важен в предцветной фазе.",
   specs:{Основа:"Гиббереллины + ЦК",Объём:"1 л",Стадия:"Предцвет — Цветение",Метод:"Полив / листовой",Срок_пост:"5 дней",Совместимость:"Все системы"}},
  {sku:"HRM-TX-003",name:"Hormotix Grow",line:"Hormotix",cat:"Биостимуляторы",price:47,unit:"л",dose:"3 мл / 10 л",freq:"1 × 7 дней",stages:[1,2],
   desc:"Вегетативная гормональная поддержка. Ауксины + гиббереллины. Ускорение роста листьев, удлинение стебля, максимальный фотосинтез в вегетативной фазе.",
   full:"Оптимальное соотношение ауксинов и гиббереллинов стимулирует клеточное удлинение и деление, обеспечивая стремительный рост в вегетативной фазе без перекосов.",
   specs:{Основа:"Ауксины + ГК",Объём:"1 л",Стадия:"Вегетация",Метод:"Листовой / полив",Срок_пост:"5 дней",Совместимость:"Все системы"}},
  {sku:"ALC-BASE-001",name:"Alchemic Base Complex",line:"Alchemic",cat:"Питание",price:24.50,unit:"кг",dose:"2 г / л",freq:"Каждый полив",stages:[1,2,3,4,5,6,7],
   desc:"Базовое NPK питание. Фундамент роста: стабильный азотный обмен, мощная листовая масса, здоровая корневая система. Без засоления и перекосов.",
   full:"Структурированная растворимая формула с chelated микроэлементами. Буферирует pH раствора, обеспечивает стабильное EC при минимальном риске засоления субстрата.",
   specs:{NPK:"20-10-10 (базовый)",Форма:"Растворимый порошок",Объём:"1 кг",EC_влияние:"~0.4 мС/г/л",Растворимость:"Полная при 20°C",pH:"5.8–6.5"}},
  {sku:"ALC-CORR-001",name:"Alchemic Weekly Corrector",line:"Alchemic",cat:"Питание",price:32,unit:"л",dose:"5 мл / 10 л",freq:"1 × неделю",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Недельный корректор питания. Точная настройка по фазам роста без полной смены раствора. Контроль морфологии и метаболизма растения.",
   full:"Жидкий концентрат microelement boost для еженедельной коррекции дефицитов без стресса полной замены раствора. Контролирует микро/макро баланс в критические периоды.",
   specs:{Тип:"Микро/макро коррект.",Объём:"1 л",Частота:"1 × неделю",Совместимость:"Все линейки Alchemic",pH_стаб:"Да",Хелаты:"EDTA / EDDHA"}},
  {sku:"ALC-FOL-001",name:"Alchemic Foliar",line:"Alchemic",cat:"Питание",price:28,unit:"л",dose:"3 мл / л воды",freq:"По ситуации",stages:[1,2,3,4],
   desc:"Листовая подкормка. Быстрая помощь при стрессе и дефицитах. Сигнальная регуляция, поддержка фотосинтеза, иммунитета и адаптации к стрессу.",
   full:"Высококонцентрированная листовая формула с быстрым поглощением через эпидермис листа. Включает кремний и аминокислоты для усиления стрессоустойчивости.",
   specs:{Метод:"Листовое опрыскивание",Объём:"1 л",Время:"Утро / вечер",Температура:"< 25°C",Концентрация:"0.3%",pH_раствора:"6.0–6.5"}},
  {sku:"STR-ENV-001",name:"Stereell Environment Shield",line:"Stereell",cat:"Санитария",price:45,unit:"л",dose:"1:10 разведение",freq:"1 × 2 нед.",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Environment Shield — защита среды. HOCl профессиональная дезинфекция воздуха, поверхностей и помещений. Уничтожение бактерий, грибов, спор. Профилактика биоплёнок.",
   full:"Электролизованная гипохлорная кислота (HOCl) — мощный биоцид, безопасный для растений в разведении. Эффективен против широкого спектра патогенов при нейтральном pH.",
   specs:{Активное_в:"HOCl 0.5%",Объём:"5 л",Метод:"Опрыскивание / туман",pH_раб:"5.5–7.0",CE_ISO:"CE",Хранение:"Тёмное, прохладное"}},
  {sku:"STR-INF-001",name:"Stereell DeepClean",line:"Stereell",cat:"Санитария",price:59,unit:"л",dose:"100 мл / м²",freq:"Между циклами",stages:[8],
   desc:"Глубокая санитария инфраструктуры — Stereell DeepClean™. H₂O₂ протокол: очистка резервуаров, труб, шлангов от органики, слизи, биоплёнок, водорослей.",
   full:"Стабилизированная перекись водорода с катализатором для усиления окислительного эффекта. Полное уничтожение органических загрязнений и биоплёнок за 20–60 минут.",
   specs:{Активное_в:"H₂O₂ 35%",Объём:"1 л",Метод:"Залив / замачивание",Воздействие:"20–60 мин.",Разведение:"1:10–1:50",CE_ISO:"CE"}},
  {sku:"HOCL-01",name:"HOCl Дезинфектант 5L",line:"Stereell",cat:"Санитария",price:38,unit:"л",dose:"5 мл / л",freq:"Перед циклом",stages:[0,8],
   desc:"Мягкая дезинфекция поверхностей, инструментов и оборудования. Биоцидный, без запаха, безопасный для растений в рабочем разведении.",
   full:"HOCl в рабочей концентрации 0.05% — финальная санитарная обработка перед запуском нового цикла. Совместим с Activille BIO при соблюдении интервала 24 ч.",
   specs:{Активное_в:"HOCl 0.05%",Объём:"5 л",pH:"6.0–7.0",Безопасность:"Класс 4",Срок_годн:"6 мес.",Совместимость:"После просушки"}},
  {sku:"AST-LED-200",name:"AsterX LED 200W",line:"AsterX",cat:"Освещение",price:420,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Премиальная LED-система. Регулируемый полный спектр для всех стадий. DMX/1-10V управление. Интеграция с SB Holder® и Bulldoser®. Верхний свет для модулей ситифермы.",
   full:"Топовый LED светильник с раздельным управлением каналами спектра. Эффективность ≥2.7 µmol/J. Алюминиевый корпус с пассивным охлаждением. Ресурс 50 000+ часов.",
   specs:{Мощность:"200 W",PPFD:"≥ 800 µmol/m²/s",Спектр:"Full / Регулируемый",Управление:"DMX / 1-10V",КПД:"≥ 2.7 µmol/J",IP:"IP54",CE_ISO:"CE / RoHS"}},
  {sku:"AST-LED-100",name:"AsterX LED 100W",line:"AsterX",cat:"Освещение",price:260,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Компактный LED для малых модулей и дополнительной досветки. Полный спектр, высокий КПД, тихое пассивное охлаждение.",
   full:"Уменьшенная версия AsterX для вторичного освещения, малых гроу-боксов или многоярусных стеллажей. Те же спектральные характеристики, меньший форм-фактор.",
   specs:{Мощность:"100 W",PPFD:"≥ 400 µmol/m²/s",Спектр:"Full",Управление:"1-10V",IP:"IP54",CE_ISO:"CE / RoHS"}},
  {sku:"AST-LED-BOT",name:"AsterX Bottom Light",line:"AsterX",cat:"Освещение",price:180,unit:"шт",dose:"—",freq:"—",stages:[1,2,3,4,5,6,7],
   desc:"Нижняя досветка для максимальной утилизации световой мощи. Интеграция с Vydra Buckets® для подсветки снизу. Увеличивает равномерность освещения.",
   full:"Специализированный боковой / нижний светильник для досветки нижнего яруса листьев и корзин. Повышает фотосинтетическую активность на 15–25% при правильном размещении.",
   specs:{Мощность:"60 W",Тип:"Bottom / Side",Интеграция:"Vydra Buckets",IP:"IP54",Форм_фактор:"Полоса 60 см",CE_ISO:"CE / RoHS"}},
  {sku:"BLD-DOS-001",name:"Bulldoser Mini",line:"Bulldoser",cat:"Автоматика",price:290,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Умная система управления питательным раствором для малых систем. 4-канальный программируемый дозатор pH/EC. WiFi-управление через приложение.",
   full:"Compact dosing controller с 4 перистальтическими насосами для малых и средних систем. Управляется через мобильное приложение. Интегрируется с SB Holder через API.",
   specs:{Насосов:"4 канала",Расход:"до 0.5 л/мин",Управление:"WiFi / App",Интеграция:"SB Holder REST",Питание:"12V DC",IP:"IP44"}},
  {sku:"BLD-DOS-003",name:"Bulldoser Pro",line:"Bulldoser",cat:"Автоматика",price:590,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Профессиональный 8-канальный программируемый дозатор. pH/EC контроль в реальном времени. Modbus интеграция с SB Holder PLC.",
   full:"Флагманский dosing controller с 8 независимыми каналами дозирования. Hardened корпус. Modbus RTU/TCP для интеграции с промышленными PLC. Журнал дозирования.",
   specs:{Насосов:"8 каналов",Расход:"до 2 л/мин",Управление:"Modbus / REST",Интеграция:"SB Holder PLC",Питание:"24V DC",IP:"IP65",CE_ISO:"CE"}},
  {sku:"GVG-SEN-001",name:"GVagon Sensor Kit",line:"GVagon",cat:"Сенсоры",price:340,unit:"компл",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Полный набор сенсоров для мониторинга условий роста. Температура, EC, pH, CO₂ в одном наборе. Plug&Play для SB Holder.",
   full:"Комплект из 4 датчиков с унифицированным интерфейсом RS485. Готов к подключению к SB Holder PLC без дополнительной конфигурации. Включает калибровочные растворы.",
   specs:{Состав:"Темп + EC + pH + CO₂",Подключение:"RS485",Совместимость:"SB Holder",Точность_pH:"±0.01",Точность_EC:"±0.02 мС/см",CE_ISO:"CE"}},
  {sku:"GVG-EC",name:"GVagon EC Sensor",line:"GVagon",cat:"Сенсоры",price:89,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Высокоточный датчик электропроводности питательного раствора для постоянного мониторинга. RS485/Modbus.",
   full:"Датчик EC с температурной компенсацией и двухточечной калибровкой. Коррозионностойкий зонд из нержавеющей стали. Ресурс ≥3 лет непрерывной работы.",
   specs:{Диапазон:"0–20 мС/см",Точность:"±0.02",Подключение:"RS485",Калибровка:"2-точечная",Материал:"316L SS",IP:"IP68"}},
  {sku:"GVG-PH",name:"GVagon pH Sensor",line:"GVagon",cat:"Сенсоры",price:79,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Прецизионный датчик pH для постоянного мониторинга кислотности питательного раствора. Сменный электрод.",
   full:"Промышленный pH-зонд с двойным электродом и автоматической температурной компенсацией. Сменный электрод продлевает ресурс прибора. Kalibrovka в 2–3 точках.",
   specs:{Диапазон:"0–14",Точность:"±0.01",Подключение:"RS485",Электрод:"Сменный",Компенсация:"Автоматическая",IP:"IP68"}},
  {sku:"GVG-CO2",name:"GVagon CO₂ Sensor",line:"GVagon",cat:"Сенсоры",price:120,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Датчик концентрации CO₂ для управления газовым составом атмосферы теплицы или ситифермы.",
   full:"NDIR-датчик CO₂ с автокалибровкой ABC. Работает только при включённом освещении для учёта реального фотосинтеза. Интегрируется с системой CO₂-инжекции через SB Holder.",
   specs:{Диапазон:"0–5000 ppm",Точность:"±30 ppm",Подключение:"RS485",Принцип:"NDIR",Прогрев:"2 мин.",IP:"IP44"}},
  {sku:"VYD-BKT-01",name:"Vydra Bucket Single",line:"Vydra Buckets",cat:"Орошение",price:35,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Высокотехнологичный гибридный горшок с автоматическим орошением снизу. Совместим с Bulldoser® и нижней досветкой AsterX®.",
   full:"Двойной корпус с автономной зоной орошения снизу. Корни самостоятельно всасывают воду по мере необходимости — исключается переполив. Крепление под Bottom Light снизу.",
   specs:{Объём:"20 л",Материал:"PP пищевой",Интеграция:"Bulldoser / AsterX BOT",Порт:"3/4″",Дренаж:"Встроенный",IP:"—"}},
  {sku:"VYD-BKT-08",name:"Vydra Bucket Set ×8",line:"Vydra Buckets",cat:"Орошение",price:249,unit:"компл",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Комплект из 8 горшков с системой автоорошения и коллектором. Готовое решение для полного модуля ситифермы.",
   full:"Полный модуль 8 × Vydra Bucket + коллектор + шланги. Подключается к Bulldoser одним штуцером. Сэкономьте 11% против покупки по одному.",
   specs:{Состав:"8 шт. + коллектор",Объём:"20 л × 8",Интеграция:"Bulldoser / AsterX",Соединение:"Push-fit 3/4″",Монтаж:"Plug & Play",Экономия:"11% vs 1 шт."}},
  {sku:"SBH-PLC-001",name:"SB Holder PLC Core",line:"SB Holder",cat:"Контроллер",price:890,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Центральный мозг фермы. PLC + IoT сервер + SSD хранилище. Удалённое управление всеми компонентами через Web/App. Modbus/REST/MQTT.",
   full:"Промышленный контроллер с встроенным IoT-сервером. Управляет освещением, поливом, дозированием, климатом и всеми GVagon-сенсорами. Хранение логов на встроенном SSD. OTA-обновления.",
   specs:{Протоколы:"Modbus / REST / MQTT",Хранение:"SSD 256 ГБ",Управление:"Web / iOS / Android",Входов:"32 цифровых",Выходов:"16 цифровых",CE_ISO:"CE / EMC",Срок_пост:"35 дней"}},
  {sku:"SBH-IOT-001",name:"SB Holder IoT Module",line:"SB Holder",cat:"Контроллер",price:290,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Расширительный IoT модуль для удалённого мониторинга и управления. Wi-Fi/Ethernet, интеграция с облаком, REST API.",
   full:"Дополнительный модуль расширения для SB Holder PLC. Добавляет облачное хранение, push-уведомления, API для интеграции с ERP/CRM/1C. WiFi 2.4/5 ГГц.",
   specs:{Подключение:"WiFi / ETH",Облако:"Да",API:"REST / MQTT",Совместимость:"SB Holder PLC",Питание:"PoE / 12V",CE_ISO:"CE"}},
  {sku:"RO-100",name:"РО-установка 100л/ч",line:"Инфраструктура",cat:"Вода/Воздух",price:450,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Система обратного осмоса для подготовки воды. Фильтр + мембрана. Удаление солей, хлора, примесей. Подготовленная вода — основа стабильного EC.",
   full:"3-ступенчатая система очистки: механический префильтр → угольный блок → RO мембрана. Производительность 100 л/ч. Ресурс мембраны 12 месяцев при нормальных условиях.",
   specs:{Производит.:"100 л/ч",Мембрана:"RO 75 GPD",Фильтров:"3 ступени",Ресурс:"12 мес.",Соединение:"1/4″",CE_ISO:"CE"}},
  {sku:"VENT-200",name:"Вентилятор HEPA 200",line:"Инфраструктура",cat:"Вода/Воздух",price:280,unit:"шт",dose:"—",freq:"—",stages:[0,1,2,3,4,5,6,7,8],
   desc:"Вентилятор с HEPA и угольным фильтром. Очистка воздуха от спор, бактерий, запахов. Фундамент санитарии воздуха в закрытых системах.",
   full:"Комбинированная система вентиляции и очистки воздуха. HEPA H13 задерживает споры и бактерии. Угольный фильтр нейтрализует запахи. Скорость регулируется 0–100%.",
   specs:{Поток:"200 м³/ч",Фильтры:"HEPA H13 + активный уголь",Уровень_шума:"< 45 дБ",IP:"IP44",Регулировка:"0–100%",CE_ISO:"CE / RoHS"}},
];

const GG_LINES = [
  {id:"Activille",icon:"🦠",color:"#7BC96F",desc:"Биология ризосферы"},
  {id:"Hormotix",icon:"⚗️",color:"#90CAF9",desc:"Фитогормональная архитектура"},
  {id:"Alchemic",icon:"🧪",color:"#FFD54F",desc:"Система питания NPK"},
  {id:"Stereell",icon:"🛡️",color:"#FFCA28",desc:"Биобезопасность фермы"},
  {id:"AsterX",icon:"💡",color:"#F48FB1",desc:"Профессиональное освещение"},
  {id:"Bulldoser",icon:"⚙️",color:"#B0BEC5",desc:"Интеллектуальный дозатор"},
  {id:"GVagon",icon:"📡",color:"#81D4FA",desc:"Сенсоры и управление"},
  {id:"Vydra Buckets",icon:"💧",color:"#CE93D8",desc:"Гидросистема автоорошения"},
  {id:"SB Holder",icon:"🖥️",color:"#80CBC4",desc:"Центральный контроллер"},
];

const GG_STAGES = [
  {key:"juvenile",name:"Ювенильная",icon:"🌱",npk:"3-1-2",ec:"0.5–1.0",ph:"5.5–6.2",temp:"22–26",rh:"65–75",co2:"400–600",light:"100–200",photo:"16–18ч",
   hormones:{Ауксины:40,Гиббереллины:35,Цитокинины:75,Этилен:10,АБК:10},
   products:["ACT-BIO-001","ACT-BIO-002","HRM-TX-001"]},
  {key:"vegetative",name:"Вегетативная",icon:"🌿",npk:"20-10-10",ec:"1.2–2.0",ph:"5.5–6.2",temp:"24–28",rh:"60–70",co2:"800–1200",light:"300–600",photo:"18–24ч",
   hormones:{Ауксины:80,Гиббереллины:50,Цитокинины:80,Этилен:15,АБК:10},
   products:["ALC-BASE-001","HRM-TX-003","ACT-BIO-001"]},
  {key:"late_veg",name:"Поздняя вега",icon:"🍃",npk:"12-12-12",ec:"1.4–2.2",ph:"5.5–6.0",temp:"24–27",rh:"55–65",co2:"800–1000",light:"400–700",photo:"16–18ч",
   hormones:{Ауксины:50,Гиббереллины:50,Цитокинины:50,Этилен:15,АБК:15},
   products:["ALC-BASE-001","ALC-CORR-001","ACT-BIO-001"]},
  {key:"preflower",name:"Предцвет",icon:"🌸",npk:"10-30-20",ec:"1.2–1.8",ph:"5.6–6.0",temp:"22–26",rh:"50–60",co2:"600–800",light:"300–600",photo:"12–14ч",
   hormones:{Ауксины:25,Гиббереллины:75,Цитокинины:75,Этилен:15,АБК:10},
   products:["HRM-TX-002","ALC-BASE-001","ACT-BIO-001"]},
  {key:"early_flower",name:"Раннее цветение",icon:"🌺",npk:"12-12-36",ec:"1.4–2.0",ph:"5.6–6.2",temp:"22–26",rh:"50–60",co2:"600–900",light:"600–900",photo:"12ч",
   hormones:{Ауксины:20,Гиббереллины:40,Цитокинины:45,Этилен:45,АБК:15},
   products:["HRM-TX-002","ALC-BASE-001","ALC-CORR-001"]},
  {key:"fruit_set",name:"Завязь плодов",icon:"🍈",npk:"5-10-10",ec:"1.2–1.8",ph:"5.6–6.2",temp:"20–26",rh:"50–65",co2:"600–800",light:"400–800",photo:"12ч",
   hormones:{Ауксины:40,Гиббереллины:20,Цитокинины:40,Этилен:25,АБК:15},
   products:["ALC-BASE-001","ALC-CORR-001","ALC-FOL-001"]},
  {key:"fruit_fill",name:"Налив плодов",icon:"🍑",npk:"6-12-36",ec:"1.4–2.2",ph:"5.5–6.2",temp:"20–26",rh:"50–60",co2:"600–900",light:"400–900",photo:"12ч",
   hormones:{Ауксины:20,Гиббереллины:15,Цитокинины:20,Этилен:55,АБК:20},
   products:["ALC-BASE-001","ALC-CORR-001","ACT-BIO-001"]},
  {key:"ripening",name:"Созревание",icon:"🍊",npk:"3-5-30",ec:"1.0–1.6",ph:"5.6–6.5",temp:"18–25",rh:"45–60",co2:"400–800",light:"300–600",photo:"12ч",
   hormones:{Ауксины:15,Гиббереллины:10,Цитокинины:15,Этилен:80,АБК:50},
   products:["ALC-CORR-001","STR-ENV-001"]},
  {key:"finish",name:"Финиш / Санитария",icon:"✅",npk:"1-3-6",ec:"0.8–1.4",ph:"5.5–6.5",temp:"18–24",rh:"45–60",co2:"400–600",light:"200–400",photo:"12ч",
   hormones:{Ауксины:10,Гиббереллины:10,Цитокинины:10,Этилен:50,АБК:80},
   products:["STR-INF-001","HOCL-01","STR-ENV-001"]},
];

const HCOLORS={Ауксины:"#7BC96F",Гиббереллины:"#90CAF9",Цитокинины:"#FFD54F",Этилен:"#F48FB1",АБК:"#CE93D8"};

// ── CART ───────────────────────
const CART_KEY = 'gg_cart';
let cart = JSON.parse(localStorage.getItem(CART_KEY)||'[]');

function saveCart(){localStorage.setItem(CART_KEY,JSON.stringify(cart));}
function getCartCount(){return cart.reduce((a,x)=>a+x.qty,0);}
function getCartTotal(){return cart.reduce((a,x)=>a+x.price*x.qty,0);}

function addToCart(sku){
  const p=GG_PRODUCTS.find(x=>x.sku===sku);if(!p)return;
  const ex=cart.find(x=>x.sku===sku);
  if(ex){ex.qty++;}else{cart.push({sku:p.sku,name:p.name,price:p.price,unit:p.unit,line:p.line,qty:1});}
  saveCart();renderCart();showToast(`✓ ${p.name} добавлен в корзину`);
}
function removeFromCart(sku){cart=cart.filter(x=>x.sku!==sku);saveCart();renderCart();}
function changeQty(sku,d){const i=cart.find(x=>x.sku===sku);if(!i)return;i.qty+=d;if(i.qty<1)removeFromCart(sku);else{saveCart();renderCart();}}

function renderCart(){
  const count=getCartCount();
  document.querySelectorAll('.cart-count-badge').forEach(el=>el.textContent=count);
  const body=document.getElementById('cart-body-items');
  const foot=document.getElementById('cart-total-val');
  if(foot) foot.textContent=`€${getCartTotal().toFixed(2)}`;
  if(!body)return;
  if(cart.length===0){body.innerHTML='<div class="cart-empty-msg">🛒<br>Корзина пуста<br><small>Добавьте продукты из каталога</small></div>';return;}
  body.innerHTML=cart.map(x=>`
    <div class="cart-item">
      <div class="cart-item-info">
        <div class="cart-item-name">${x.name}</div>
        <div class="cart-item-meta">${x.sku} · ${x.line}</div>
        <div class="cart-item-qty">
          <button class="qty-btn" onclick="changeQty('${x.sku}',-1)">−</button>
          <span class="qty-val">${x.qty}</span>
          <button class="qty-btn" onclick="changeQty('${x.sku}',+1)">+</button>
        </div>
      </div>
      <div style="display:flex;flex-direction:column;align-items:flex-end;gap:6px">
        <div class="cart-item-price">€${(x.price*x.qty).toFixed(2)}</div>
        <button class="cart-del" onclick="removeFromCart('${x.sku}')">✕</button>
      </div>
    </div>`).join('');
}

function toggleCart(){
  document.getElementById('cart-drawer')?.classList.toggle('open');
  document.getElementById('cart-overlay')?.classList.toggle('open');
}
function checkout(){
  if(cart.length===0){showToast('Корзина пуста!');return;}
  showToast('📧 Запрос отправлен! Мы свяжемся с вами в ближайшее время.');
  cart=[];saveCart();renderCart();
  document.getElementById('cart-drawer')?.classList.remove('open');
  document.getElementById('cart-overlay')?.classList.remove('open');
}

// ── MODAL ──────────────────────
function openProductModal(sku){
  const p=GG_PRODUCTS.find(x=>x.sku===sku);if(!p)return;
  const color=GG_LINES.find(l=>l.id===p.line)?.color||'#7BC96F';
  const specRows=Object.entries(p.specs).map(([k,v])=>`
    <div class="spec-cell"><div class="spec-k">${k.replace(/_/g,' ')}</div><div class="spec-v">${v}</div></div>`).join('');
  const doseSection=(p.dose&&p.dose!=='—')?`
    <div class="modal-section-title mt-24 mb-12">Дозировка и применение</div>
    <div class="spec-grid">
      <div class="spec-cell"><div class="spec-k">Доза</div><div class="spec-v">${p.dose}</div></div>
      <div class="spec-cell"><div class="spec-k">Частота</div><div class="spec-v">${p.freq}</div></div>
    </div>`:'';
  document.getElementById('modal-inner').innerHTML=`
    <button class="modal-close-btn" onclick="closeModal()">✕</button>
    <div class="badge tag-${p.line.split(' ')[0]} mb-12">${p.line}</div>
    <div class="modal-sku">${p.sku}</div>
    <div class="modal-name">${p.name}</div>
    <p class="modal-desc">${p.full||p.desc}</p>
    <div class="modal-section-title">Технические характеристики</div>
    <div class="spec-grid">${specRows}</div>
    ${doseSection}
    <div class="modal-price">€${p.price}<small>/ ${p.unit}</small></div>
    <div class="modal-actions">
      <button class="btn-primary btn-sm" onclick="addToCart('${p.sku}');closeModal()">🛒 В корзину</button>
      <button class="btn-outline btn-sm" onclick="closeModal()">📋 Запросить прайс</button>
    </div>`;
  document.getElementById('product-modal').classList.add('open');
}
function closeModal(){document.getElementById('product-modal').classList.remove('open');}

// ── TOAST ──────────────────────
let toastTimer;
function showToast(msg){
  const t=document.getElementById('toast');
  if(!t)return;
  t.textContent=msg;t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>t.classList.remove('show'),2800);
}

// ── NAV ACTIVE ─────────────────
function setNavActive(){
  const page=location.pathname.split('/').pop()||'index.html';
  document.querySelectorAll('.nav-links a').forEach(a=>{
    const href=a.getAttribute('href');
    if(href&&page.includes(href.replace('.html','').replace('./','')))a.classList.add('active');
  });
}

// ── INIT ───────────────────────
document.addEventListener('DOMContentLoaded',()=>{
  renderCart();
  setNavActive();
  document.getElementById('cart-overlay')?.addEventListener('click',toggleCart);
  document.getElementById('product-modal')?.addEventListener('click',e=>{if(e.target.id==='product-modal')closeModal();});
});
