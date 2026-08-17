/* FitCart — global site behavior */

function toast(message, type = "info") {
  const container = document.getElementById("toastContainer");
  if (!container) return;
  const icons = { success: "fa-circle-check", error: "fa-circle-exclamation", info: "fa-circle-info" };
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.innerHTML = `<i class="fa-solid ${icons[type] || icons.info}"></i><span>${message}</span>`;
  container.appendChild(el);
  setTimeout(() => {
    el.classList.add("out");
    setTimeout(() => el.remove(), 250);
  }, 3200);
}

function confirmModal(title, message) {
  return new Promise((resolve) => {
    let overlay = document.getElementById("globalConfirmModal");
    if (!overlay) {
      overlay = document.createElement("div");
      overlay.id = "globalConfirmModal";
      overlay.className = "modal-overlay";
      overlay.innerHTML = `
        <div class="modal-box">
          <h3 id="confirmTitle"></h3>
          <p id="confirmMessage"></p>
          <div class="modal-actions">
            <button class="btn btn-dark" id="confirmCancel">Cancel</button>
            <button class="btn btn-danger" id="confirmOk">Confirm</button>
          </div>
        </div>`;
      document.body.appendChild(overlay);
    }
    overlay.querySelector("#confirmTitle").textContent = title;
    overlay.querySelector("#confirmMessage").textContent = message;
    overlay.classList.add("open");

    const cleanup = (result) => {
      overlay.classList.remove("open");
      resolve(result);
    };
    overlay.querySelector("#confirmOk").onclick = () => cleanup(true);
    overlay.querySelector("#confirmCancel").onclick = () => cleanup(false);
    overlay.onclick = (e) => { if (e.target === overlay) cleanup(false); };
  });
}

function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str).replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
}

function starHtml(rating) {
  const full = Math.round(rating);
  let out = "";
  for (let i = 1; i <= 5; i++) out += `<i class="fa-solid fa-star" style="opacity:${i <= full ? 1 : 0.25}"></i>`;
  return out;
}

async function refreshBadges() {
  if (!getToken()) return;
  try {
    const cart = await Api.getCart();
    const cartBadge = document.getElementById("cartBadge");
    if (cartBadge) cartBadge.textContent = cart.item_count || 0;
  } catch (e) { /* not logged in / ignore */ }
  try {
    const wl = await Api.getWishlist();
    const wlBadge = document.getElementById("wishlistBadge");
    if (wlBadge) wlBadge.textContent = wl.items.length || 0;
  } catch (e) { /* ignore */ }
}

document.addEventListener("DOMContentLoaded", () => {
  // mobile nav
  const navToggle = document.getElementById("navToggle");
  const navLinks = document.getElementById("navLinks");
  if (navToggle) navToggle.addEventListener("click", () => navLinks.classList.toggle("open"));

  // user dropdown
  const userMenuBtn = document.getElementById("userMenuBtn");
  const userDropdown = document.getElementById("userDropdown");
  if (userMenuBtn) {
    userMenuBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      userDropdown.classList.toggle("open");
    });
    document.addEventListener("click", () => userDropdown.classList.remove("open"));
  }

  // logout
  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", async () => {
      try { await Api.logout(); } catch (e) {}
      clearToken();
      toast("Logged out successfully", "success");
      setTimeout(() => (window.location.href = "/"), 500);
    });
  }

  refreshBadges();

  // scroll reveal
  const revealEls = document.querySelectorAll(".reveal");
  if (revealEls.length) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });
    revealEls.forEach((el) => io.observe(el));
  }

  // navbar scroll shadow
  const navbar = document.getElementById("navbar");
  if (navbar) {
    window.addEventListener("scroll", () => {
      navbar.style.borderColor = window.scrollY > 10 ? "var(--border-strong)" : "var(--border)";
    });
  }
});
