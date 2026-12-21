// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
// ═════════════════════════════════════════════════════════════════════
// GOLDEN GREENS SHOP v3.0
// Clean modular architecture: Data → State → UI Rendering
// ═════════════════════════════════════════════════════════════════════

/**
 * DATA LAYER
 * Immutable product and stage data
 */
const DATA = {
  products: [
    {sku:"ACT-BIO-001",name:"Activille BIO Microactiville",line:"Activille",price:79,unit:"л",desc:"Живая пробиотическая биосистема для корней.",stageKeys:[0,1,2]},
    {sku:"ACT-BIO-002",name:"Activille BIO Starter Pack",line:"Activille",price:129,unit:"компл",desc:"Стартовый набор микробиоты для быстрого запуска ризосферы.",stageKeys:[0]},
    {sku:"HRM-TX-001",name:"Hormotix Root",line:"Hormotix",price:49,unit:"л",desc:"Гормональная формула укоренения.",stageKeys:[0,1]},
    {sku:"HRM-TX-002",name:"Hormotix Bloom",line:"Hormotix",price:54,unit:"л",desc:"Гормональная архитектура цветения.",stageKeys:[3,4]},
    {sku:"HRM-TX-003",name:"Hormotix Grow",line:"Hormotix",price:47,unit:"л",desc:"Вегетативная гормональная поддержка.",stageKeys:[1,2]},
    {sku:"ALC-BASE-001",name:"Alchemic Base Complex",line:"Alchemic",price:24.50,unit:"кг",desc:"Базовое NPK питание.",stageKeys:[1,2,3,4,5,6]},
    {sku:"ALC-CORR-001",name:"Alchemic Weekly Corrector",line:"Alchemic",price:32,unit:"л",desc:"Недельный корректор питания.",stageKeys:[0,1,2,3,4,5,6,7]},
    {sku:"ALC-FOL-001",name:"Alchemic Foliar",line:"Alchemic",price:28,unit:"л",desc:"Листовая подкормка.",stageKeys:[1,2,3,4,5]},
    {sku:"STR-ENV-001",name:"Stereell Environment Shield",line:"Stereell",price:45,unit:"л",desc:"Защита среды. HOCl дезинфекция.",stageKeys:[0,7,8]},
    {sku:"STR-INF-001",name:"Stereell DeepClean",line:"Stereell",price:59,unit:"л",desc:"H₂O₂ протокол. Глубокая санитария.",stageKeys:[8]},
    {sku:"HOCL-01",name:"HOCl Дезинфектант 5L",line:"Stereell",price:38,unit:"л",desc:"Мягкая биоцидная дезинфекция.",stageKeys:[0]},
    {sku:"AST-LED-200",name:"AsterX LED 200W",line:"AsterX",price:420,unit:"шт",desc:"Премиальный LED с регулируемым спектром.",stageKeys:[0,1,2,3,4,5,6,7]},
    {sku:"AST-LED-100",name:"AsterX LED 100W",line:"AsterX",price:260,unit:"шт",desc:"Компактный LED для малых модулей.",stageKeys:[0,1]},
    {sku:"AST-LED-BOT",name:"AsterX Bottom Light",line:"AsterX",price:180,unit:"шт",desc:"Нижняя досветка.",stageKeys:[0,1,2,3,4,5,6]},
    {sku:"BLD-DOS-001",name:"Bulldoser Mini",line:"Bulldoser",price:290,unit:"шт",desc:"Умный 4-канальный дозатор.",stageKeys:[]},
    {sku:"BLD-DOS-003",name:"Bulldoser Pro",line:"Bulldoser",price:590,unit:"шт",desc:"8-канальный профессиональный дозатор.",stageKeys:[]},
    {sku:"GVG-SEN-001",name:"GVagon Sensor Kit",line:"GVagon",price:340,unit:"компл",desc:"Полный набор датчиков.",stageKeys:[]},
    {sku:"GVG-EC",name:"GVagon EC Sensor",line:"GVagon",price:89,unit:"шт",desc:"Высокоточный датчик EC.",stageKeys:[]},
    {sku:"GVG-PH",name:"GVagon pH Sensor",line:"GVagon",price:79,unit:"шт",desc:"Прецизионный датчик pH.",stageKeys:[]},
    {sku:"GVG-CO2",name:"GVagon CO₂ Sensor",line:"GVagon",price:120,unit:"шт",desc:"Датчик CO₂.",stageKeys:[]},
    {sku:"VYD-BKT-01",name:"Vydra Bucket Single",line:"Vydra Buckets",price:35,unit:"шт",desc:"Гибридный горшок с автоорошением.",stageKeys:[]},
    {sku:"VYD-BKT-08",name:"Vydra Bucket Set ×8",line:"Vydra Buckets",price:249,unit:"компл",desc:"Модульный комплект ×8.",stageKeys:[]},
    {sku:"SBH-PLC-001",name:"SB Holder PLC Core",line:"SB Holder",price:890,unit:"шт",desc:"Центральный контроллер фермы.",stageKeys:[]},
    {sku:"SBH-IOT-001",name:"SB Holder IoT Module",line:"SB Holder",price:290,unit:"шт",desc:"Модуль расширения IoT.",stageKeys:[]},
    {sku:"RO-100",name:"РО-установка 100 л/ч",line:"Инфраструктура",price:450,unit:"шт",desc:"Система обратного осмоса.",stageKeys:[]},
    {sku:"VENT-200",name:"Вентилятор HEPA 200",line:"Инфраструктура",price:280,unit:"шт",desc:"Вентилятор с HEPA фильтром.",stageKeys:[]},
  ],

  stages: [
    {key:0,name:"Ювенильная",emoji:"🌱",npk:"3-1-2",ec:"0.5–1.0",ph:"5.5–6.2",temp:"22–26",rh:"65–75"},
    {key:1,name:"Вегетация",emoji:"🌿",npk:"20-10-10",ec:"1.2–2.0",ph:"5.5–6.2",temp:"24–28",rh:"60–70"},
    {key:2,name:"Поздняя вега",emoji:"🍃",npk:"12-12-12",ec:"1.4–2.2",ph:"5.5–6.0",temp:"24–27",rh:"55–65"},
    {key:3,name:"Предцвет",emoji:"🌸",npk:"10-30-20",ec:"1.2–1.8",ph:"5.6–6.0",temp:"22–26",rh:"50–60"},
    {key:4,name:"Цветение",emoji:"🌺",npk:"12-12-36",ec:"1.4–2.0",ph:"5.6–6.2",temp:"22–26",rh:"50–60"},
    {key:5,name:"Завязь",emoji:"🍈",npk:"5-10-10",ec:"1.2–1.8",ph:"5.6–6.2",temp:"20–26",rh:"50–65"},
    {key:6,name:"Налив",emoji:"🍑",npk:"6-12-36",ec:"1.4–2.2",ph:"5.5–6.2",temp:"20–26",rh:"50–60"},
    {key:7,name:"Созревание",emoji:"🍊",npk:"3-5-30",ec:"1.0–1.6",ph:"5.6–6.5",temp:"18–25",rh:"45–60"},
    {key:8,name:"Финиш",emoji:"✅",npk:"1-3-6",ec:"0.8–1.4",ph:"5.5–6.5",temp:"18–24",rh:"45–60"},
  ]
};

