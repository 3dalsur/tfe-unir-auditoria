# Sistema online de Evaluación de Control Interno UAI

Aplicación Django generada desde el instrumento Excel. Incluye 50 preguntas, indicadores IRC, cálculo por componentes, IGCI, nivel de madurez, gráficos, detección de ítems 1–2, plan de mejora e informe asistido por IA.

## Ejecutar en Windows
```powershell
py -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations evaluaciones
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Abra http://127.0.0.1:8000

## Subir a GitHub y Render
1. Cree un repositorio privado en GitHub y suba esta carpeta.
2. En Render: New > Blueprint y conecte el repositorio. Render leerá `render.yaml`.
3. En Environment configure `OPENAI_API_KEY` para informes con IA. Opcional: `OPENAI_MODEL=gpt-5-mini`.
4. Después del despliegue ejecute en Shell: `python manage.py createsuperuser`.
5. Para dominio propio, agréguelo en Render y ajuste `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`.

## Seguridad antes de uso real
- Mantener GitHub privado y HTTPS.
- Agregar autenticación obligatoria si contiene información reservada.
- Configurar respaldos de PostgreSQL y política de retención.
- No enviar datos personales innecesarios al modelo de IA. La integración envía datos generales y resultados agregados, no observaciones completas.
- Revisar siempre el informe generado. La IA prepara un borrador, no reemplaza el juicio del auditor.

## Arquitectura
- Backend y sitio: Django
- Base de datos: PostgreSQL en producción, SQLite local
- Servidor: Gunicorn
- Estáticos: WhiteNoise
- Gráficos: Chart.js
- IA: OpenAI Responses API, opcional
