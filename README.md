# Pustaka · He venido a hablar de mi libro

Motor editorial para generar una web estática multilingüe y ediciones PDF y EPUB 3 a partir de Markdown. El libro conserva el manuscrito, sus metadatos y su identidad visual.

Extraído de [¿Nirvana? ¡Aguántame el cubata!](https://github.com/Sergi-Lopez-Ruiz/Nirvana-aguantame-el-cubata/tree/4dbad786d759349d996a107cd872a725f69c7e8d), de Sergio López Ruiz. Se conserva la [licencia del proyecto de origen](LICENSE.md).

## Generación local

Coloca los repositorios del libro y de Pustaka en directorios hermanos. Ejecuta los comandos desde la raíz del libro. Necesitas Python 3.12, Pandoc, XeLaTeX, las fuentes DejaVu y las dependencias de requirements.txt.

```sh
python -m pip install -r ../Pustaka/requirements.txt
python ../Pustaka
```

Las ediciones quedan en `dist/` y la web en `_site/`. La compilación local no publica ni crea conversaciones. Consulta `python ../Pustaka --help` para ejecutar una sola fase.

## Contrato del libro

- `book.json` contiene título, idiomas, URL del repositorio, licencia, prefijo de descargas, grupos de capítulos y presentación por idioma. `seo.json` contiene autor, URL pública, títulos traducidos y descripciones. Usa como referencia [la configuración de Nirvana](https://github.com/Sergi-Lopez-Ruiz/Nirvana-aguantame-el-cubata/blob/main/book.json).
- En `docs/<idioma>/`, el prefijo identifica traducciones y enlaces permanentes. Usa `0-` para agradecimientos, `00-` para el prólogo, dos cifras para capítulos, 90–98 para apéndices y 99 para bibliografía. El título sale del primer encabezado. La edición parcial se calcula respecto al idioma principal.
- Cada terna de `chapter_groups` declara sección, inicio y fin incluidos. Las secciones 1–5 toman los títulos de `presentation.<idioma>.parts`. Las secciones −1, 0, 6 y 7 corresponden a agradecimientos, prólogo, apéndices y bibliografía. La interfaz incluye español, alemán e inglés.
- `logo.png` y `LICENSE.md` pertenecen al libro. Las ilustraciones se colocan en `docs/assets/`. Los recursos de `custom/assets/` se copian al sitio. `custom/head.html`, `custom/home-head.html` y `custom/home.html` son opcionales. Se insertan como HTML de confianza en la cabecera global, la cabecera de portada y la portada. El segundo admite `{prefix}` y el tercero admite `{lang}`, `{widget_label}` y `{reset_label}`.
- `discussion_marker` mantiene la identidad de los hilos al migrar un libro. Desde el libro, `python ../Pustaka/tests/test_book.py` verifica el inventario, la detección de duplicados y la reutilización de debates sin acceso a la red.

## Publicación

El flujo reutilizable [publish.yml](.github/workflows/publish.yml) se ejecuta en el repositorio del libro. La publicación manual usa la referencia elegida y la publicación de una versión usa su etiqueta. Ambas descargan Pustaka desde main y registran el commit utilizado. Solo la fase `discussions` necesita escribir en GitHub Discussions. Para publicar hacen falta Pages con GitHub Actions y la categoría de debates «Capítulos».

## Regeneración al cambiar Pustaka

Cada cambio de main activa [rebuild.yml](.github/workflows/rebuild.yml), que llama al flujo de cada libro. Ese flujo identifica la obra y delega en [edition.yml](.github/workflows/edition.yml). Las ejecuciones iniciadas por Pustaka aparecen en Actions de Pustaka. Para registrar otra obra, añade una llamada a su flujo y configura en él la ruta del repositorio y un nombre de artefacto único.

La primera tarea usa [changes.py](changes.py) para comparar el árbol anterior al envío con el nuevo, incluidas eliminaciones y renombrados. Los cambios exclusivamente documentales en la raíz y en docs o guides, las pruebas y los archivos de mantenimiento indicados en el filtro no requieren compilar. El resto, incluidos gráficos, fuentes, plantillas, scripts y dependencias, activa la generación. Si no está disponible la base de comparación o se inicia a mano, se genera la edición completa. Los envíos que solo afectan a documentación no cancelan una compilación anterior.

La segunda tarea usa exactamente el commit de Pustaka que pasó el filtro y el manuscrito de main. Verifica los debates con datos simulados y guarda la web con los PDF y EPUB durante siete días en Actions. Las ediciones publicadas, el manuscrito y los debates permanecen intactos. Para actualizar Pages usa el flujo de publicación del libro.

### Ejemplos del filtro

| Cambio en Pustaka | Resultado |
| --- | --- |
| Solo este README o pruebas | Comprueba los cambios y omite la edición |
| Una plantilla, un logotipo o una fuente | Regenera la obra |
| Una corrección en el generador y otra en documentación | Regenera la obra |
| Un recurso que se elimina o se mueve a documentación | Regenera la obra |
| Ejecución manual | Fuerza la generación |

Puedes revisar el [flujo del libro](https://github.com/Sergi-Lopez-Ruiz/Nirvana-aguantame-el-cubata/blob/main/.github/workflows/pustaka.yml) y el [historial de regeneraciones](https://github.com/Sergi-Lopez-Ruiz/Pustaka/actions/workflows/rebuild.yml). Para probar localmente el filtro ejecuta `python tests/test_changes.py` desde Pustaka.

La propiedad opcional `version` de `book.json` fija la versión de las compilaciones locales, vistas previas y publicaciones manuales. Una etiqueta de release o la opción `--version` tienen prioridad. Los libros sin versión conservan el valor predeterminado V0.1.0.

## Ediciones simultáneas

Para publicar dos manuscritos, añade a un libro existente estos campos de nivel superior en `book.json`.

```json
{
  "version": "2.0",
  "editions": {"1.0": "docs", "2.0": "borradores/2.0"}
}
```

Cada carpeta contiene subcarpetas por idioma. La versión predeterminada conserva las URL habituales. Las demás se publican en `v1.0/`, etc. El selector usa prefijos de capítulo comunes. Si falta el capítulo de destino abre el índice del idioma. Los debates comparten identificadores entre ediciones.

Ejecuta `python ../Pustaka` desde el libro. Los PDF y EPUB de todas las ediciones quedan en `dist/`, con un manifiesto por edición. Los nombres de edición se toman de la configuración aunque se publique una etiqueta de Git. Los libros sin `editions` mantienen el comportamiento anterior.
