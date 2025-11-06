document.addEventListener("DOMContentLoaded", () => {
  const btnLogout = document.getElementById("btnLogout");

  if (btnLogout) {
    btnLogout.addEventListener("click", () => {
      localStorage.removeItem("access_token");
      localStorage.removeItem("usuario_nombre");
      localStorage.removeItem("usuario_rol");

      Swal.fire({
        icon: "info",
        title: "Sesión cerrada",
        text: "Hasta luego 👋",
        timer: 1500,
        showConfirmButton: false
      }).then(() => {
        window.location.href = "../Html/login.htm";
      });
    });
  }
});
