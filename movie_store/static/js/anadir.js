function cambiar_visibilidad_formularios() {
    document.getElementById("zona_PEL").classList.toggle("oculto");
    document.getElementById("zona_DIR").classList.toggle("oculto");
}

let div_botones = document.getElementById("botonesElegir");
div_botones.addEventListener("change", cambiar_visibilidad_formularios);