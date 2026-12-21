// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
// ═══════════════════════════════════════════════════════════════════════════
//   GOLDEN GREENS CROP® v3.0 — SMART E-COMMERCE
//   Modern, minimal, high-conversion product platform
// ═══════════════════════════════════════════════════════════════════════════

// PRODUCT DATA
const PRODUCTS = [
  // ACTIVILLE (BIO)
  {sku:"ACT-BIO-001",name:"Activille BIO Microactiville",line:"Activille",cat:"Биология",price:79,unit:"л",desc:"Пробиотическая биосистема для корней"},
  {sku:"ACT-BIO-002",name:"Activille BIO Starter Pack",line:"Activille",cat:"Биология",price:129,unit:"компл",desc:"Стартовый набор микробиоты"},
  // HORMOTIX
  {sku:"HRM-TX-001",name:"Hormotix Root",line:"Hormotix",cat:"Биостимуляторы",price:49,unit:"л",desc:"Гормональная формула укоренения"},
  {sku:"HRM-TX-002",name:"Hormotix Bloom",line:"Hormotix",cat:"Биостимуляторы",price:54,unit:"л",desc:"Гормональная архитектура цветения"},
  {sku:"HRM-TX-003",name:"Hormotix Grow",line:"Hormotix",cat:"Биостимуляторы",price:47,unit:"л",desc:"Вегетативная гормональная поддержка"},
  // ALCHEMIC
  {sku:"ALC-BASE-001",name:"Alchemic Base Complex",line:"Alchemic",cat:"Питание",price:24.50,unit:"кг",desc:"Базовое NPK питание"},
  {sku:"ALC-CORR-001",name:"Alchemic Weekly Corrector",line:"Alchemic",cat:"Питание",price:32,unit:"л",desc:"Недельный корректор питания"},
  {sku:"ALC-FOL-001",name:"Alchemic Foliar",line:"Alchemic",cat:"Питание",price:28,unit:"л",desc:"Листовая подкормка"},
  // STEREELL
  {sku:"STR-ENV-001",name:"Stereell Environment Shield",line:"Stereell",cat:"Санитария",price:45,unit:"л",desc:"HOCl дезинфекция среды"},
  {sku:"STR-INF-001",name:"Stereell DeepClean",line:"Stereell",cat:"Санитария",price:59,unit:"л",desc:"H₂O₂ протокол глубокой санитарии"},
  {sku:"HOCL-01",name:"HOCl Дезинфектант 5L",line:"Stereell",cat:"Санитария",price:38,unit:"л",desc:"Мягкая биоцидная дезинфекция"},
  // ASTERX
  {sku:"AST-LED-200",name:"AsterX LED 200W",line:"AsterX",cat:"Освещение",price:420,unit:"шт",desc:"Премиальный LED с регулируемым спектром"},
  {sku:"AST-LED-100",name:"AsterX LED 100W",line:"AsterX",cat:"Освещение",price:260,unit:"шт",desc:"Компактный LED для малых модулей"},
  {sku:"AST-LED-BOT",name:"AsterX Bottom Light",line:"AsterX",cat:"Освещение",price:180,unit:"шт",desc:"Нижняя досветка"},
  // BULLDOSER
  {sku:"BLD-DOS-001",name:"Bulldoser Mini",line:"Bulldoser",cat:"Автоматика",price:290,unit:"шт",desc:"Умный 4-канальный дозатор"},
  {sku:"BLD-DOS-003",name:"Bulldoser Pro",line:"Bulldoser",cat:"Автоматика",price:590,unit:"шт",desc:"8-канальный профессиональный дозатор"},
  // GVAGON
  {sku:"GVG-SEN-001",name:"GVagon Sensor Kit",line:"GVagon",cat:"Сенсоры",price:340,unit:"компл",desc:"Полный набор датчиков"},
  {sku:"GVG-EC",name:"GVagon EC Sensor",line:"GVagon",cat:"Сенсоры",price:89,unit:"шт",desc:"Высокоточный датчик EC"},
  {sku:"GVG-PH",name:"GVagon pH Sensor",line:"GVagon",cat:"Сенсоры",price:79,unit:"шт",desc:"Прецизионный датчик pH"},
  {sku:"GVG-CO2",name:"GVagon CO₂ Sensor",line:"GVagon",cat:"Сенсоры",price:120,unit:"шт",desc:"Датчик CO₂"},
  // VYDRA BUCKETS
  {sku:"VYD-BKT-01",name:"Vydra Bucket Single",line:"Vydra Buckets",cat:"Орошение",price:35,unit:"шт",desc:"Гибридный горшок с автоорошением"},
  {sku:"VYD-BKT-08",name:"Vydra Bucket Set ×8",line:"Vydra Buckets",cat:"Орошение",price:249,unit:"компл",desc:"Модульный комплект ×8"},
  // SB HOLDER
  {sku:"SBH-PLC-001",name:"SB Holder PLC Core",line:"SB Holder",cat:"Контроллер",price:890,unit:"шт",desc:"Центральный контроллер фермы"},
  {sku:"SBH-IOT-001",name:"SB Holder IoT Module",line:"SB Holder",cat:"Контроллер",price:290,unit:"шт",desc:"Модуль расширения IoT"},
  // ИНФРАСТРУКТУРА
  {sku:"RO-100",name:"РО-установка 100 л/ч",line:"Инфраструктура",cat:"Вода/Воздух",price:450,unit:"шт",desc:"Система обратного осмоса"},
  {sku:"VENT-200",name:"Вентилятор HEPA 200",line:"Инфраструктура",cat:"Вода/Воздух",price:280,unit:"шт",desc:"Вентилятор с HEPA фильтром"},
];

