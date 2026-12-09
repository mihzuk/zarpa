/* El gato de la portada: sigue el cursor con los ojos (y abre las pupilas si te acercas) y, si lo
   tocas, salta y da un zarpazo al código. A la tercera se enfada, se esconde detrás de la franja y
   vuelve al rato: primero asoma las orejas, mira, y sube con un maullido. */
(function () {
  "use strict";

  //el centro de cada ojo en el dibujo (viewBox 0 0 120 66)
  var OJOS = [[46, 42], [74, 42]];
  var cursor = null;
  var pendiente = false;

  function mirar() {
    pendiente = false;
    var gato = document.querySelector(".zarpa-gato");
    if (!gato || !cursor) return;
    var caja = gato.querySelector("svg").getBoundingClientRect();
    var escala = caja.width / 120;
    gato.querySelectorAll(".zarpa-gato__pupilas ellipse").forEach(function (pupila, i) {
      var cx = OJOS[i][0], cy = OJOS[i][1];
      var dx = cursor[0] - (caja.left + cx * escala);
      var dy = cursor[1] - (caja.top + cy * escala);
      var distancia = Math.hypot(dx, dy) || 1;
      //cuanto más lejos, más se va la pupila al borde del ojo
      var cuanto = Math.min(1, distancia / 180);
      //y cuanto más cerca, más se abre: de rendija a ojo redondo de caza
      var cerca = 1 - Math.min(1, distancia / 260);
      var ancho = 1.6 + 2.2 * cerca;
      var margen = 3.4 - 1.6 * cerca;
      pupila.setAttribute("cx", (cx + (dx / distancia) * margen * cuanto).toFixed(2));
      pupila.setAttribute("cy", (cy + (dy / distancia) * 1.8 * cuanto).toFixed(2));
      pupila.setAttribute("rx", ancho.toFixed(2));
    });
  }

  document.addEventListener("pointermove", function (evento) {
    cursor = [evento.clientX, evento.clientY];
    if (!pendiente) {
      pendiente = true;
      requestAnimationFrame(mirar);
    }
  }, { passive: true });

  function reiniciar(elemento, clase) {
    elemento.classList.remove(clase);
    void elemento.offsetWidth;
    elemento.classList.add(clase);
  }

  function azar(minimo, maximo) {
    return (minimo + Math.random() * (maximo - minimo)).toFixed(2);
  }

  function zarpazo(franja, gato) {
    reiniciar(franja, "zarpa--zarpazo");
    reiniciar(gato, "zarpa-gato--enfado");
    //las tres marcas que deja en el código, cada vez en un sitio
    var marcas = document.createElement("span");
    marcas.className = "zarpa-aranazo";
    marcas.setAttribute("aria-hidden", "true");
    marcas.style.setProperty("--zarpa-aranazo-derecha", azar(4, 9) + "rem");
    marcas.style.setProperty("--zarpa-aranazo-arriba", azar(1.6, 4) + "rem");
    marcas.innerHTML = "<span></span><span></span><span></span>";
    franja.appendChild(marcas);
    setTimeout(function () { marcas.remove(); }, 2800);
  }

  function irse(franja, gato, listo) {
    gato.classList.add("zarpa-gato--fuera");
    setTimeout(function () {
      gato.classList.remove("zarpa-gato--fuera");
      reiniciar(gato, "zarpa-gato--vuelve");
      //el maullido, cuando ya ha subido del todo
      setTimeout(function () {
        reiniciar(franja.querySelector(".zarpa-maullido"), "zarpa-maullido--ve");
      }, 1250);
      setTimeout(function () {
        gato.classList.remove("zarpa-gato--vuelve");
        listo();
      }, 1550);
    }, 2400);
  }

  function preparar() {
    var franja = document.querySelector(".zarpa-portada__codigo");
    if (!franja || franja.dataset.gato) return;
    franja.dataset.gato = "1";
    var gato = franja.querySelector(".zarpa-gato");
    var toques = 0;
    var ocupado = false;

    function tocar() {
      if (ocupado) return;
      ocupado = true;
      toques += 1;
      if (toques % 3 === 0) {
        irse(franja, gato, function () { ocupado = false; });
      } else {
        zarpazo(franja, gato);
        setTimeout(function () { ocupado = false; }, 800);
      }
    }

    gato.addEventListener("click", tocar);
    gato.addEventListener("keydown", function (evento) {
      if (evento.key === "Enter" || evento.key === " ") {
        evento.preventDefault();
        tocar();
      }
    });
  }

  //con la navegación instantánea de Material, cada página nueva avisa por document$
  if (window.document$) {
    window.document$.subscribe(preparar);
  } else {
    document.addEventListener("DOMContentLoaded", preparar);
  }
})();

