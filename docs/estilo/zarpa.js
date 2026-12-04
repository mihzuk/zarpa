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