/**
 * STATE MANAGEMENT
 * Single source of truth for app state
 */
const STATE = {
  cart: [],
  filteredProducts: [],
  searchTerm: '',
  sortBy: 'name',
  activeFilter: 'all',

  init() {
    this.loadCart();
    this.filteredProducts = [...DATA.products];
  },

  loadCart() {
    try {
      const stored = localStorage.getItem('gg_shop_cart');
      this.cart = stored ? JSON.parse(stored) : [];
    } catch (err) {
      console.error('Cart load error:', err);
      this.cart = [];
    }
  },

  saveCart() {
    try {
      localStorage.setItem('gg_shop_cart', JSON.stringify(this.cart));
    } catch (err) {
      console.error('Cart save error:', err);
    }
  },

  addToCart(sku) {
    const product = DATA.products.find(p => p.sku === sku);
    if (!product) return false;

    const existing = this.cart.find(item => item.sku === sku);
    if (existing) {
      existing.qty++;
    } else {
      this.cart.push({ sku, qty: 1 });
    }

    this.saveCart();
    return true;
  },

  removeFromCart(sku) {
    this.cart = this.cart.filter(item => item.sku !== sku);
    this.saveCart();
  },

  updateQty(sku, qty) {
    const item = this.cart.find(i => i.sku === sku);
    if (item) {
      if (qty <= 0) {
        this.removeFromCart(sku);
      } else {
        item.qty = Math.max(1, Math.min(99, qty));
        this.saveCart();
      }
    }
  },

  getCartCount() {
    return this.cart.reduce((sum, item) => sum + item.qty, 0);
  },

  getCartTotal() {
    return this.cart.reduce((sum, item) => {
      const product = DATA.products.find(p => p.sku === item.sku);
      return sum + (product ? product.price * item.qty : 0);
    }, 0);
  },

  getProduct(sku) {
    return DATA.products.find(p => p.sku === sku);
  },

  applyFilters() {
    let results = DATA.products;

    // Search filter
    if (this.searchTerm.trim()) {
      const term = this.searchTerm.toLowerCase();
      results = results.filter(p => 
        p.name.toLowerCase().includes(term) ||
        p.desc.toLowerCase().includes(term) ||
        p.line.toLowerCase().includes(term)
      );
    }

    // Line filter
    if (this.activeFilter !== 'all') {
      results = results.filter(p => p.line === this.activeFilter);
    }

    // Sort
    if (this.sortBy === 'price-asc') {
      results.sort((a, b) => a.price - b.price);
    } else if (this.sortBy === 'price-desc') {
      results.sort((a, b) => b.price - a.price);
    } else {
      results.sort((a, b) => a.name.localeCompare(b.name));
    }

    this.filteredProducts = results;
  }
};

