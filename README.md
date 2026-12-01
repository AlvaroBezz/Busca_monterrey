# Metrorrey · Ruta óptima con A*

## Abrirla en tu ordenador

Necesitas Python 3.10 o superior (en Windows, desde python.org marcando "Add Python to PATH").

Sin git, en Windows: botón verde *Code* → *Download ZIP*, descomprímelo, abre una terminal en
esa carpeta y ejecuta las dos últimas líneas de abajo. Con git:

```bash
git clone https://github.com/AlvaroBezz/Busca_monterrey.git
cd Busca_monterrey
pip install -r requirements.txt
python main.py
```

Se abre en **http://localhost:8080**. Hace falta internet para el fondo del mapa.

### Cómo se usa

1. Elige estación de salida y de llegada (o tócalas en el mapa), o pulsa un viaje popular.
2. Indica la hora, el día, el tiempo que hace y tus preferencias (evento, menos transbordos,
   ruta accesible).
3. Pulsa **Buscar ruta**: verás cuánto tardas, a qué hora llegas, dónde subir y dónde cambiar
   de línea, y la ruta dibujada en el mapa.




Cada archivo de código está dividido en secciones numeradas, con una explicación al
principio de cada una. Quien vaya a defender el A\* solo tiene que leer `metro.py`.

## Autores

Almudena Hernán Ortega (coordinadora), Álvaro Bezos Arellano, Ander Gajate García,
Francisco de Borja Elizaga Royo, Ramón Andreu Oliete y Mario López Delgado.
