const carritoData = document.getElementById("carrito-data");
const botonCompra = document.getElementById("proceder-compra");

if (carritoData && botonCompra) {
    const carrito = JSON.parse(carritoData.textContent);
    const titulos = carrito.map(function (pelicula) {
        return pelicula.title;
    });
    const total = carrito.reduce(function (suma, pelicula) {
        return suma + pelicula.precio;
    }, 0);
    const totalTexto = total.toFixed(2).replace(".", ",") + " €";
    const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;

    botonCompra.addEventListener("click", async function () {
        if (!confirm("¿Seguro que quieres comprar?")) {
            return;
        }
        try {
            await fetch(botonCompra.dataset.urlComprar, {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrfToken
                }
            });
        } finally {
            alert("Articulos comprados: " + titulos.join(", ") + "\nTotal: " + totalTexto);
            window.location.href = botonCompra.dataset.urlHome;
        }
    });
}