/**
 * UI RENDERING
 * Pure functions that render to DOM
 */
const UI = {
  renderProducts() {
    const grid = document.getElementById('productsGrid');
    const empty = document.getElementById('emptyState');

    if (!STATE.filteredProducts.length) {
      grid.innerHTML = '';
      empty.style.display = 'block';
      return;
    }

    empty.style.display = 'none';
    grid.innerHTML = STATE.filteredProducts.map(product => `
      <div class="card product-card">
        <span class="product-card-badge">${product.line}</span>
        <h4 class="product-card-title">${product.name}</h4>
        <p class="product-card-desc">${product.desc}</p>
        <div style="flex: 1;"></div>
        <div style="display: flex; align-items: center; justify-content: space-between; gap: var(--spacing-md); border-top: 1px solid var(--border-default); padding-top: var(--spacing-md); margin-top: var(--spacing-md);">
          <div>
            <div class="product-card-price">${product.price} ₽</div>
            <small>${product.unit}</small>
          </div>
          <button class="btn-primary btn-small" onclick="Shop.addToCart('${product.sku}')">
            + Добавить
          </button>
        </div>
      </div>
    `).join('');
  },

  renderStages() {
    const grid = document.getElementById('stagesGrid');
    grid.innerHTML = DATA.stages.map(stage => `
      <div class="card" style="padding: var(--spacing-lg);">
        <h4 style="margin: 0; display: flex; align-items: center; gap: var(--spacing-sm);">
          <span style="font-size: 24px;">${stage.emoji}</span>
          ${stage.name}
        </h4>
        <div style="margin-top: var(--spacing-md); display: grid; grid-template-columns: 1fr 1fr; gap: var(--spacing-md); font-size: var(--text-small);">
          <div>
            <strong>NPK:</strong> ${stage.npk}<br>
            <strong>EC:</strong> ${stage.ec}<br>
            <strong>pH:</strong> ${stage.ph}
          </div>
          <div>
            <strong>Temp:</strong> ${stage.temp}°C<br>
            <strong>RH:</strong> ${stage.rh}%
          </div>
        </div>
      </div>
    `).join('');
  },

  renderFilterPills() {
    const container = document.getElementById('filterPills');
    const lines = ['all', ...new Set(DATA.products.map(p => p.line))];
    
    container.innerHTML = lines.map(line => {
      const label = line === 'all' ? 'Все' : line;
      const active = STATE.activeFilter === line ? 'active' : '';
      return `
        <button class="pill ${active}" onclick="Shop.setFilter('${line}')" data-line="${line}">
          ${label}
        </button>
      `;
    }).join('');
  },

  updateCartBadge() {
    const badge = document.getElementById('cartCount');
    const count = STATE.getCartCount();
    
    if (count > 0) {
      badge.textContent = count;
      badge.style.display = 'block';
    } else {
      badge.style.display = 'none';
    }
  },

  renderCart() {
    const container = document.getElementById('cartItemsList');

    if (!STATE.cart.length) {
      container.innerHTML = `
        <div class="cart-empty">
          <p>🛒 Корзина пуста</p>
        </div>
      `;
      return;
    }

    container.innerHTML = STATE.cart.map(item => {
      const product = STATE.getProduct(item.sku);
      if (!product) return '';

      const total = product.price * item.qty;
      return `
        <div class="cart-item">
          <div class="cart-item-info">
            <div class="cart-item-name">${product.name}</div>
            <div class="cart-item-price">${total.toFixed(2)} ₽</div>
            <div class="cart-item-qty">
              <button class="qty-btn" onclick="Shop.updateQty('${item.sku}', ${item.qty - 1})">−</button>
              <input class="qty-input" type="number" value="${item.qty}" onchange="Shop.updateQty('${item.sku}', parseInt(this.value))" min="1" max="99">
              <button class="qty-btn" onclick="Shop.updateQty('${item.sku}', ${item.qty + 1})">+</button>
            </div>
          </div>
          <button class="cart-item-remove" onclick="Shop.removeFromCart('${item.sku}')">✕</button>
        </div>
      `;
    }).join('');

    // Update total
    const total = STATE.getCartTotal();
    document.getElementById('cartTotalValue').textContent = `${total.toFixed(2)} ₽`;
  }
};

