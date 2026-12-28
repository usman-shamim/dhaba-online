// Dhaba Express Online: the web page. READY: you do not need to change this file.
// It only talks to YOUR API with fetch(). Read it to see how a frontend uses an API.

const $ = (id) => document.getElementById(id);
let token = sessionStorage.getItem("token");
let me = null;
let menu = [];
const cart = new Map(); // dish_id -> quantity
const watching = new Set();

// ---------- Talking to the API ----------

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.json !== undefined) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(options.json);
  }
  const response = await fetch(path, { ...options, headers });
  const data = response.headers.get("content-type")?.includes("json") ? await response.json() : null;
  if (!response.ok) throw new Error(errorText(response.status, data));
  return data;
}

function errorText(status, data) {
  if (status === 401 && token) { logout(); return "Please log in again"; }
  const detail = data?.detail;
  if (Array.isArray(detail)) {   // 422 from Pydantic: a list of problems
    return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join(" · ");
  }
  return detail || `Error ${status}`;
}

function say(text, kind = "ok") {
  $("message").textContent = text;
  $("message").className = kind;
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  for (const child of children) node.append(child);  // text stays text: no HTML injection
  return node;
}

// ---------- Log in, register, log out ----------

async function login(username, password) {
  const form = new URLSearchParams({ username, password });  // OAuth2 wants form data
  const data = await api("/auth/token", { method: "POST", body: form });
  token = data.access_token;
  sessionStorage.setItem("token", token);
  await start();
}

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const f = event.target;
  try { await login(f.username.value, f.password.value); say("Welcome back!"); }
  catch (error) { say(error.message, "error"); }
});

$("register-btn").addEventListener("click", async () => {
  const f = $("login-form");
  try {
    await api("/auth/register", { method: "POST", json: { username: f.username.value, password: f.password.value } });
    await login(f.username.value, f.password.value);
    say("Account created. Welcome!");
  } catch (error) { say(error.message, "error"); }
});

function logout() {
  token = null; me = null;
  sessionStorage.removeItem("token");
  show();
}

// ---------- Screens ----------

function show() {
  $("login-box").hidden = !!me;
  $("shop").hidden = !me || me.role !== "customer";
  $("staff").hidden = !me || me.role !== "staff";
  $("who").replaceChildren();
  if (me) {
    $("who").append(el("span", {}, `${me.username} (${me.role})`), el("button", { onclick: logout }, "Log out"));
  }
}

async function start() {
  me = await api("/auth/me");
  show();
  if (me.role === "staff") { await loadReport(); }
  else { await loadMenu(); await loadOrders(); }
}

// ---------- Customer: menu, cart, orders ----------

async function loadMenu() {
  menu = await api("/menu");
  $("menu").replaceChildren(...menu.map((dish) => el("div", { class: "dish" },
    el("span", { class: "name" }, dish.name),
    el("span", {}, `Rs ${dish.price} `, dish.spicy ? el("span", { class: "tag spicy" }, "spicy") : ""),
    el("button", { class: "small", onclick: () => addToCart(dish.id) }, "Add"),
  )));
  drawCart();
}

function addToCart(dishId) {
  cart.set(dishId, Math.min((cart.get(dishId) || 0) + 1, 20));
  drawCart();
}

function drawCart() {
  let total = 0;
  const rows = [];
  for (const [dishId, quantity] of cart) {
    const dish = menu.find((d) => d.id === dishId);
    if (!dish) continue;
    total += dish.price * quantity;
    rows.push(el("li", {},
      el("span", {}, `${quantity} x ${dish.name}`),
      el("button", { class: "small ghost", onclick: () => { cart.delete(dishId); drawCart(); } }, "Remove"),
    ));
  }
  $("cart").replaceChildren(...(rows.length ? rows : [el("li", {}, "Nothing yet. Add dishes from the menu.")]));
  $("cart-total").textContent = total;  // only a preview: the API calculates the real total
}

