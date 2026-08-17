/* Admin panel guard + shared helpers */
/* Admin panel guard + shared helpers */
async function guardAdmin() {
  if (!getToken()) { window.location.href = '/admin/login'; return null; }
  try {
    const me = await Api.me();
    if (me.role !== 'admin') { toast('Admin access required', 'error'); setTimeout(() => window.location.href = '/admin/login', 800); return null; }
    return me;
  } catch (e) {
    window.location.href = '/admin/login';
    return null;
  }
}

function setActiveNav(key) {
  document.querySelectorAll('.admin-sidebar a').forEach(a => {
    a.classList.toggle('active', a.dataset.nav === key);
  });
}

function statusPillAdmin(status) {
  const cls = { Pending: 'pill-pending', Confirmed: 'pill-confirmed', Processing: 'pill-processing', Shipped: 'pill-shipped', Delivered: 'pill-delivered', Cancelled: 'pill-cancelled' }[status] || 'pill-pending';
  return `<span class="pill ${cls}">${status}</span>`;
}


function setActiveNav(key) {
  document.querySelectorAll('.admin-sidebar a').forEach(a => {
    a.classList.toggle('active', a.dataset.nav === key);
  });
}

function statusPillAdmin(status) {
  const cls = { Pending: 'pill-pending', Confirmed: 'pill-confirmed', Processing: 'pill-processing', Shipped: 'pill-shipped', Delivered: 'pill-delivered', Cancelled: 'pill-cancelled' }[status] || 'pill-pending';
  return `<span class="pill ${cls}">${status}</span>`;
}