/**
 * SHOP CONTROLLER
 * Orchestrates state changes and UI updates
 */
const Shop = {
  init() {
    STATE.init();
    UI.renderProducts();
    UI.renderStages();
    UI.renderFilterPills();
    UI.updateCartBadge();
    this.setupEventListeners();
  },

  setupEventListeners() {
    // Search
    document.getElementById('searchInput').addEventListener('input', (e) => {
      STATE.searchTerm = e.target.value;
      STATE.applyFilters();
      UI.renderProducts();
    });

    // Sort
    document.getElementById('sortSelect').addEventListener('change', (e) => {
      STATE.sortBy = e.target.value;
      STATE.applyFilters();
      UI.renderProducts();
    });

    // Cart toggle
    document.getElementById('cartToggle').addEventListener('click', () => {
      this.openCart();
    });

    document.getElementById('cartClose').addEventListener('click', () => {
      this.closeCart();
    });

    document.getElementById('continueShopping').addEventListener('click', () => {
      this.closeCart();
    });

    document.getElementById('overlay').addEventListener('click', () => {
      this.closeCart();
    });

    document.getElementById('checkoutBtn').addEventListener('click', () => {
      if (STATE.cart.length) {
        alert('Заказ готов к оформлению!\n\nИтого: ' + STATE.getCartTotal().toFixed(2) + ' ₽');
        // TODO: Интеграция с системой оплаты
      }
    });
  },

  addToCart(sku) {
    if (STATE.addToCart(sku)) {
      const product = STATE.getProduct(sku);
      this.showToast(`✓ ${product.name} добавлен в корзину`);
      UI.updateCartBadge();
      UI.renderCart();
    }
  },

  removeFromCart(sku) {
    STATE.removeFromCart(sku);
    UI.updateCartBadge();
    UI.renderCart();
  },

  updateQty(sku, qty) {
    STATE.updateQty(sku, qty);
    UI.updateCartBadge();
    UI.renderCart();
  },

  setFilter(line) {
    STATE.activeFilter = line;
    STATE.applyFilters();
    UI.renderProducts();
    UI.renderFilterPills();
  },

  openCart() {
    document.getElementById('cartDrawer').classList.add('open');
    document.getElementById('overlay').classList.add('active');
    UI.renderCart();
  },

  closeCart() {
    document.getElementById('cartDrawer').classList.remove('open');
    document.getElementById('overlay').classList.remove('active');
  },

  showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'toast success';
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
      toast.remove();
    }, 2000);
  }
};

// ═════════════════════════════════════════════════════════════════════
// INITIALIZATION
// ═════════════════════════════════════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
  Shop.init();
});