/* La plataforma: AltAmino o Anarchy. Un selector en la cabecera, junto al del idioma, y el menú
   lateral que solo enseña la plataforma de la página que lees (sin JavaScript se ve todo). */
(function () {
  "use strict";

  var ETIQUETA = { es: "Plataforma", en: "Platform" };

  //la raíz de la web en esta lengua (/zarpa/ o /zarpa/en/), según el base que da Material
  function raiz() {
    var base = ".";
    var config = document.getElementById("__config");
    try {
      base = JSON.parse(config.textContent).base || ".";
    } catch (error) {
      base = ".";
    }
    return new URL(base.replace(/\/?$/, "/"), location.href);
  }

  //las páginas de Anarchy: anarchy/ y referencia/anarchy/
  function esAnarchy() {
    return /\/anarchy\/(index\.html)?$/.test(location.pathname);
  }

  function selector(anarchy) {
    var cabecera = document.querySelector(".md-header__inner");
    if (!cabecera) return;
    var viejo = cabecera.querySelector(".zarpa-plataforma");
    if (viejo) viejo.remove();
    var lengua = document.documentElement.lang === "en" ? "en" : "es";
    var inicio = raiz();
    var opciones = [["AltAmino", inicio.href, !anarchy], ["Anarchy", new URL("anarchy/", inicio).href, anarchy]];
    var caja = document.createElement("div");
    caja.className = "md-header__option zarpa-plataforma";
    var html = '<div class="md-select"><button class="md-header__button zarpa-plataforma__boton" aria-label="' +
      ETIQUETA[lengua] + '">' + (anarchy ? "Anarchy" : "AltAmino") + '</button>' +
      '<div class="md-select__inner"><ul class="md-select__list">';
    opciones.forEach(function (opcion) {
      html += '<li class="md-select__item"><a class="md-select__link" href="' + opcion[1] + '"' +
        (opcion[2] ? ' aria-current="page"' : "") + ">" + opcion[0] + "</a></li>";
    });
    caja.innerHTML = html + "</ul></div></div>";
    //delante del selector de idioma (o del enlace a GitHub, si no lo hay)
    var idioma = cabecera.querySelector(".md-header__option .md-select");
    var antes = idioma ? idioma.parentNode : cabecera.querySelector(".md-header__source");
    cabecera.insertBefore(caja, antes);
  }

  function menu(anarchy) {
    var lista = document.querySelector(".md-nav--primary > .md-nav__list");
    if (!lista) return;
    Array.prototype.forEach.call(lista.children, function (seccion) {
      var deAnarchy = !!seccion.querySelector('a[href$="anarchy/"]');
      //style y no hidden: el CSS de Material le gana al atributo hidden
      seccion.style.display = deAnarchy !== anarchy ? "none" : "";
    });
  }

  function preparar() {
    var anarchy = esAnarchy();
    selector(anarchy);
    menu(anarchy);
  }

  if (window.document$) {
    window.document$.subscribe(preparar);
  } else {
    document.addEventListener("DOMContentLoaded", preparar);
  }
})();
