# 🎬 Chuleta defensa EVA 4 (5 minutos) — Cristóbal Barriga

## 🔒 Para que mañana sea "solo encender": Elastic IP (hazlo HOY)
Una IP fija que NO cambia al apagar/encender el EC2.
- EC2 → **Elastic IPs** → **Allocate Elastic IP address** → Allocate.
- Selecciónala → **Actions → Associate** → elige tu instancia backend → Associate.
- Usa ESA IP en `.env` (`ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`) y en el API Gateway.
> Con esto, mañana: Start Lab → Start instance → la IP es la misma → listo.

## ▶️ Reactivación mañana (si NO alcanzaste a poner Elastic IP) — 5 min
1. AWS Academy → **Start Lab** (punto verde).
2. EC2 → tu instancia → **Instance state → Start**. Copia la **IP nueva**.
3. SSH al EC2 → edita `.env`: cambia `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` a la IP nueva.
4. `sudo systemctl restart gunicorn && sudo systemctl restart nginx`
5. API Gateway → Resources → integración → actualiza el endpoint a la IP nueva → **Deploy API**.
6. Abre la web y el `/api/` para confirmar que responde.

---

## 🗣️ Guion de los 5 minutos (estructura del enunciado)

### ⏱️ 1:00 — Demostración funcional
- Abre la web (por la IP/Gateway), **inicia sesión**, **crea o edita un pedido**.
- Muestra que la API responde y que el dato quedó en **PostgreSQL (RDS)**:
  `psql -h <ENDPOINT_RDS> -U dulce_user -d postgres -c "SELECT id,cliente_nombre,estado FROM pedidos_pedido ORDER BY id DESC LIMIT 3;"`
- **Di:** "El frontend llama a la API DRF, que persiste en RDS PostgreSQL, instancia separada del EC2."

### ⏱️ 1:30 — Arquitectura y seguridad AWS
Muestra tu **índice de evidencias E1–E16** y abre:
- **RDS** → pestaña que muestra **Encryption: Enabled** (E1) y el **SG con 5432 restringido** (E2).
- **S3** → **Block Public Access ON** + **cifrado** (E6).
- **API Gateway** → **Usage Plan 2 rps / burst 5** (E8).
- **Di:** "RDS cifrada con KMS desde su creación, S3 con SSE y sin acceso público, y la API sale por el Gateway con rate limit, no por la IP directa."

### ⏱️ 0:30 — SAST, DAST y monitoreo
- Abre dashboard **SonarQube** (E13) y reporte **ZAP** (E14), nombra **1 hallazgo** de cada uno.
- Abre **CloudWatch** → la **alarma de CPU** y el **SNS** confirmado (E10).
- **Di:** "SonarQube analiza el código (SAST), ZAP la app corriendo (DAST); CloudWatch vigila CPUUtilization y avisa por SNS."

### ⏱️ 2:00 — Dos preguntas técnicas
Responde con **concepto + cómo lo hiciste** (todo en `EVA4_PREPARACION_ORAL.md`).

---

## ⚡ Comandos listos para la demo

**Demostrar JWT (endpoint protegido):**
```bash
# 1) obtener token
curl -s -X POST http://<IP>/api/token/ -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"<clave>"}'
# 2) usarlo (copia el "access")
curl -s http://<IP>/api/pedidos/ -H "Authorization: Bearer <ACCESS_TOKEN>"
# sin token da 401, con token da 200
```

**Demostrar rate limit (429) por el API Gateway:**
```bash
for i in $(seq 1 20); do \
  curl -s -o /dev/null -w "%{http_code} " https://<INVOKE_URL>/prod/api/pedidos/; done; echo
# veras varios 429
```

**Demostrar que la contraseña NO está en texto plano (Argon2):**
```bash
python manage.py shell -c "from django.contrib.auth.models import User; print(User.objects.first().password)"
# -> argon2$argon2id$...
```

## 🧠 Las 3 frases que más puntúan
1. "Autenticar = quién eres (JWT); autorizar = qué puedes hacer (mis roles); rate limiting = cuántas veces (API Gateway); DDoS = ataque masivo (Shield/WAF)."
2. "Hash = unidireccional sin clave; cifrado = reversible con clave; codificación = solo formato, no es seguridad."
3. "El cifrado de RDS se activa al CREAR la instancia; si no, hay que migrar con un snapshot cifrado."