const STAGES = [
  {key:0,name:"Ювенильная",emoji:"🌱",npk:"3-1-2",ec:"0.5–1.0",ph:"5.5–6.2",temp:"22–26°C",rh:"65–75%"},
  {key:1,name:"Вегетация",emoji:"🌿",npk:"20-10-10",ec:"1.2–2.0",ph:"5.5–6.2",temp:"24–28°C",rh:"60–70%"},
  {key:2,name:"Поздняя вега",emoji:"🍃",npk:"12-12-12",ec:"1.4–2.2",ph:"5.5–6.0",temp:"24–27°C",rh:"55–65%"},
  {key:3,name:"Предцвет",emoji:"🌸",npk:"10-30-20",ec:"1.2–1.8",ph:"5.6–6.0",temp:"22–26°C",rh:"50–60%"},
  {key:4,name:"Цветение",emoji:"🌺",npk:"12-12-36",ec:"1.4–2.0",ph:"5.6–6.2",temp:"22–26°C",rh:"50–60%"},
  {key:5,name:"Завязь",emoji:"🍈",npk:"5-10-10",ec:"1.2–1.8",ph:"5.6–6.2",temp:"20–26°C",rh:"50–65%"},
  {key:6,name:"Налив",emoji:"🍑",npk:"6-12-36",ec:"1.4–2.2",ph:"5.5–6.2",temp:"20–26°C",rh:"50–60%"},
  {key:7,name:"Созревание",emoji:"🍊",npk:"3-5-30",ec:"1.0–1.6",ph:"5.6–6.5",temp:"18–25°C",rh:"45–60%"},
  {key:8,name:"Финиш",emoji:"✅",npk:"1-3-6",ec:"0.8–1.4",ph:"5.5–6.5",temp:"18–24°C",rh:"45–60%"},
];

// ═══════════════════════════════════════════════════════════════════════════
// APP STATE & LOGIC
// ═══════════════════════════════════════════════════════════════════════════

