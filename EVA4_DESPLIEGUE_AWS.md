# ☁️ Runbook EVA 4 — Despliegue AWS (orden para 1 día)
**Alumno:** Cristóbal Barriga · Proyecto Dulce Arte · Entrega: **mañana**

> Orden pensado para ganar puntos rápido y no quedar bloqueado.
> **Regla de oro:** crea **RDS con cifrado ACTIVADO** desde el primer clic (no se puede activar después).
> **Saca captura de CADA paso marcado 📸** → esas son tus evidencias numeradas (E1, E2, …).

Antes de empezar: **AWS Academy → Start Lab** (punto verde) → **AWS**. Región **us-east-1**.

---

## ⏱️ ORDEN RECOMENDADO (y puntos que asegura)

| # | Paso | Criterio | Tiempo |
|---|------|----------|--------|
| 1 | RDS PostgreSQL **cifrada** + Security Group | P7, P2 | 25 min |
| 2 | EC2 backend (Django+DRF) conectado a RDS | P2, P3 | 60 min |
| 3 | S3 bucket cifrado + Block Public Access | P7, P3 | 30 min |
| 4 | API Gateway REST + rate limit (429) | P6 | 40 min |
| 5 | CloudWatch alarma CPU → SNS | P8 | 20 min |
| 6 | Respaldos RDS (automático + snapshot) | P8 | 10 min |
| 7 | SonarQube (SAST) local + 1 hallazgo | P5 | 40 min |
| 8 | OWASP ZAP (DAST) contra la URL | P5 | 20 min |
| 9 | EC2 frontend separada (si queda tiempo) | P3 | 30 min |

---

## 1️⃣ RDS PostgreSQL — CIFRADA (P7) 📸
**RDS → Create database:**
- Engine: **PostgreSQL**
- Template: **Free tier** (o Dev/Test)
- DB instance id: `dulcearte-db` · Master username: `dulce_user` · pon contraseña
- Instance: `db.t3.micro` · Storage: 20 GB
- Connectivity: **Public access = No** (la BD no se expone a internet)
- **⚠️ Additional configuration → Encryption → ✅ Enable encryption** (KMS `aws/rds`) 📸 ← ESTO ES CLAVE
- **Additional configuration → Backup → Enable automated backups**, retención **7 días** 📸
- Create database. Copia el **endpoint** cuando quede `Available`.

**Security Group de RDS (puerto 5432):** 📸
- EC2 → Security Groups → el de la RDS → Inbound rules → **PostgreSQL (5432)** con **Source = el Security Group del EC2 backend** (no `0.0.0.0/0`).
- *(Frase para la oral: "restrinjo 5432 solo al SG del backend, no a internet".)*

## 2️⃣ EC2 backend (Django DRF) 📸
- EC2 → Launch instance: **Ubuntu 22.04**, `t2.micro`, key pair `.pem`.
- Security Group: SSH (22) desde My IP, HTTP (80) desde Anywhere.
- Conéctate: `ssh -i clave.pem ubuntu@<IP>`
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip nginx git postgresql-client
git clone <TU_REPO> dulce-arte && cd dulce-arte
python3 -m venv env && source env/bin/activate
pip install -r requirements.txt
nano .env     # ver bloque .env de abajo
python manage.py migrate
python manage.py seed_demo
python manage.py collectstatic --noinput
python manage.py createsuperuser
gunicorn --bind 0.0.0.0:8000 dulce_arte.wsgi    # prueba rápida
```
**`.env` en el EC2 backend:**
```env
DEBUG=False
SECRET_KEY=<genera-una-larga>
ALLOWED_HOSTS=<IP_EC2_BACKEND>,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://<IP_EC2_BACKEND>
DB_NAME=postgres
DB_USER=dulce_user
DB_PASSWORD=<tu-clave-rds>
DB_HOST=<ENDPOINT_RDS>
DB_PORT=5432
```
> Genera SECRET_KEY: `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`
- **Verifica conexión a RDS** 📸: `python manage.py migrate` sin errores = backend hablando con RDS.
- Deja Gunicorn + Nginx como servicio (ver `DESPLIEGUE_AWS.md`, sección 6–7).
- **Evidencia P2** 📸: crea un pedido desde la web → consulta en RDS: `psql -h <ENDPOINT_RDS> -U dulce_user -d postgres -c "SELECT id,cliente_nombre,estado FROM pedidos_pedido;"`

## 3️⃣ S3 bucket (P7) 📸
- S3 → Create bucket: `dulcearte-estaticos-<algo-unico>`
- **Block ALL public access = ✅ ON** (dejado activado) 📸
- **Default encryption → SSE-S3 (SSE-KMS si quieres)** ✅ 📸
- (Opcional) Properties → **Bucket Versioning → Enable** 📸
- En el EC2, agrega al `.env` y reinicia:
```env
USAR_S3=True
AWS_STORAGE_BUCKET_NAME=dulcearte-estaticos-<algo-unico>
AWS_S3_REGION_NAME=us-east-1
```
Y exporta las credenciales del Learner Lab (botón **AWS Details**):
```bash
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
export AWS_SESSION_TOKEN=...
```
- **Evidencia** 📸: sube una imagen de firma/diseño desde la app → aparece en el bucket, servida por **URL prefirmada** (el código ya lo hace con `AWS_QUERYSTRING_AUTH=True`).
> Frase oral: "uso Block Public Access + URLs prefirmadas; el bucket nunca es público".

## 4️⃣ API Gateway REST + rate limit (P6) — ¡OBLIGATORIO demostrar el 429! 📸
- API Gateway → **Create API → REST API (Build)** (no HTTP API: REST permite Usage Plans).
- Create Resource `/{proxy+}` → Create Method **ANY** → Integration type **HTTP Proxy** → Endpoint: `http://<IP_EC2_BACKEND>/{proxy}` (puerto 80).
- **Deploy API** → stage `prod`. Copia la **Invoke URL**.
- **Usage Plans → Create**: Rate **2** req/s, Burst **5**. Asóciala al stage `prod` (y crea API Key si lo pide). 📸
- **Demostración del límite** 📸 (desde tu PC):
```bash
for i in $(seq 1 20); do \
  curl -s -o /dev/null -w "%{http_code}\n" https://<INVOKE_URL>/prod/api/pedidos/; done
```
→ verás varios **429** mezclados. *(Debe pasar por el Gateway, NO por la IP directa del EC2.)*
> Frase oral: "throttling por token bucket: rate sostenido + burst; al superarlo, 429".

