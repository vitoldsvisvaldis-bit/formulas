// nav.js — generates shared nav, cart drawer, modal, toast
function buildSharedUI(){
  const html=`
  <!-- CART OVERLAY -->
  <div class="cart-overlay" id="cart-overlay"></div>
  <!-- CART DRAWER -->
  <div class="cart-drawer" id="cart-drawer">
    <div class="cart-head">
      <div class="cart-head-title">🛒 Корзина заказа</div>
      <button class="cart-close" onclick="toggleCart()">✕</button>
    </div>
    <div class="cart-body" id="cart-body-items"></div>
    <div class="cart-foot">
      <div class="cart-total-row">
        <span class="cart-total-label">Итого</span>
        <span class="cart-total-val" id="cart-total-val">€0.00</span>
      </div>
      <button class="btn-checkout" onclick="checkout()">Оформить заказ →</button>
    </div>
  </div>
  <!-- PRODUCT MODAL -->
  <div class="modal-overlay" id="product-modal">
    <div class="modal-box"><div class="modal-box-inner" id="modal-inner"></div></div>
  </div>
  <!-- TOAST -->
  <div id="toast"></div>`;
  document.body.insertAdjacentHTML('beforeend',html);
}
buildSharedUI();