const app = {
  // STATE
  currentSection: 'home',
  searchQuery: '',
  selectedLine: null,
  selectedCategory: null,
  cartItems: [],

  // INITIALIZATION
  init() {
    this.loadCart();
    this.renderCatalog();
    this.renderProtocols();
    this.updateCartUI();
  },

  // NAVIGATION
  nav(section) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById(section).classList.add('active');
    document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
    event.target.classList.add('active');
    this.currentSection = section;
  },

  // ──────────────────────────────────────────────────────────────────────
  // CATALOG LOGIC
  // ──────────────────────────────────────────────────────────────────────

  renderCatalog() {
    this.renderFilters();
    this.filterCatalog();
  },

  renderFilters() {
    const lines = [...new Set(PRODUCTS.map(p => p.line))];
    const categories = [...new Set(PRODUCTS.map(p => p.cat))];

    let linesHtml = '';
    lines.forEach(line => {
      linesHtml += `<button class="filter-option" onclick="app.filterByLine('${line}')" data-line="${line}">
        ${line}
      </button>`;
    });
    document.getElementById('filter-lines').innerHTML = linesHtml;

    let catsHtml = '';
    categories.forEach(cat => {
      catsHtml += `<button class="filter-option" onclick="app.filterByCat('${cat}')" data-cat="${cat}">
        ${cat}
      </button>`;
    });
    document.getElementById('filter-categories').innerHTML = catsHtml;
  },

  filterByLine(line) {
    this.selectedLine = this.selectedLine === line ? null : line;
    this.filterCatalog();
    this.updateFilterUI();
  },

  filterByCat(cat) {
    this.selectedCategory = this.selectedCategory === cat ? null : cat;
    this.filterCatalog();
    this.updateFilterUI();
  },

  filterCatalog() {
    this.searchQuery = document.getElementById('search-input').value.toLowerCase();
    let filtered = PRODUCTS.filter(p => {
      let match = true;
      if (this.searchQuery) {
        match = p.name.toLowerCase().includes(this.searchQuery) ||
                p.desc.toLowerCase().includes(this.searchQuery);
      }
      if (this.selectedLine) match = match && p.line === this.selectedLine;
      if (this.selectedCategory) match = match && p.cat === this.selectedCategory;
      return match;
    });

    this.renderProducts(filtered);
  },

  renderProducts(products) {
    const container = document.getElementById('products-container');
    
    if (products.length === 0) {
      container.innerHTML = '<div class="no-products">Товары не найдены</div>';
      return;
    }

    let html = '<div class="products-grid">';
    products.forEach(p => {
      html += `
        <div class="product-card">
          <div class="product-line">${p.line}</div>
          <div class="product-name">${p.name}</div>
          <div class="product-desc">${p.desc}</div>
          <div class="product-footer">
            <div class="product-price">€${p.price.toFixed(0)}</div>
            <button class="btn-add-cart" onclick="app.addToCart('${p.sku}')">
              + Добавить
            </button>
          </div>
        </div>
      `;
    });
    html += '</div>';
    container.innerHTML = html;
  },

  updateFilterUI() {
    document.querySelectorAll('[data-line]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.line === this.selectedLine);
    });
    document.querySelectorAll('[data-cat]').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.cat === this.selectedCategory);
    });
  },

  resetFilters() {
    this.selectedLine = null;
    this.selectedCategory = null;
    document.getElementById('search-input').value = '';
    this.searchQuery = '';
    this.filterCatalog();
    this.updateFilterUI();
  },

  // ──────────────────────────────────────────────────────────────────────
  // PROTOCOLS LOGIC
  // ──────────────────────────────────────────────────────────────────────

  renderProtocols() {
    let html = '';
    STAGES.forEach(stage => {
      html += `
        <button class="stage-btn" onclick="app.showStageDetail(${stage.key})">
          <div class="stage-emoji">${stage.emoji}</div>
          <div class="stage-name">${stage.name}</div>
        </button>
      `;
    });
    document.getElementById('stages-container').innerHTML = html;

    // Render detail cards (hidden)
    let detailHtml = '';
    STAGES.forEach(stage => {
      detailHtml += `
        <div class="stage-detail" id="stage-${stage.key}">
          <h3>${stage.emoji} ${stage.name}</h3>
          <div class="params-grid">
            <div class="param-box">
              <div class="param-label">NPK</div>
              <div class="param-val">${stage.npk}</div>
            </div>
            <div class="param-box">
              <div class="param-label">EC (мСм/см)</div>
              <div class="param-val">${stage.ec}</div>
            </div>
            <div class="param-box">
              <div class="param-label">pH</div>
              <div class="param-val">${stage.ph}</div>
            </div>
            <div class="param-box">
              <div class="param-label">Температура</div>
              <div class="param-val">${stage.temp}</div>
            </div>
            <div class="param-box">
              <div class="param-label">Влажность</div>
              <div class="param-val">${stage.rh}</div>
            </div>
          </div>
        </div>
      `;
    });
    document.getElementById('stage-detail-container').innerHTML = detailHtml;
  },

  showStageDetail(key) {
    document.querySelectorAll('.stage-detail').forEach(d => d.classList.remove('active'));
    document.getElementById(`stage-${key}`).classList.add('active');
    document.querySelectorAll('.stage-btn').forEach(b => b.classList.remove('active'));
    event.target.closest('.stage-btn').classList.add('active');
  },

  // ──────────────────────────────────────────────────────────────────────
  // CART LOGIC
  // ──────────────────────────────────────────────────────────────────────

  addToCart(sku) {
    const product = PRODUCTS.find(p => p.sku === sku);
    if (!product) return;

    const existing = this.cartItems.find(i => i.sku === sku);
    if (existing) {
      existing.qty++;
    } else {
      this.cartItems.push({ sku, qty: 1 });
    }

    this.saveCart();
    this.updateCartUI();
    this.showToast(`✓ ${product.name} добавлен`);
  },

  removeFromCart(sku) {
    this.cartItems = this.cartItems.filter(i => i.sku !== sku);
    this.saveCart();
    this.updateCartUI();
    this.renderCartItems();
  },

  updateCartUI() {
    const count = this.cartItems.reduce((sum, i) => sum + i.qty, 0);
    document.getElementById('cart-count').textContent = count || 0;
    
    const total = this.getCartTotal();
    document.getElementById('cart-total').textContent = `€${total.toFixed(0)}`;
  },

  getCartTotal() {
    return this.cartItems.reduce((sum, item) => {
      const product = PRODUCTS.find(p => p.sku === item.sku);
      return sum + (product ? product.price * item.qty : 0);
    }, 0);
  },

  renderCartItems() {
    const container = document.getElementById('cart-items-list');
    
    if (this.cartItems.length === 0) {
      container.innerHTML = '<div class="cart-empty">🛒 Корзина пуста</div>';
      return;
    }

    let html = '';
    this.cartItems.forEach(item => {
      const product = PRODUCTS.find(p => p.sku === item.sku);
      if (!product) return;

      html += `
        <div class="cart-item">
          <div>
            <div class="cart-item-name">${product.name}</div>
            <div class="cart-item-sku">${product.sku}</div>
            <div class="cart-item-price">${item.qty} × €${product.price}</div>
          </div>
          <button class="cart-item-remove" onclick="app.removeFromCart('${product.sku}')">✕</button>
        </div>
      `;
    });
    container.innerHTML = html;
  },

  saveCart() {
    try {
      localStorage.setItem('gg_cart', JSON.stringify(this.cartItems));
    } catch (e) {}
  },

  loadCart() {
    try {
      const saved = localStorage.getItem('gg_cart');
      this.cartItems = saved ? JSON.parse(saved) : [];
    } catch (e) {
      this.cartItems = [];
    }
  },

  // CART DRAWER
  cart: {
    toggle() {
      app.renderCartItems();
      document.getElementById('cart-sidebar').classList.toggle('open');
      document.getElementById('cart-overlay').classList.toggle('open');
    },
    close() {
      document.getElementById('cart-sidebar').classList.remove('open');
      document.getElementById('cart-overlay').classList.remove('open');
    }
  },

  checkout() {
    if (this.cartItems.length === 0) {
      this.showToast('⚠ Корзина пуста');
      return;
    }
    this.showToast(`✓ Заказ на €${this.getCartTotal().toFixed(0)} отправлен! Мы свяжемся через 1 час.`);
    setTimeout(() => {
      this.cartItems = [];
      this.saveCart();
      this.updateCartUI();
      this.renderCartItems();
      this.cart.close();
    }, 1500);
  },

  // ──────────────────────────────────────────────────────────────────────
  // UI HELPERS
  // ──────────────────────────────────────────────────────────────────────

  showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = '0';
      setTimeout(() => toast.remove(), 300);
    }, 2500);
  }
};

// INIT ON PAGE LOAD
document.addEventListener('DOMContentLoaded', () => app.init());
