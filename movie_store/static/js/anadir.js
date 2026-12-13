function cambiar_visibilidad_formularios() {
    document.getElementById("zona_PEL").classList.toggle("oculto");
    document.getElementById("zona_DIR").classList.toggle("oculto");
}

function comprobar_director(event){
    event.preventDefault();

    nom_dir=document.getElementById("nom_dir").value
    ape_dir=document.getElementById("ape_dir").value
    anno_dir=document.getElementById("anno_dir").value
    pais_dir=document.getElementById("pais_dir").value

    if(parseInt(anno_dir.split("-")[0])<1700){//anno_dir es como 2005-03-04
        alert("Año no valido para el director")
        return
    }

    if(nom_dir && ape_dir && anno_dir && pais_dir){
        let csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value; //esto dice alain que hay que poner

        fetch("/anadir/director/",{
            method:"POST",
            headers:{
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },
            body: JSON.stringify({
                "nombre": nom_dir,
                "apellido": ape_dir,
                "anno": anno_dir,
                "pais": pais_dir
            })
            })
            .then(response => response.json())
            .then(data =>{
                if (data.ok){
                    alert("Director guardado")
                    document.getElementById("form_dir").reset();
                }
                else{
                    alert("No se ha podido añadir")
                }
            })

    }
    else{
        alert("Hay que rellenar todos los campos")
    }
}
function comprobar_pelicula(event){
    event.preventDefault()

    nom_pel=document.getElementById("nom_pel").value
    pos_pel=document.getElementById("pos_pel").value
    anno_pel=document.getElementById("anno_pel").value
    dir_pel=document.getElementById("dir_pel").value

    if(parseInt(anno_pel)<1700){
        alert("Año no valido para la película")
        return
    }
    

    if(!pos_pel.includes("https://")){
        alert("El poster de la imagen tiene que ser un enlace")//Puede haber imagenes que no empiezen por https:// pero bueno, mejor esto que nada
        return
    }

    if(nom_pel && pos_pel && anno_pel && dir_pel){
        let csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value; 

        fetch("/anadir/pelicula/",{
            method:"POST",
            headers:{
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },
            body: JSON.stringify({
                "nombre": nom_pel,
                "poster": pos_pel,
                "anno": anno_pel,
                "id_dir":dir_pel
            })
            })
            .then(response => response.json())
            .then(data =>{
                if (data.ok){
                    alert("Pelicula guardada")
                    document.getElementById("form_pel").reset();
                }
                else{
                    alert("No se ha podido añadir")
                }
            })
    }
    else{
        alert("Hay que rellenar todos los campos")
    }
}

let div_botones = document.getElementById("botonesElegir");
div_botones.addEventListener("change", cambiar_visibilidad_formularios);


document.getElementById("form_dir").addEventListener("submit",comprobar_director)
document.getElementById("form_pel").addEventListener("submit",comprobar_pelicula)
