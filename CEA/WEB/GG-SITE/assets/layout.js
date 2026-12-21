// Shared layout components
const Layout = {
  nav(activePage='') {
    return `
<nav class="nav">
  <a href="index.html" class="nav-logo">
    <div class="dot"></div>
    Golden Greens <span>&nbsp;Crop®</span>
  </a>
  <div class="nav-links">
    <a href="index.html" ${activePage==='index'?'class="active"':''}>Главная</a>
    <a href="catalog.html" ${activePage==='catalog'?'class="active"':''}>Каталог</a>
    <a href="protocols.html" ${activePage==='protocols'?'class="active"':''}>Протоколы роста</a>
    <a href="calculator.html" ${activePage==='calculator'?'class="active"':''}>Калькулятор</a>
    <a href="dashboard.html" ${activePage==='dashboard'?'class="active"':''}>Панель фермы</a>
    <a href="about.html" ${activePage==='about'?'class="active"':''}>О компании</a>
  </div>
  <div class="nav-actions">
    <div class="cart-pill" onclick="Cart.toggle()">
      🛒 Корзина
      <div class="badge cart-count">0</div>
    </div>
  </div>
</nav>
<div class="drawer-overlay" id="drawer-overlay" onclick="Cart.close()"></div>
<div class="cart-drawer" id="cart-drawer">
  <div class="drawer-head">
    <div class="drawer-title">Корзина заказа</div>
    <button class="drawer-close" onclick="Cart.close()">×</button>
  </div>
  <div class="cart-items" id="cart-items"></div>
  <div class="cart-footer">
    <div class="cart-total-row">
      <div class="cart-total-label">Итого к оплате</div>
      <div class="cart-total-val" id="cart-total-val">€0.00</div>
    </div>
    <button class="btn btn-primary" style="width:100%" onclick="alert('Запрос отправлен! Мы свяжемся с вами в течение часа.')">Оформить заказ</button>
    <button class="btn btn-ghost" style="width:100%;margin-top:10px" onclick="Cart.close()">Продолжить покупки</button>
  </div>
</div>
<div class="toast" id="gg-toast"></div>`;
  },

  footer() {
    return `
<footer>
  <div class="footer-grid">
    <div>
      <div class="footer-brand-logo">Golden Greens <span>Crop®</span></div>
      <p class="footer-desc">Экосистема прогрессивных технологий для профессионального растениеводства. Наука, автоматизация и премиальные материалы — в каждом решении.</p>
    </div>
    <div class="footer-col">
      <h4>Продукты</h4>
      <a href="catalog.html?line=Activille">Activille BIO®</a>
      <a href="catalog.html?line=Hormotix">Hormotix®</a>
      <a href="catalog.html?line=Alchemic">Alchemic®</a>
      <a href="catalog.html?line=Stereell">Stereell Line®</a>
      <a href="catalog.html?line=AsterX">AsterX®</a>
    </div>
    <div class="footer-col">
      <h4>Оборудование</h4>
      <a href="catalog.html?line=Bulldoser">Bulldoser®</a>
      <a href="catalog.html?line=GVagon">GVagon®</a>
      <a href="catalog.html?line=Vydra+Buckets">Vydra Buckets®</a>
      <a href="catalog.html?line=SB+Holder">SB Holder®</a>
      <a href="catalog.html?cat=Вода%2FВоздух">Инфраструктура</a>
    </div>
    <div class="footer-col">
      <h4>Платформа</h4>
      <a href="protocols.html">Протоколы роста</a>
      <a href="calculator.html">Crop Calculator</a>
      <a href="dashboard.html">Панель фермы</a>
      <a href="about.html">О компании</a>
      <a href="about.html#contact">Контакты</a>
    </div>
  </div>
  <div class="footer-bottom">
    <div>© 2025–2026 Golden Greens Crop®. Все права защищены.</div>
    <div style="display:flex;gap:20px">
      <a href="#">Политика конфиденциальности</a>
      <a href="#">Условия использования</a>
    </div>
  </div>
</footer>`;
  }
};
