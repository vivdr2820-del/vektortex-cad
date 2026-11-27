# VektorTex CAD V13 Enterprise

## Arquitectura Modular
- `core/catalogs.py`: Tablas antropométricas (Dama, Caballero, Juvenil, Infantil), tejidos técnicos, reglas de gradación industrial y asistente de aprendizaje.
- `core/geometry_engine.py`: Motor geométrico paramétrico C&C con calce sincronizado de sisa/copa, escote/cuello, puños, pretinas, escalado diferencial y tizado.
- `modules/ai_pattern_studio.py`: AI Pattern Recognition Studio con calibración por medida de referencia y explicación constructiva.
- `modules/production_commerce.py`: Ingeniería de producción, secuencia de operaciones, escandallo comercial y exportación XML compatible con Seamly2D (`.val`).
- `app.py`: Servidor Flask modular con endpoints de trazado, IA, DXF R2010, Seamly2D `.val`, CSV de medidas y Paquete Comercial `.zip`.

## Ejecución
1. Instalar dependencias: `pip install -r requirements.txt`
2. Ejecutar pruebas unitarias: `python -m unittest discover tests`
3. Iniciar plataforma: `python app.py` (o doble clic en `Iniciar_VektorTex_V13.bat`)
