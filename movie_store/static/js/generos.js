const checkboxes = document.querySelectorAll('.opciones-generos input[type="checkbox"]');
const formulario = document.querySelector('.filtro-generos');

checkboxes.forEach(function (checkbox) {
    checkbox.addEventListener('change', function () {
        formulario.submit();
    });
});