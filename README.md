# Tecla a Tecla

App para aprender piano por niveles: un curso de 44 lecciones con una canción al final de cada una, notas que caen o partitura, modo Práctica y Desafío, estrellas, cancionero y «Mis canciones». Funciona con tu teclado de verdad por micrófono o por USB (MIDI), y también con la pantalla o el teclado del computador.

Ábrela en: https://davidcerdabustos-blip.github.io/tecla-a-tecla/

En Android, ábrela en Chrome y toca «Instalar» para tenerla como app. Funciona sin internet.

## Cómo publicar un cambio

1. Edita `fuente/index.html`.
2. Corre `python3 fuente/build_app.py`.
3. Copia `fuente/app/index.html` y `fuente/app/sw.js` a la raíz.

La revisión «Revisar publicación» (GitHub Actions) falla si la raíz no coincide con `fuente/`. Las fuentes están en `fonts/` (licencia OFL) y el lector de PDF en `lib/pdfjs/`.
