import { apiFetch } from "./api.js";

// 🔹 Elementos del DOM
const grid = document.querySelector(".products-grid");
const cartBtn = document.getElementById("cart-btn");
const cartPanel = document.getElementById("cart-panel");
const closeCartBtn = cartPanel.querySelector(".close-btn");
const overlay = document.getElementById("overlay");
const cartItems = document.getElementById("cart-items");
const cartTotal = document.getElementById("cart-total");
const cartEmpty = document.getElementById("cart-empty");
const vaciarBtn = document.getElementById("vaciar-carrito-btn");

// 🔹 Cargar carrito desde localStorage
let carrito = JSON.parse(localStorage.getItem("carrito")) || [];

/* ============================================================================
   1️⃣ FUNCIÓN: Cargar productos desde el backend
============================================================================ */
async function cargarProductos() {
  grid.innerHTML = "";

  try {
    const response = await fetch("http://localhost:5000/productos");
    if (!response.ok) throw new Error("Error en la respuesta del servidor");

    const productos = await response.json();
    console.log("🧩 Productos recibidos del backend:", productos);

    productos.forEach(producto => {
      const card = document.createElement("div");
      card.className = "product-card";
      card.dataset.id = producto.id;

      const imagenSrc = producto.imagen_url
        ? `http://127.0.0.1:5000/static/img/${producto.imagen_url}`
        : `http://127.0.0.1:5000/static/img/placeholder.jpg`;

      card.innerHTML = `
        <img src="${imagenSrc}" 
             alt="${producto.nombre}" 
             style="width:200px;height:200px;object-fit:cover;border-radius:8px;">
        <h3>${producto.nombre}</h3>
        <p>Precio: <span class="precio-producto">${producto.precio}</span> COP</p>
        <p>Stock: ${producto.stock}</p>
        <p>Unidad: <strong>${producto.unidad}</strong></p>
        <label for="cantidad-${producto.id}">Cantidad:</label>
        <input type="number" id="cantidad-${producto.id}" min="1" value="1" style="width:80px; margin:5px;">
        <button class="btn-carrito">Agregar al carrito</button>
      `;
      grid.appendChild(card);
    });
  } catch (error) {
    console.error("Error cargando productos:", error);
    grid.innerHTML = "<p>Error al cargar productos.</p>";
  }
}


/* ============================================================================
   2️⃣ FUNCIÓN: Actualizar carrito (mostrar y guardar)
============================================================================ */
function updateCart() {
  if (carrito.length === 0) {
    cartItems.innerHTML = "";
    cartEmpty.style.display = "block";
    cartTotal.textContent = "0";
  } else {
    cartEmpty.style.display = "none";

    cartItems.innerHTML = carrito.map((item, index) => `
      <div class="cart-item">
        <div>
          <strong>${item.nombre}</strong> (${item.cantidad} x ${item.unidad})
        </div>
        <div>
          ${(item.precio * item.cantidad).toLocaleString()} COP
          <button onclick="removeFromCart(${index})">🗑️</button>
        </div>
      </div>
    `).join("");

    const total = carrito.reduce((sum, item) => sum + item.precio * item.cantidad, 0);
    cartTotal.textContent = total.toLocaleString();
  }

  localStorage.setItem("carrito", JSON.stringify(carrito));
}

/* ============================================================================
   3️⃣ FUNCIÓN: Agregar productos al carrito
============================================================================ */
function addToCart(nombre, cantidad, unidad, precio, producto_id) {
  const existing = carrito.find(i => i.producto_id === producto_id && i.unidad === unidad);

  if (existing) {
    existing.cantidad += cantidad;
  } else {
    carrito.push({ producto_id, nombre, cantidad, unidad, precio });
  }

  updateCart();
}

/* ============================================================================
   4️⃣ FUNCIÓN: Eliminar producto del carrito
============================================================================ */
window.removeFromCart = function(index) {
  carrito.splice(index, 1);
  updateCart();
};

