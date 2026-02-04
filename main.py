import os
import imaplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# ───────────────── CONFIG ─────────────────
IMAP_HOST = os.getenv("IMAP_HOST")
IMAP_USER = os.getenv("IMAP_USER")
IMAP_PASS = os.getenv("IMAP_PASS")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DRY_RUN = False
client = Groq(api_key=GROQ_API_KEY)

EMAILS_FILE = "emails.txt"
OUTPUT_DIR = "drafts_txt"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ───────────────── SIGNATURE ─────────────────
HTML_SIGNATURE = """<table cellpadding="0" cellspacing="0" style="font-family: Arial, Helvetica, sans-serif; color:#1f2937; max-width:520px;">
  <tr>
    <td style="padding-bottom:8px;">
      <strong style="font-size:15px; color:#111827;">
        Héctor Daniel Ramírez Rodríguez
      </strong><br>
      <span style="font-size:13px; color:#374151;">
        Founder & Software Consultant
      </span><br>
      <span style="font-size:13px; color:#374151;">
        Quasar Code
      </span>
    </td>
  </tr>
  <tr>
    <td style="padding-bottom:10px; font-size:12px; color:#4b5563;">
      🌐 <a href="https://quasarcode.com" style="color:#2563eb; text-decoration:none;">
        quasarcode.com
      </a><br>
      ✉️ <a href="mailto:hector.ramirez@quasarcode.com" style="color:#2563eb; text-decoration:none;">
        hector.ramirez@quasarcode.com
      </a>
    </td>
  </tr>
  <tr>
    <td style="border-top:1px solid #e5e7eb; padding-top:8px;"></td>
  </tr>
  <tr>
    <td style="font-size:12px; color:#6b7280; padding-bottom:10px;">
      Software a la medida para sistemas empresariales y análisis de datos.
    </td>
  </tr>
<tr>
  <td style="
    height:22px;
    background-image: url('https://quasarcode.com/images/TRAMA%20QUASAR%20CODE_fondo%20rojo%20logo%20blanco.png');
    background-repeat: repeat;
    background-size: 110px auto;
    background-position: left top;
  ">
  </td>
</tr>
</table>"""

TEXT_SIGNATURE = """
--
Héctor Daniel Ramírez Rodríguez
Founder & Software Consultant
Quasar Code
https://quasarcode.com
hector.ramirez@quasarcode.com

Software a la medida para sistemas empresariales y análisis de datos.
""".strip()

# ───────────────── HELPERS ─────────────────

def mockEmailBody(email):
    domain = extractDomain(email)
    company = domain.split(".")[0].capitalize()

    return f"""
Hola,

Mi nombre es Héctor Daniel Ramírez Rodríguez y represento a Quasar Code.

Estoy contactando a {company} con el objetivo de explorar posibles
oportunidades de colaboración en desarrollo de software a la medida,
automatización de procesos y análisis de datos.

Quedo atento para coordinar una breve llamada sin costo y conocer
mejor sus necesidades actuales.

Saludos cordiales,
""".strip()



def extractDomain(email):
    return email.split("@")[-1].lower()

def sanitizeFilename(email):
    return email.replace("@", "_").replace(".", "_")

def buildPrompt(email):
    domain = extractDomain(email)
    company = domain.split(".")[0].capitalize()

    return f"""
Mi nombre es Héctor Daniel Ramírez Rodríguez.
Soy representante y fundador de la empresa Quasar Code.

Estoy contactando al negocio {company} ({domain})
con el objetivo de explorar oportunidades de colaboración
en desarrollo de software a la medida, automatización de procesos
y análisis de datos orientado a optimización y predicción.

Redacta un correo profesional de prospección B2B en español dirigido a {company}.

Contexto del correo:
- Empresa objetivo: {company}
- Dominio: {domain}
- Correo destino: {email}

Objetivos del mensaje:
- Presentar brevemente a Quasar Code
- Explicar el valor que podemos aportar como consultoría tecnológica
- Ofrecer un diagnóstico o conversación inicial sin costo
- Enfatizar soluciones a la medida, no productos genéricos

Restricciones:
- Tono profesional, claro y cercano
- No mencionar inteligencia artificial ni modelos de lenguaje
- No sonar genérico, agresivo ni comercial invasivo
- No incluir asunto
- No incluir firma
"""


def generateEmailBody(email):
    prompt = buildPrompt(email)

    print("\n🧠 PROMPT GENERADO (NO ENVIADO A LLM)")
    print("────────────────────────────────────────")
    print(prompt)
    print("────────────────────────────────────────\n")

    if DRY_RUN:
        print("🧪 MODO PRUEBA ACTIVO — usando respuesta genérica\n")
        body = mockEmailBody(email)
        print(body)
        print("\n────────────────────────────────────────")
        return body

    completion = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=1,
        max_completion_tokens=1200,
        top_p=1,
        reasoning_effort="medium",
        stream=True
    )

    fullResponse = ""

    print("✍️ RESPUESTA STREAMING:\n")
    for chunk in completion:
        delta = chunk.choices[0].delta.content
        if delta:
            print(delta, end="", flush=True)
            fullResponse += delta

    print("\n\n────────────────────────────────────────")

    return fullResponse.strip()




# ───────────────── FALLBACK TXT ─────────────────
def saveDraftTxt(email, body):
    filename = f"{OUTPUT_DIR}/draft_{sanitizeFilename(email)}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"TO: {email}\n")
        f.write("SUBJECT: Optimización de procesos operativos\n\n")
        f.write(body)
        f.write("\n\n")
        f.write(TEXT_SIGNATURE)

    print(f"   📄 Draft TXT creado: {filename}")

# ───────────────── IMAP ─────────────────
def saveDraftImap(email, body):
    print("🟢 Entró a saveDraftImap")

    msg = MIMEMultipart("alternative")
    msg["From"] = IMAP_USER
    msg["To"] = email
    msg["Subject"] = "Optimización de procesos operativos"

    htmlBody = f"""
    <html>
    <body>
    {body.replace("\n", "<br>")}
    <br><br>
    {HTML_SIGNATURE}
    </body>
    </html>
    """

    msg.attach(MIMEText(htmlBody, "html"))

    print("🟡 Conectando IMAP...")
    imap = imaplib.IMAP4_SSL(IMAP_HOST)

    print("🟡 Login...")
    imap.login(IMAP_USER, IMAP_PASS)

    print("🟡 Appending draft...")
    imap.append("Drafts", None, None, msg.as_bytes())

    print("🟢 Draft guardado")
    imap.logout()

# ───────────────── MAIN ─────────────────
def loadEmails():
    with open(EMAILS_FILE, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

if __name__ == "__main__":
    emails = loadEmails()
    print(f"📨 Correos cargados: {len(emails)}\n")

    for idx, email in enumerate(emails, start=1):
        print(f"[{idx}/{len(emails)}] Procesando {email}")

        try:
            body = generateEmailBody(email)

            try:
                saveDraftImap(email, body)
                print("   ✅ Borrador guardado en IMAP\n")
            except Exception as imapError:
                print(f"   ⚠️ IMAP falló: {imapError}")
                saveDraftTxt(email, body)

        except Exception as e:
            print(f"   ❌ Error generando correo: {e}\n")
