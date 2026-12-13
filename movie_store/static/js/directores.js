document.addEventListener("DOMContentLoaded", () => {
    const boton = document.getElementById("btn-aleatorio");

    if (boton) {
        boton.addEventListener("click", () => {
            const enlaces = document.querySelectorAll("a[href*='director']");
            if (enlaces.length > 0) {
                const indiceAleatorio = Math.floor(Math.random() * enlaces.length);
                window.location.href = enlaces[indiceAleatorio].href;
            }
        });
    }
});