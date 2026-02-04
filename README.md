# EmailGen - Email Generator with Groq AI

Herramienta automatizada para generar correos de prospección B2B personalizados usando IA (Groq) y guardarlos en borradores IMAP.

## Características

- 📧 Generación automática de correos de prospección profesionales
- 🤖 Integración con API de Groq para generación de contenido con IA
- 💾 Guardado de borradores en IMAP
- 📄 Fallback a archivo TXT si falla la conexión IMAP
- 🌍 Soporte para múltiples dominios y personalizaciones por empresa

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

4. Configura las variables de entorno en un archivo `.env`:
```env
GROQ_API_KEY=tu_groq_api_key
IMAP_HOST=mail.tudominio.com
IMAP_USER=tu_email@tudominio.com
IMAP_PASS=tu_contraseña_imap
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
- Generará un mensaje personalizado usando IA
- Intentará guardar el borrador en IMAP
- Si falla, guardará un archivo `.txt` en la carpeta `drafts_txt/`

## Estructura del Proyecto

```
EmailGen/
├── main.py              # Script principal
├── emails.txt           # Lista de correos (a personalizar)
├── drafts_txt/          # Carpeta con borradores generados
├── requirements.txt     # Dependencias del proyecto
├── .env.example         # Plantilla de variables de entorno
├── .gitignore          # Archivos ignorados por git
└── README.md           # Este archivo
```

## Variables de Entorno

| Variable | Descripción |
|----------|-------------|
| `GROQ_API_KEY` | Tu clave API de Groq |
| `IMAP_HOST` | Host del servidor IMAP |
| `IMAP_USER` | Usuario/email para acceso IMAP |
| `IMAP_PASS` | Contraseña de IMAP |

## Configuración

En `main.py` puedes personalizar:

- **Empresa y contacto**: Modifica la firma y el contexto de prospección
- **Asunto del correo**: Cambia `"Optimización de procesos operativos"`
- **Tone del mensaje**: Ajusta el prompt en `buildPrompt()`
- **Modelo de IA**: Cambia de `"openai/gpt-oss-120b"` a otro disponible en Groq

## Modos de Funcionamiento

### Modo Normal
Genera correos y los guarda automáticamente en IMAP.

### Modo Prueba (DRY_RUN)
Cambia `DRY_RUN = True` en `main.py` para generar correos de prueba sin usar la API de Groq ni conectarse a IMAP.

## Solución de Problemas

- **Error IMAP**: Asegúrate que las credenciales sean correctas y el servidor esté disponible
- **Error Groq**: Verifica que tu API Key sea válida y tenga cuota disponible
- **Archivo vacío**: Asegúrate que `emails.txt` contiene direcciones de correo válidas

## Licencia

MIT

## Autor

Quasar Code
- 🌐 [quasarcode.com](https://quasarcode.com)
- 📧 hector.ramirez@quasarcode.com