$("order-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const items = [...cart].map(([dish_id, quantity]) => ({ dish_id, quantity }));
  const note = event.target.note.value.trim();
  try {
    const order = await api("/orders", {
      method: "POST",
      json: { items, address: event.target.address.value, note: note || null },
    });
    cart.clear(); drawCart();
    say(`Order ${order.id} placed: Rs ${order.total}. Watch it below.`);
    await loadOrders();
    watch(order.id);
  } catch (error) { say(error.message, "error"); }
});

async function loadOrders() {
  const orders = await api("/orders?limit=10");
  $("orders").replaceChildren(...orders.map(drawOrder));
  orders.filter((o) => !["delivered", "failed", "cancelled"].includes(o.status)).forEach((o) => watch(o.id));
}

function drawOrder(order) {
  const items = order.items.map((i) => `${i.quantity} x ${i.dish_name}`).join(", ");
  const cancel = el("button", { class: "small ghost", onclick: () => cancelOrder(order.id) }, "Cancel");
  cancel.hidden = order.status !== "placed";
  return el("li", { id: `order-${order.id}` },
    el("div", { class: "row between" },
      el("b", {}, `Order ${order.id} · Rs ${order.total}`),
      el("span", { class: `status ${order.status}` }, order.status)),
    el("div", {}, items),
    el("div", { class: "hint minutes" }, order.delivery_minutes ? `Delivery in about ${order.delivery_minutes} minutes` : ""),
    cancel,
  );
}

$("refresh-btn").addEventListener("click", () => loadOrders().catch((e) => say(e.message, "error")));

async function cancelOrder(orderId) {
  try { await api(`/orders/${orderId}/cancel`, { method: "POST" }); say(`Order ${orderId} cancelled`); await loadOrders(); }
  catch (error) { say(error.message, "error"); }
}

// ---------- Live status with Server-Sent Events ----------
// The browser's EventSource cannot send our token, so we read the stream with fetch().

async function watch(orderId) {
  if (watching.has(orderId)) return;
  watching.add(orderId);
  try {
    const response = await fetch(`/orders/${orderId}/events`, { headers: { Authorization: `Bearer ${token}` } });
    if (!response.ok) return;
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value.replaceAll("\r", "");
      const messages = buffer.split("\n\n");
      buffer = messages.pop();          // the last part may be unfinished
      for (const message of messages) {
        const data = message.split("\n").filter((l) => l.startsWith("data:")).map((l) => l.slice(5).trim()).join("\n");
        if (data) showStatus(JSON.parse(data));
      }
    }
  } finally { watching.delete(orderId); }
}

function showStatus(event) {
  const row = $(`order-${event.order_id}`);
  if (!row) return;
  const badge = row.querySelector(".status");
  badge.textContent = event.status;
  badge.className = `status ${event.status}`;
  row.querySelector("button").hidden = event.status !== "placed";
  if (event.delivery_minutes) row.querySelector(".minutes").textContent = `Delivery in about ${event.delivery_minutes} minutes`;
}

// ---------- Staff: kitchen and report ----------

$("cook-btn").addEventListener("click", async () => {
  try {
    const result = await api("/kitchen/cook", { method: "POST" });
    $("cook-result").textContent = `${result.waiting} ${result.waiting === 1 ? "order" : "orders"} went to the kitchen`;
    setTimeout(loadReport, 1500);
  } catch (error) { say(error.message, "error"); }
});

$("report-btn").addEventListener("click", () => loadReport().catch((e) => say(e.message, "error")));

async function loadReport() {
  const r = await api("/reports/sales");
  const statuses = Object.entries(r.by_status).map(([s, n]) => `${s}: ${n}`).join(", ") || "none";
  $("report").replaceChildren(el("div", { class: "report" },
    el("div", {}, "Orders", el("b", {}, String(r.orders))),
    el("div", {}, "Revenue", el("b", {}, `Rs ${r.revenue}`)),
    el("div", {}, "Best seller", el("b", {}, r.best_seller || "none")),
  ), el("p", { class: "hint" }, `By status: ${statuses}`));
}

// ---------- Start ----------
if (token) start().catch(() => logout()); else show();
