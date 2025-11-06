import { apiFetch } from "./api.js";

document.addEventListener("DOMContentLoaded", () => {
  const regForm = document.getElementById("registroForm");
  const logForm = document.getElementById("loginForm");

  // ========== REGISTRO ==========
  if (regForm) {
    regForm.addEventListener("submit", async e => {
      e.preventDefault();
      try {
        await apiFetch("/usuarios/registro", {
          method: "POST",
          body: JSON.stringify({
            nombre: regForm.nombre.value,
            email: regForm.email.value,
            clave: regForm.clave.value,
          })
        });

        Swal.fire({
          icon: "success",
          title: "¡Registro exitoso!",
          text: "Serás redirigido al inicio",
          confirmButtonText: "OK"
        }).then(() => {
          window.location.href = "Inicio.htm";
        });
      } catch (err) {
        Swal.fire({
          icon: "error",
          title: "Error",
          text: err.message
        });
      }
    });
  }

  // ========== LOGIN ==========
  if (logForm) {
    logForm.addEventListener("submit", async e => {
      e.preventDefault();
      try {
        const data = await apiFetch("/usuarios/login", {
          method: "POST",
          body: JSON.stringify({
            email: logForm.email.value,
            clave: document.getElementById("log_password").value
          })
        });

        console.log("🔐 Respuesta del backend:", data);

        if (!data.access_token) {
          throw new Error("El servidor no devolvió un token válido");
        }

        // ✅ Guardar token con nombre correcto
        localStorage.setItem("access_token", data.access_token);
        localStorage.setItem("usuario_nombre", data.nombre);
        localStorage.setItem("usuario_rol", data.rol);

        console.log("✅ Token guardado:", localStorage.getItem("access_token"));

        Swal.fire({
          icon: "success",
          title: "¡Login exitoso!",
          text: "Redirigiendo...",
          timer: 1500,
          showConfirmButton: false
        }).then(() => {
          if (data.rol === "admin") {
            window.location.href = "../Html/stock.htm";
          } else {
            window.location.href = "../Html/productos.htm";
          }
        });

      } catch (err) {
        Swal.fire({
          icon: "error",
          title: "Error",
          text: err.message
        });
        console.error("❌ Error en login:", err);
      }
    });
  }
});
