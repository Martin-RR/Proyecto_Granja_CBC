document.addEventListener("DOMContentLoaded", async () => {
  const carrito = JSON.parse(localStorage.getItem("carrito")) || [];
  const token = localStorage.getItem("access_token"); 
  const factura_id = localStorage.getItem("factura_id"); 

  const tbody = document.querySelector("table tbody");
  const totalDiv = document.querySelector(".total");
  const fechaElem = document.querySelector(".info p:nth-child(2)");
  const clienteElem = document.querySelector(".info p:nth-child(1)");

  // Mostrar fecha actual
  const fecha = new Date();
  fechaElem.innerHTML = `<strong>Fecha y hora:</strong> ${fecha.toLocaleString()}`;

  // Validar token
  if (!token) {
    Swal.fire({
      icon: "error",
      title: "Sesión no válida",
      text: "Por favor inicia sesión nuevamente."
    }).then(() => {
      window.location.href = "../Html/Login.htm";
    });
    return;
  }

  // Si no hay factura_id
  if (!factura_id) {
    tbody.innerHTML = `<tr><td colspan="4">No hay factura generada</td></tr>`;
    return;
  }

  try {
    // ✅ URL corregida (antes decía /compras/factura/)
    const response = await fetch(`http://localhost:5000/facturas/factura/${factura_id}`, {
      headers: {
        "Authorization": `Bearer ${token}`
      }
    });

    const data = await response.json();
    console.log("🧾 Factura recibida:", data);

    if (!response.ok) {
      throw new Error(data.msg || "Error al obtener la factura");
    }

    // === Mostrar cliente y fecha ===
    clienteElem.innerHTML = `<strong>Cliente:</strong> ${data.cliente || "Desconocido"}`;
    fechaElem.innerHTML = `<strong>Fecha y hora:</strong> ${data.fecha}`;

    // === Mostrar productos ===
    tbody.innerHTML = "";
    let total = 0;

    if (Array.isArray(data.productos)) {
      data.productos.forEach(item => {
        const subtotal = item.subtotal || (item.precio * item.cantidad);
        total += subtotal;

        const fila = document.createElement("tr");
        fila.innerHTML = `
          <td>${item.nombre}</td>
          <td>${item.cantidad}</td>
          <td>${item.precio} COP</td>
          <td>${subtotal.toFixed(2)} COP</td>
        `;
        tbody.appendChild(fila);
      });
    } else {
      tbody.innerHTML = `<tr><td colspan="4">No se encontraron productos en la factura.</td></tr>`;
    }

    totalDiv.innerHTML = `<h3>Total a pagar: ${total.toFixed(2)} COP</h3>`;

    Swal.fire({
      icon: "success",
      title: "Factura generada con éxito",
      text: `Factura #${factura_id}`
    });

  } catch (error) {
    console.error("❌ Error al mostrar la factura:", error);
    Swal.fire({
      icon: "error",
      title: "Error al mostrar la factura",
      text: error.message
    });
  }
});
