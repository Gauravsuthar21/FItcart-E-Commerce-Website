/* Shared product card rendering + cart/wishlist quick actions */

function productImage(p) {
  const primary = (p.images || []).find(i => i.is_primary) || (p.images || [])[0];
  return primary ? primary.image_path : "/static/images/placeholder.svg";
}

function emptyStateHtml(title, msg, icon = "fa-box-open") {
  return `<div class="empty-state" style="grid-column:1/-1"><i class="fa-solid ${icon}"></i><h3>${escapeHtml(title)}</h3><p>${escapeHtml(msg)}</p></div>`;
}

function productCardHtml(p) {
  const outOfStock = p.stock <= 0;
  return `
  <div class="product-card">
    <div class="product-thumb">
      <button class="wish-btn" data-wish-id="${p.id}" title="Add to wishlist"><i class="fa-regular fa-heart"></i></button>
      ${outOfStock ? '<span class="stock-badge">Out of Stock</span>' : (p.stock <= 5 ? '<span class="stock-badge" style="background:rgba(255,181,71,0.9)">Low Stock</span>' : '')}
      <a href="/products/${p.id}"><img src="${productImage(p)}" alt="${escapeHtml(p.name)}" loading="lazy"></a>
    </div>
    <div class="product-info">
      <span class="product-cat">${escapeHtml(p.category || '')}</span>
      <h3 class="product-name"><a href="/products/${p.id}">${escapeHtml(p.name)}</a></h3>
      <div class="product-rating"><span class="stars"><i class="fa-solid fa-star"></i></span> ${Number(p.rating).toFixed(1)} <span>(${p.rating_count})</span></div>
      <div class="product-bottom">
        <div class="product-price">₹${Number(p.price).toLocaleString('en-IN')}</div>
        <button class="add-cart-btn" data-cart-id="${p.id}" ${outOfStock ? 'disabled' : ''} title="Add to cart">
          <i class="fa-solid fa-cart-plus"></i>
        </button>
      </div>
    </div>
  </div>`;
}

async function refreshWishState() {
  if (!getToken()) return;
  try {
    const wl = await Api.getWishlist();
    const ids = new Set(wl.items.map(i => i.product_id));
    document.querySelectorAll("[data-wish-id]").forEach(btn => {
      const id = Number(btn.dataset.wishId);
      if (ids.has(id)) {
        btn.classList.add("active");
        btn.querySelector("i").className = "fa-solid fa-heart";
      }
    });
  } catch (e) {}
}

function bindProductCardEvents() {
  document.querySelectorAll("[data-cart-id]").forEach(btn => {
    btn.onclick = async (e) => {
      e.preventDefault();
      if (!getToken()) { toast("Please login to add items to cart", "error"); setTimeout(() => window.location.href = "/login", 700); return; }
      try {
        await Api.addCartItem({ product_id: Number(btn.dataset.cartId), quantity: 1 });
        toast("Added to cart", "success");
        btn.style.transform = "scale(1.3)";
        setTimeout(() => btn.style.transform = "", 200);
        refreshBadges();
      } catch (err) { toast(err.message, "error"); }
    };
  });
  document.querySelectorAll("[data-wish-id]").forEach(btn => {
    btn.onclick = async (e) => {
      e.preventDefault();
      if (!getToken()) { toast("Please login to use wishlist", "error"); setTimeout(() => window.location.href = "/login", 700); return; }
      try {
        const id = Number(btn.dataset.wishId);
        if (btn.classList.contains("active")) {
          await Api.removeWishlistItem(id);
          btn.classList.remove("active");
          btn.querySelector("i").className = "fa-regular fa-heart";
          toast("Removed from wishlist", "info");
        } else {
          await Api.addWishlistItem(id);
          btn.classList.add("active");
          btn.querySelector("i").className = "fa-solid fa-heart";
          toast("Added to wishlist", "success");
        }
        refreshBadges();
      } catch (err) { toast(err.message, "error"); }
    };
  });
  refreshWishState();
}
