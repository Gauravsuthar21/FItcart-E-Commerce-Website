/* FitCart — API client */
const API_BASE = "";

function getToken() {
  return localStorage.getItem("fc_token");
}
function setToken(token) {
  if (token) localStorage.setItem("fc_token", token);
}
function clearToken() {
  localStorage.removeItem("fc_token");
}

async function apiFetch(path, options = {}) {
  const headers = Object.assign(
    { "Content-Type": "application/json" },
    options.headers || {}
  );
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (options.body instanceof FormData) delete headers["Content-Type"];

  const res = await fetch(API_BASE + path, { ...options, headers, credentials: "include" });
  let data = null;
  try { data = await res.json(); } catch (e) { /* no body */ }

  if (!res.ok) {
    const message = (data && (data.detail || data.message)) || `Request failed (${res.status})`;
    const err = new Error(typeof message === "string" ? message : JSON.stringify(message));
    err.status = res.status;
    throw err;
  }
  return data;
}

const Api = {
  register: (payload) => apiFetch("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) => apiFetch("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  adminLogin: (payload) => apiFetch("/api/auth/admin-login", { method: "POST", body: JSON.stringify(payload) }),
  logout: () => apiFetch("/api/auth/logout", { method: "POST" }),
  me: () => apiFetch("/api/auth/me"),
  changePassword: (payload) => apiFetch("/api/auth/change-password", { method: "POST", body: JSON.stringify(payload) }),
  forgotPassword: (payload) => apiFetch("/api/auth/forgot-password", { method: "POST", body: JSON.stringify(payload) }),

  getProfile: () => apiFetch("/api/users/profile"),
  updateProfile: (payload) => apiFetch("/api/users/profile", { method: "PUT", body: JSON.stringify(payload) }),

  listCategories: () => apiFetch("/api/categories"),
  createCategory: (payload) => apiFetch("/api/categories", { method: "POST", body: JSON.stringify(payload) }),
  updateCategory: (id, payload) => apiFetch(`/api/categories/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteCategory: (id) => apiFetch(`/api/categories/${id}`, { method: "DELETE" }),

  listProducts: (params) => apiFetch(`/api/products?${new URLSearchParams(params)}`),
  listBrands: () => apiFetch("/api/products/brands"),
  getProduct: (id) => apiFetch(`/api/products/${id}`),
  createProduct: (payload) => apiFetch("/api/products", { method: "POST", body: JSON.stringify(payload) }),
  updateProduct: (id, payload) => apiFetch(`/api/products/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteProduct: (id) => apiFetch(`/api/products/${id}`, { method: "DELETE" }),
  uploadProductImage: (id, formData, isPrimary) =>
    apiFetch(`/api/products/${id}/images?is_primary=${isPrimary ? "true" : "false"}`, { method: "POST", body: formData }),
  deleteProductImage: (productId, imageId) => apiFetch(`/api/products/${productId}/images/${imageId}`, { method: "DELETE" }),

  getCart: () => apiFetch("/api/cart"),
  addCartItem: (payload) => apiFetch("/api/cart/items", { method: "POST", body: JSON.stringify(payload) }),
  updateCartItem: (id, payload) => apiFetch(`/api/cart/items/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  removeCartItem: (id) => apiFetch(`/api/cart/items/${id}`, { method: "DELETE" }),
  clearCart: () => apiFetch("/api/cart", { method: "DELETE" }),

  getWishlist: () => apiFetch("/api/wishlist"),
  addWishlistItem: (productId) => apiFetch("/api/wishlist/items", { method: "POST", body: JSON.stringify({ product_id: productId }) }),
  removeWishlistItem: (productId) => apiFetch(`/api/wishlist/items/${productId}`, { method: "DELETE" }),
  moveWishlistToCart: (productId) => apiFetch(`/api/wishlist/items/${productId}/move-to-cart`, { method: "POST" }),

  listAddresses: () => apiFetch("/api/addresses"),
  createAddress: (payload) => apiFetch("/api/addresses", { method: "POST", body: JSON.stringify(payload) }),
  updateAddress: (id, payload) => apiFetch(`/api/addresses/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteAddress: (id) => apiFetch(`/api/addresses/${id}`, { method: "DELETE" }),

  checkout: (payload) => apiFetch("/api/orders/checkout", { method: "POST", body: JSON.stringify(payload) }),
  myOrders: () => apiFetch("/api/orders/my"),
  getOrder: (id) => apiFetch(`/api/orders/${id}`),
  cancelOrder: (id) => apiFetch(`/api/orders/${id}/cancel`, { method: "POST" }),
  adminListOrders: (params) => apiFetch(`/api/orders?${new URLSearchParams(params)}`),
  adminUpdateOrderStatus: (id, status) => apiFetch(`/api/orders/${id}/status`, { method: "PUT", body: JSON.stringify({ status }) }),

  listReviews: (productId) => apiFetch(`/api/products/${productId}/reviews`),
  addReview: (productId, payload) => apiFetch(`/api/products/${productId}/reviews`, { method: "POST", body: JSON.stringify(payload) }),
  deleteReview: (reviewId) => apiFetch(`/api/reviews/${reviewId}`, { method: "DELETE" }),
  adminListReviews: () => apiFetch("/api/admin/reviews"),

  submitContact: (payload) => apiFetch("/api/contact", { method: "POST", body: JSON.stringify(payload) }),
  adminListMessages: () => apiFetch("/api/admin/messages"),
  adminMarkMessageRead: (id) => apiFetch(`/api/admin/messages/${id}/read`, { method: "PUT" }),
  adminDeleteMessage: (id) => apiFetch(`/api/admin/messages/${id}`, { method: "DELETE" }),

  adminListUsers: () => apiFetch("/api/admin/users"),
  adminUpdateUser: (id, payload) => apiFetch(`/api/admin/users/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  adminDeleteUser: (id) => apiFetch(`/api/admin/users/${id}`, { method: "DELETE" }),

  adminOverview: () => apiFetch("/api/admin/analytics/overview"),
  adminDailySales: () => apiFetch("/api/admin/analytics/daily-sales"),
  adminMonthlySales: () => apiFetch("/api/admin/analytics/monthly-sales"),
  adminBestSelling: () => apiFetch("/api/admin/analytics/best-selling-products"),
  adminRevenue: () => apiFetch("/api/admin/analytics/revenue"),
  adminNewUsers: () => apiFetch("/api/admin/analytics/new-users"),
  adminOrdersByStatus: () => apiFetch("/api/admin/analytics/orders-by-status"),

  adminLowStock: () => apiFetch("/api/admin/inventory/low-stock"),
  adminOutOfStock: () => apiFetch("/api/admin/inventory/out-of-stock"),
};
