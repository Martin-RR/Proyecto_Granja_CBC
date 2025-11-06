import { apiFetch } from "./api.js";

document.addEventListener("DOMContentLoaded", async () => {
  const form = document.getElementById("formProducto");
  const grid = document.querySelector(".stock-grid");

  await cargarCategorias();
  await cargarUnidades();
  await cargarProductos();

  // =====================================================
  // === ENVÍO DEL FORMULARIO (Agregar o Editar)
  // =====================================================
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const id = form.querySelector("#id").value; // hidden input
    const producto = {
      nombre: form.nombre.value.trim(),
      precio: parseFloat(form.precio.value),
      id_categorias: parseInt(form.id_categorias.value),
      stock: parseInt(form.stock.value),
      unidades_id: parseInt(form.unidades_id.value),
      fecha_ingreso: form.fecha_ingreso.value || null,
      fecha_vencimiento: form.fecha_vencimiento.value || null,
      imagen_url: form.imagen_url.value || null,
    };

    try {
      if (id) {
        // 🟢 Editar producto existente
        await apiFetch(`/productos/${id}`, {
          method: "PUT",
          body: JSON.stringify(producto),
        });
        Swal.fire("Actualizado", "Producto actualizado correctamente ✅", "success");
      } else {
        // 🔵 Agregar nuevo producto
        await apiFetch("/productos", {
          method: "POST",
          body: JSON.stringify(producto),
        });
        Swal.fire("Agregado", "Producto agregado correctamente ✅", "success");
      }

      form.reset();
      form.querySelector("#id").value = "";
      cargarProductos();
    } catch (err) {
      Swal.fire("Error", err.message, "error");
    }
  });

  // =====================================================
  // === CARGAR PRODUCTOS
  // =====================================================
  async function cargarProductos() {
    try {
      const productos = await apiFetch("/productos/");
      grid.innerHTML = "";

      productos.forEach((prod) => {
        const imagenSrc = prod.imagen_url
          ? `http://127.0.0.1:5000/static/img/${prod.imagen_url}`
          : `http://127.0.0.1:5000/static/img/placeholder.jpg`;

        const card = document.createElement("div");
        card.className = "product-card";
        card.innerHTML = `
          <img src="${imagenSrc}" alt="${prod.nombre}" style="width:150px;height:150px;object-fit:cover;border-radius:8px;">
          <h4>${prod.nombre}</h4>
          <p>Categoría: ${prod.categoria || "Sin categoría"}</p>
          <p>Medida: ${prod.unidad || "Sin unidad"}</p>
          <p>Precio: ${prod.precio} COP</p>
          <p>Stock: ${prod.stock}</p>
          <button class="btn-editar" data-id="${prod.id}">Editar</button>
          <button class="btn-eliminar" data-id="${prod.id}">Eliminar</button>
        `;
        grid.appendChild(card);
      });
    } catch (err) {
      Swal.fire("Error", "Error al cargar productos: " + err.message, "error");
    }
  }

  // =====================================================
  // === ELIMINAR PRODUCTO
  // =====================================================
  grid.addEventListener("click", async (e) => {
    if (e.target.classList.contains("btn-eliminar")) {
      const id = e.target.dataset.id;

      const confirm = await Swal.fire({
        title: "¿Eliminar producto?",
        text: "Esta acción no se puede deshacer.",
        icon: "warning",
        showCancelButton: true,
        confirmButtonColor: "#d33",
        cancelButtonText: "Cancelar",
        confirmButtonText: "Eliminar",
      });

      if (!confirm.isConfirmed) return;

      try {
        await apiFetch(`/productos/${id}`, { method: "DELETE" });
        Swal.fire("Eliminado", "Producto eliminado correctamente", "success");
        cargarProductos();
      } catch {
        Swal.fire("Error", "No se pudo eliminar el producto", "error");
      }
    }
  });

  // =====================================================
  // === EDITAR PRODUCTO
  // =====================================================
  grid.addEventListener("click", async (e) => {
    if (e.target.classList.contains("btn-editar")) {
      const id = e.target.dataset.id;
      try {
        const producto = await apiFetch(`/productos/${id}`);

        // ✅ Cargar los datos en el formulario
        form.querySelector("#id").value = producto.id;
        form.nombre.value = producto.nombre || "";
        form.precio.value = producto.precio || "";
        form.id_categorias.value = producto.id_categorias || "";
        form.stock.value = producto.stock || "";
        form.unidades_id.value = producto.unidades_id || "";
        form.imagen_url.value = producto.imagen_url || "";
        form.fecha_ingreso.value = producto.fecha_ingreso?.split("T")[0] || "";
        form.fecha_vencimiento.value = producto.fecha_vencimiento?.split("T")[0] || "";

        window.scrollTo({ top: 0, behavior: "smooth" });
      } catch (err) {
        Swal.fire("Error", "No se pudo obtener el producto: " + err.message, "error");
      }
    }
  });

  // =====================================================
  // === CARGAR CATEGORÍAS Y UNIDADES
  // =====================================================
  async function cargarCategorias() {
    const res = await fetch("http://localhost:5000/categorias");
    const categorias = await res.json();
    const select = document.getElementById("id_categorias");
    select.innerHTML = '<option value="">Selecciona una categoría</option>';
    categorias.forEach((c) => {
      const option = document.createElement("option");
      option.value = c.id;
      option.textContent = c.nombre;
      select.appendChild(option);
    });
  }

  async function cargarUnidades() {
    const res = await fetch("http://localhost:5000/productos/unidades");
    const unidades = await res.json();
    const select = document.getElementById("unidades_id");
    select.innerHTML = '<option value="">Selecciona una unidad</option>';
    unidades.forEach((u) => {
      const option = document.createElement("option");
      option.value = u.id;
      option.textContent = u.nombre;
      select.appendChild(option);
    });
  }

  // =====================================================
  // === CERRAR SESIÓN (Nuevo)
  // =====================================================
  const btnLogout = document.getElementById("btnLogout");
  if (btnLogout) {
    btnLogout.addEventListener("click", () => {
      localStorage.removeItem("access_token");
      Swal.fire({
        icon: "success",
        title: "Sesión cerrada",
        text: "Has cerrado sesión correctamente",
        timer: 1500,
        showConfirmButton: false,
      });
      setTimeout(() => {
        window.location.href = "inicio.htm";
      }, 1500);
    });
  }
});