/* ============================================================================
   5️⃣ EVENTOS: Agregar productos al carrito
============================================================================ */
document.addEventListener("click", e => {
  if (e.target.classList.contains("btn-carrito")) {
    const card = e.target.closest(".product-card");

    const producto_id = Number(card.dataset.id);
    if (!producto_id || isNaN(producto_id)) {
      console.error("⚠️ ID de producto inválido:", producto_id);
      return;
    }

    const nombre = card.querySelector("h3").textContent;
    const precio = parseFloat(card.querySelector(".precio-producto").textContent);
    const cantidad = parseFloat(card.querySelector("input[type='number']").value);
    const unidad = card.querySelector("p strong").textContent; // ✅ unidad desde la BD

    addToCart(nombre, cantidad, unidad, precio, producto_id);

    Swal.fire({
      title: "Producto agregado",
      text: `${cantidad} ${unidad}(s) de ${nombre} añadido(s) al carrito 🛒`,
      icon: "success",
      timer: 1500,
      showConfirmButton: false
    });
  }
});

/* ============================================================================
   6️⃣ FUNCIÓN: Mostrar/Ocultar carrito
============================================================================ */
function toggleCart(open) {
  cartPanel.classList.toggle("active", open);
  overlay.classList.toggle("active", open);
}

cartBtn.addEventListener("click", () => {
  updateCart();
  toggleCart(true);
});
closeCartBtn.addEventListener("click", () => toggleCart(false));
overlay.addEventListener("click", () => toggleCart(false));

/* ============================================================================
   7️⃣ EVENTO: Cerrar sesión
============================================================================ */
document.addEventListener("DOMContentLoaded", () => {
  cargarProductos();
  updateCart();

  const btnLogout = document.getElementById("btnLogout");
  if (btnLogout) {
    btnLogout.addEventListener("click", () => {
      localStorage.removeItem("token");
      Swal.fire({
        icon: "success",
        title: "Sesión cerrada",
        text: "Has cerrado sesión correctamente",
        timer: 1500,
        showConfirmButton: false
      });
      setTimeout(() => window.location.href = "inicio.htm", 1500);
    });
  }
});

/* ============================================================================
   8️⃣ CONFIRMAR COMPRA: Enviar al backend
============================================================================ */
document.getElementById("btn-confirmar").addEventListener("click", async () => {
  const carrito = JSON.parse(localStorage.getItem("carrito")) || [];

  console.log("🧾 Carrito antes de filtrar productos:", carrito);
  
  const productosValidos = carrito
    .map(p => ({
      ...p,
      producto_id: Number(p.producto_id),
      cantidad: Number(p.cantidad)
    }))
    .filter(p => p.producto_id && !isNaN(p.producto_id) && p.cantidad > 0);

  console.log("✅ Productos válidos para enviar:", productosValidos);

  if (productosValidos.length === 0) {
    Swal.fire(
      "Carrito vacío o inválido",
      "No hay productos válidos en el carrito. Agrega productos antes de continuar.",
      "warning"
    );
    return;
  }

  const token = localStorage.getItem("access_token");
  if (!token) {
    Swal.fire("Inicia sesión", "Debes iniciar sesión para confirmar la compra", "error");
    return;
  }

  const productosHtml = productosValidos
    .map(p => `<strong>${p.nombre}</strong> (${p.cantidad} x ${p.unidad}) - ${p.precio.toLocaleString()} COP`)
    .join("<br>");

  const { isConfirmed } = await Swal.fire({
    title: "Confirmar compra",
    html: `
      <p>Los siguientes productos serán comprados:</p>
      ${productosHtml}
    `,
    icon: "info",
    showCancelButton: true,
    confirmButtonText: "Comprar",
    cancelButtonText: "Cancelar"
  });

  if (!isConfirmed) return;

  const productosEnviar = productosValidos.map(p => ({
    producto_id: p.producto_id,
    cantidad: p.cantidad
  }));

  try {
    console.log("🧩 Enviando productos al backend:", productosEnviar);

    const response = await fetch("http://localhost:5000/compras/comprar", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({ productos: productosEnviar })
    });

    const data = await response.json();

    if (response.ok) {
      Swal.fire("Compra realizada", "Tu factura fue generada con éxito", "success");
      localStorage.removeItem("carrito");
      localStorage.setItem("factura_id", data.factura_id);
      window.location.href = "factura.htm";
    } else {
      Swal.fire("Error", data.msg || "No se pudo completar la compra", "error");
    }

  } catch (error) {
    Swal.fire("Error", "Hubo un problema al conectar con el servidor", "error");
    console.error(error);
  }
});
