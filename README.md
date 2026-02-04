# EmailGen - Email Generator with Groq AI

Herramienta automatizada para generar correos de prospección B2B personalizados usando IA (Groq) y guardarlos en borradores IMAP.

## Características

- 📧 Generación automática de correos de prospección profesionales
- 🤖 Integración con API de Groq para generación de contenido con IA
- 💾 Guardado de borradores en IMAP
- 📄 Fallback a archivo TXT si falla la conexión IMAP
- 🌍 Soporte para múltiples dominios y personalizaciones por empresa
- ⚙️ Totalmente personalizable con variables de configuración

## Requisitos

- Python 3.12+
- Credenciales de IMAP (servidor de correo)
- API Key de Groq

## Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/tuusuario/EmailGen.git
cd EmailGen
```

2. Crea un entorno virtual:
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instala las dependencias:
```bash
pip install -r requirements.txt
```

4. Configura las variables de entorno. Copia `.env.example` y renómbralo a `.env`:
```bash
cp .env.example .env
```

Luego edita `.env` con tus credenciales:
```env
GROQ_API_KEY=tu_groq_api_key
IMAP_HOST=mail.tudominio.com
IMAP_USER=tu_email@tudominio.com
IMAP_PASS=tu_contraseña_imap
```

## Configuración

Abre `main.py` y personaliza las siguientes variables en la sección **SIGNATURE**:

```python
SENDER_NAME = "Tu Nombre"
SENDER_TITLE = "Tu Posición"
SENDER_COMPANY = "Tu Empresa"
SENDER_WEBSITE = "https://tuwebsite.com"
SENDER_EMAIL = "tu.email@empresa.com"
COMPANY_DESCRIPTION = "Descripción de tu empresa"
```

## Uso

1. Crea un archivo `emails.txt` con una lista de correos (uno por línea):
```
cliente1@empresa1.com
cliente2@empresa2.com
cliente3@empresa3.com
```

2. Ejecuta el script:
```bash
python main.py
```

El script:
- Leerá cada correo del archivo `emails.txt`
- Generará un mensaje personalizado usando IA (Groq)
- Intentará guardar el borrador en IMAP
- Si falla, guardará un archivo `.txt` en la carpeta `drafts_txt/`

### Modo Prueba (DRY_RUN)

Para probar sin usar la API de Groq:
1. Cambia `DRY_RUN = False` a `DRY_RUN = True` en `main.py`
2. El script generará correos genéricos basados en la función `mockEmailBody()`

## Estructura del Proyecto

```
EmailGen/
├── main.py              # Script principal
├── emails.txt           # Lista de correos a procesar (git-ignored)
├── drafts_txt/          # Carpeta con borradores generados (git-ignored)
├── requirements.txt     # Dependencias del proyecto
├── .env                 # Variables de entorno (git-ignored)
├── .env.example         # Plantilla de variables de entorno
├── .gitignore          # Archivos ignorados por git
└── README.md           # Este archivo
```

## Variables de Entorno

| Variable | Descripción |
|----------|-------------|
| `GROQ_API_KEY` | Tu clave API de Groq (https://console.groq.com) |
| `IMAP_HOST` | Host del servidor IMAP (ej: mail.tudominio.com) |
| `IMAP_USER` | Usuario/email para acceso IMAP |
| `IMAP_PASS` | Contraseña de IMAP |

## Personalización

### Cambiar el asunto del correo

En `main.py`, busca la línea:
```python
msg["Subject"] = "Optimización de procesos operativos"
```
Y cambia el texto del asunto según tus necesidades.

### Modificar el prompt de IA

La función `buildPrompt(email)` genera el prompt que se envía a Groq. Puedes personalizarla para cambiar el tono, contexto y objetivos del correo generado.

### Usar otro modelo de IA

En `main.py`, en la función `generateEmailBody()`, cambia:
```python
model="openai/gpt-oss-120b"
```
Por otro modelo disponible en Groq.

## Solución de Problemas

### Error de IMAP
- **Problema**: Conexión rechazada o credenciales incorrectas
- **Solución**: Verifica que el servidor IMAP sea correcto y las credenciales sean válidas. Algunos proveedores requieren contraseñas de aplicación específicas.

### Error de Groq
- **Problema**: "Invalid API key" o límite de cuota alcanzado
- **Solución**: Verifica tu API Key en https://console.groq.com y confirma que tengas cuota disponible.

### Archivo emails.txt vacío
- **Problema**: No se generan correos
- **Solución**: Asegúrate que `emails.txt` contiene direcciones de correo válidas, una por línea.

### No se pueden guardar borradores en IMAP
- **Solución**: El script intentará guardar en la carpeta `drafts_txt/` como fallback. Verifica los archivos `.txt` generados.

## Licencia

MIT

## Contribuir

Las contribuciones son bienvenidas. Para cambios mayores, abre un issue primero para discutir los cambios propuestos.

## Soporte

Si encuentras problemas o tienes preguntas, abre un issue en el repositorio.
