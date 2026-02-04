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
# Configurar con tus datos
SENDER_NAME = "Your Name"
SENDER_TITLE = "Your Title"
SENDER_COMPANY = "Your Company"
SENDER_WEBSITE = "https://yourwebsite.com"
SENDER_EMAIL = "your.email@company.com"
COMPANY_DESCRIPTION = "Your company description here."

HTML_SIGNATURE = f"""<table cellpadding="0" cellspacing="0" style="font-family: Arial, Helvetica, sans-serif; color:#1f2937; max-width:520px;">
  <tr>
    <td style="padding-bottom:8px;">
      <strong style="font-size:15px; color:#111827;">
        {SENDER_NAME}
      </strong><br>
      <span style="font-size:13px; color:#374151;">
        {SENDER_TITLE}
      </span><br>
      <span style="font-size:13px; color:#374151;">
        {SENDER_COMPANY}
      </span>
    </td>
  </tr>
  <tr>
    <td style="padding-bottom:10px; font-size:12px; color:#4b5563;">
      🌐 <a href="{SENDER_WEBSITE}" style="color:#2563eb; text-decoration:none;">
        {SENDER_WEBSITE.replace('https://', '')}
      </a><br>
      ✉️ <a href="mailto:{SENDER_EMAIL}" style="color:#2563eb; text-decoration:none;">
        {SENDER_EMAIL}
      </a>
    </td>
  </tr>
  <tr>
    <td style="border-top:1px solid #e5e7eb; padding-top:8px;"></td>
  </tr>
  <tr>
    <td style="font-size:12px; color:#6b7280; padding-bottom:10px;">
      {COMPANY_DESCRIPTION}
    </td>
  </tr>
</table>"""


TEXT_SIGNATURE = f"""
--
{SENDER_NAME}
{SENDER_TITLE}
{SENDER_COMPANY}
{SENDER_WEBSITE}
{SENDER_EMAIL}

{COMPANY_DESCRIPTION}
""".strip()

# ───────────────── HELPERS ─────────────────

def mockEmailBody(email):
    domain = extractDomain(email)
    company = domain.split(".")[0].capitalize()

    return f"""
Hola,

Mi nombre es {SENDER_NAME} y represento a {SENDER_COMPANY}.

Estoy contactando a {company} con el objetivo de explorar posibles
oportunidades de colaboración y valor mutuo.

Quedo atento para coordinar una breve conversación y conocer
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
Mi nombre es {SENDER_NAME}.
Soy representante de {SENDER_COMPANY}.

Estoy contactando a {company} ({domain})
con el objetivo de explorar posibles oportunidades de colaboración.

Redacta un correo profesional de prospección B2B en español dirigido a {company}.

Contexto del correo:
- Empresa objetivo: {company}
- Dominio: {domain}
- Correo destino: {email}

Objetivos del mensaje:
- Presentar brevemente a {SENDER_COMPANY}
- Explicar el valor que podemos aportar
- Ofrecer una conversación inicial sin compromiso
- Sonar profesional y genuino

Restricciones:
- Tono profesional, claro y cercano
- No sonar genérico ni agresivo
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