## 5️⃣ CloudWatch alarma + SNS (P8) 📸
- SNS → Create topic (Standard) `alertas-dulcearte` → Create subscription **Email** → confirma el correo. 📸
- CloudWatch → Alarms → Create alarm → Metric **EC2 → Per-Instance → CPUUtilization** de tu backend.
- Condición: `> 70%` por 5 min → Action: **notificar al topic SNS**. Create. 📸
> No hace falta provocar la falla. Con la alarma creada basta.
> Frase oral: "métrica = número en el tiempo, log = texto de eventos, alarma = vigila la métrica y actúa".

## 6️⃣ Respaldos RDS (P8) 📸
- RDS → tu instancia → **Maintenance & backups**: confirma **automated backups 7 días** 📸.
- **Actions → Take snapshot** → `dulcearte-manual-<fecha>` 📸.
> Frase oral: "snapshot = copia puntual que yo guardo; respaldo automático = diario + PITR dentro de la retención. Para cada 7h: EventBridge + Lambda que llama CreateDBSnapshot".

## 7️⃣ SonarQube — SAST (P5) 📸
Lo más fácil es correrlo **local con Docker** sobre tu código:
```bash
docker run -d --name sonarqube -p 9000:9000 sonarqube:lts-community
# abre http://localhost:9000  (admin/admin, cambia la clave)
# crea proyecto "dulce-arte" y un token
# instala sonar-scanner y en la carpeta del proyecto:
sonar-scanner -Dsonar.projectKey=dulce-arte \
  -Dsonar.sources=. -Dsonar.host.url=http://localhost:9000 \
  -Dsonar.login=<TU_TOKEN>
```
- Abre el dashboard 📸, elige **1 hallazgo real** (ej. complejidad, posible secreto, code smell) y documenta **cómo lo corregiste o por qué lo aceptas**.
> Si no hay vuln grave, basta mostrar la ejecución + alcance + resultados.

## 8️⃣ OWASP ZAP — DAST (P5) 📸
- Descarga **OWASP ZAP** (o Docker) y corre un **Baseline / escaneo pasivo** contra tu URL desplegada:
```bash
docker run -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://<IP_EC2_BACKEND>/
```
- Guarda el reporte 📸, elige **1 alerta** (ej. cabecera faltante, cookie) y analízala.
- **Comparación SAST vs DAST** para el informe (está en `EVA4_PREPARACION_ORAL.md`, bloque A).

## 9️⃣ EC2 frontend separada (P3, si queda tiempo)
El diagrama pide front y back en EC2 distintos. Rápido: una 2ª EC2 con **Nginx** que haga de **reverse proxy** hacia el backend (o sirva una página que consuma la API). Si no alcanza el tiempo, prioriza que **RDS y S3 estén separados** (es lo que puntúa P3) y explica la separación en la oral.

---

## 📂 Índice de evidencias (entregar numerado ANTES de la clase)
Crea una carpeta/PDF con capturas numeradas:
- **E1** RDS cifrada (Encryption enabled) · **E2** SG 5432 restringido
- **E3** EC2 backend corriendo · **E4** `migrate` OK (conexión RDS) · **E5** pedido en PostgreSQL
- **E6** S3 Block Public Access + cifrado · **E7** archivo subido por URL prefirmada
- **E8** Usage Plan (2 rps/5) · **E9** respuestas 429 por el Gateway
- **E10** alarma CloudWatch + SNS confirmado
- **E11** backups 7 días · **E12** snapshot manual
- **E13** dashboard SonarQube + hallazgo · **E14** reporte ZAP + alerta
- **E15** token JWT (`/api/token/`) + endpoint protegido 200 con Bearer
- **E16** hash de contraseña `argon2$...` (no texto plano)

## 🧾 Entregables
- Repo (ya en Git) con backend + README + `EVA4_PREPARACION_ORAL.md`.
- Informe técnico (arquitectura + capturas E1–E16).
- Informe SAST/DAST (E13–E14 + comparación).
- `prompts_ia.md`: añade **2 recomendaciones de IA contrastadas con doc oficial** (ej. "usar Argon2" → Django docs *Password management*; "cifrado SSE en S3" → AWS S3 docs). **Requisito del enunciado.**
