
let imagenes = document.querySelectorAll("img[data-poster]");

for (let img of imagenes) {
    let prueba = new Image();

    prueba.addEventListener("load", function () {
        img.src = img.dataset.poster;
    });

    prueba.src = img.dataset.poster;
}
