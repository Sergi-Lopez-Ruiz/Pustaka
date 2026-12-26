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
