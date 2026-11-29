# 🎤 Preparación para la defensa oral — EVA 4 Backend
**Alumno:** Cristóbal Barriga · Proyecto: **Dulce Arte** (Django REST Framework)

> La oral son **2 preguntas de bloques distintos**, cada una sobre 10 pts:
> **5 pts = exactitud del concepto** + **5 pts = cómo lo aplicaste en tu proyecto**.
> Por eso cada respuesta de abajo tiene **CONCEPTO** y **EN MI PROYECTO**. Estudia ambas partes.

---

## 🅰️ BLOQUE A — Desarrollo seguro: SAST y DAST

### ¿Qué es SAST y qué es DAST? ¿En qué se diferencian?
**CONCEPTO:**
- **SAST** (*Static Application Security Testing*) = análisis **estático**: revisa el **código fuente sin ejecutar** la aplicación (caja blanca). Detecta patrones inseguros, secretos hardcodeados, inyecciones potenciales, malas prácticas y code smells. Se usa **temprano** en el desarrollo. **Herramienta: SonarQube.**
- **DAST** (*Dynamic Application Security Testing*) = análisis **dinámico**: prueba la aplicación **ya corriendo**, desde afuera, enviando peticiones reales (caja negra). Detecta vulnerabilidades en **tiempo de ejecución**: XSS, cabeceras de seguridad faltantes, cookies inseguras, configuración expuesta. **Herramienta: OWASP ZAP.**

**Diferencias clave (tabla mental):**
| | SAST (SonarQube) | DAST (OWASP ZAP) |
|---|---|---|
| Qué analiza | Código fuente | App en ejecución |
| Caja | Blanca (ve el código) | Negra (no ve el código) |
| Momento | Temprano (al programar) | Tardío (app desplegada) |
| Encuentra | Fallos en el código | Fallos reales explotables |
| Limitación | Falsos positivos; no ve el entorno real | No dice dónde está en el código; no cubre rutas no ejecutadas |

Son **complementarios**: SAST dice *dónde* en el código, DAST confirma *qué es explotable de verdad*.

**EN MI PROYECTO:**
- Pasé **SonarQube** sobre el backend Django de Dulce Arte. Hallazgo real documentado: *(ej.)* la `SECRET_KEY` tenía un valor por defecto en el código → lo corregí moviéndola a variable de entorno (`.env`) y agregué una guardia que impide arrancar en producción con la clave de ejemplo.
- Pasé **OWASP ZAP (Baseline / escaneo pasivo)** contra la app desplegada. Alerta encontrada: *(ej.)* faltaba cabecera `Content-Security-Policy` / `X-Content-Type-Options` → ya tengo `SECURE_CONTENT_TYPE_NOSNIFF`, `X-Frame-Options: DENY`, y analizo agregar CSP.

> 💡 Si no aparece vulnerabilidad grave, basta con presentar la **ejecución, el alcance y los resultados** (el enunciado lo permite).

---

## 🅱️ BLOQUE B — Criptografía y contraseñas

### ¿Qué es una función hash y sus propiedades?
**CONCEPTO:** Función que transforma una entrada de cualquier tamaño en una salida **de tamaño fijo** (el *digest*). Propiedades:
1. **Unidireccional** (one-way): no se puede revertir para obtener la entrada.
2. **Determinista**: la misma entrada siempre da la misma salida.
3. **Resistencia a preimagen**: dado el hash, no se puede hallar la entrada.
4. **Resistencia a colisiones**: difícil encontrar dos entradas con el mismo hash.
5. **Efecto avalancha**: un cambio mínimo en la entrada cambia totalmente la salida.

### Diferencia entre hash, cifrado y codificación
- **Hash** → **unidireccional, sin clave**. Sirve para **integridad y verificación** (contraseñas). No se "descifra".
- **Cifrado** (encryption) → **reversible CON una clave**. Sirve para **confidencialidad** (ej. TLS, cifrado en reposo de RDS/S3).
- **Codificación** (encoding, ej. Base64) → **reversible SIN clave**. Solo cambia el **formato** para transporte. **NO es seguridad.**

### ¿Qué es MD5 y por qué NO sirve para contraseñas?
MD5 = hash de **128 bits**, muy **rápido** y **roto**: se le encontraron **colisiones**. No sirve para contraseñas porque (1) su velocidad permite probar millones de claves por segundo (fuerza bruta / *rainbow tables*) y (2) tiene colisiones. Para contraseñas se necesita algo **lento y salado**.

### ¿Qué es SHA? Diferencias SHA-1 / SHA-2 / SHA-3
- **SHA** = *Secure Hash Algorithm*, familia del NIST.
- **SHA-1**: 160 bits, **roto** (colisión "SHAttered", 2017). No usar.
- **SHA-2**: SHA-256/SHA-512, **seguro y vigente** (construcción Merkle–Damgård).
- **SHA-3**: Keccak, diseño **distinto** (construcción esponja), alternativa moderna a SHA-2.
> Ojo: incluso SHA-256 **solo** es demasiado rápido para contraseñas; se usa **dentro** de un KDF lento (PBKDF2).

### ¿Qué es un salt y por qué se usa?
**Salt** = valor **aleatorio y único por usuario** que se agrega a la contraseña **antes** de hashearla, y se guarda junto al hash. Se genera con un generador **criptográficamente seguro (CSPRNG)**. Evita las **rainbow tables** y hace que dos usuarios con la misma contraseña tengan hashes **distintos**.

### ¿Cómo almacena Django las contraseñas? PBKDF2 / Argon2
**CONCEPTO:** Django **nunca** guarda la contraseña en texto plano. Usa por defecto **PBKDF2 con SHA-256**, con **salt único** y **muchísimas iteraciones** (key stretching → lento a propósito). Guarda el string con formato:
```
pbkdf2_sha256$<iteraciones>$<salt>$<hash>
```
Soporta también **Argon2** (ganador del Password Hashing Competition 2015, **memory-hard**, el más recomendado hoy), **bcrypt** y **scrypt**. Todos son **lentos y salados** para resistir fuerza bruta. Django compara en **tiempo constante** (`check_password`).

**EN MI PROYECTO:**
- Uso el sistema de usuarios de Django; al crear usuarios con `set_password()` / `createsuperuser`, la clave se guarda hasheada con **PBKDF2-SHA256 + salt**.
- **Evidencia:** si consulto `User.objects.first().password` en la shell, veo `pbkdf2_sha256$...` — **nunca** la contraseña en claro.
- *(Si configuré Argon2):* puse `Argon2PasswordHasher` primero en `PASSWORD_HASHERS` tras instalar `argon2-cffi`, justificando que es memory-hard.

---

## 🅲 BLOQUE C — API Gateway y protección de servicios

### REST API vs HTTP API en API Gateway: ¿cuál usas y por qué?
**CONCEPTO:**
- **HTTP API**: más barata, más rápida, simple; throttling solo a nivel de ruta/stage; **no** tiene *usage plans* ni *API keys*.
- **REST API**: más features; soporta **Usage Plans + API Keys** con **rate limit por cliente**, transformaciones, etc.

**Elijo REST API** porque el requisito es **demostrar un rate limit configurable** (2 req/s, ráfaga 5), y eso se hace con **Usage Plan + throttling**, disponible en REST API.

### ¿Cómo funciona el rate limiting / throttling?
Limita cuántas solicitudes se aceptan por tiempo. API Gateway usa **token bucket**: **rate** = solicitudes/segundo sostenidas; **burst** = capacidad de ráfaga (pozo de tokens). Al **superar** el límite devuelve **HTTP 429 Too Many Requests**.

### Diferencia entre autenticación, autorización, rate limiting y DDoS
- **Autenticación** = *¿quién eres?* (identidad). En mi proyecto lo hace **JWT**.
- **Autorización** = *¿qué puedes hacer?* (permisos/roles). En mi proyecto, los **roles** Cajero/Cocina/Despacho.
- **Rate limiting** = *¿cuántas veces?* (controla abuso/sobreuso por cliente).
- **Protección DDoS** = absorber/bloquear **avalanchas de tráfico distribuido** (volumétrico). Lo hacen **AWS Shield** (L3/L4, Standard automático y gratis; Advanced pago) y **AWS WAF** (firewall L7: reglas contra SQLi/XSS, IPs, reglas *rate-based*).
> Clave: el rate limiting es **equidad/abuso por cliente**; el DDoS es un **ataque masivo** y se mitiga con Shield/WAF. No son lo mismo.

### ¿Qué son AWS Shield y AWS WAF?
- **Shield** = servicio **anti-DDoS**. Standard viene activado gratis (capa de red/transporte); Advanced es pago con protección L7 y soporte.
- **WAF** = *Web Application Firewall* de **capa 7**: filtra peticiones por reglas (SQLi, XSS, IPs, geolocalización, reglas rate-based).

**EN MI PROYECTO:**
- Puse **API Gateway (REST API)** delante del backend Django en EC2. Expongo el/los endpoint(s) a través del Gateway (no por la IP directa de EC2).
- Configuré **Usage Plan** con **rate 2 rps / burst 5**. **Demostración:** con un bucle de peticiones (`curl`/`hey`) al superar el límite aparecen respuestas **429**.
- Conozco Shield y WAF aunque no es obligatorio desplegarlos.

---

## 🅳 BLOQUE D — AWS: cifrado, monitoreo y respaldos

### Cifrado en reposo vs en tránsito
- **En reposo** (*at rest*): los datos **guardados** van cifrados. **RDS** con **KMS** (AES-256, se activa **al crear** la instancia). **S3** con **SSE-S3** (claves gestionadas por AWS) o **SSE-KMS** (claves KMS, auditables).
- **En tránsito** (*in transit*): los datos **viajando** van por **TLS/SSL** (RDS puede exigir conexión SSL; S3 y API Gateway usan HTTPS).
> Dato del enunciado: el cifrado en reposo de RDS **no se activa con un switch** si la instancia se creó sin cifrado → hay que **migrar con snapshot cifrado**. Por eso **se planifica desde el inicio**.

### S3: cifrado vs control de acceso vs versionado
- **Cifrado** → protege la **confidencialidad** del dato (SSE-S3/SSE-KMS).
- **Control de acceso** → **quién** entra: **Block Public Access**, políticas de bucket/IAM, **URLs prefirmadas** (acceso temporal y controlado).
- **Versionado** → guarda **versiones** de cada objeto → recupera ante borrado/sobrescritura accidental o maliciosa.
> Son tres cosas distintas: cifrar ≠ controlar acceso ≠ versionar.

### CloudWatch: diferencia entre métricas, logs y alarmas
- **Métricas** = **números** en el tiempo (ej. `CPUUtilization`, red, disco).
- **Logs** = **texto/eventos** detallados (registros de la app o del sistema).
- **Alarmas** = **vigilan una métrica** contra un **umbral** y disparan una **acción** (ej. notificar por **SNS**).

### Respaldos: snapshot vs respaldo automático
- **Respaldo automático de RDS** = diario + logs de transacciones → permite **Point-In-Time Recovery (PITR)** dentro de la ventana de retención (0–35 días). Se **auto-elimina** al expirar la retención.
- **Snapshot manual** = copia puntual que **tú** inicias y que **permanece** hasta que la borres.
- **Recuperación:** restaurar desde snapshot (crea una instancia nueva) o PITR a un momento exacto.

### ¿Cómo programarías un respaldo cada 7 horas?
RDS **no** tiene cadencia nativa de 7 horas. Se usa **Amazon EventBridge Scheduler** (cron/rate cada 7h) que invoca una **función Lambda** que ejecuta `CreateDBSnapshot` (o un plan de **AWS Backup**). Es **distinto** del sistema nativo de RDS. *(En el enunciado esto es una ampliación opcional.)*

**EN MI PROYECTO:**
- **RDS PostgreSQL** creada **con cifrado KMS activado desde el inicio**, en **instancia separada** del EC2 del backend; **Security Group** que solo permite el puerto **5432** desde el SG del backend (no abierto a internet). Credenciales fuera del código (`.env`/variables).
- **S3** con bucket para estáticos, **cifrado SSE-S3**, **Block Public Access** activo, acceso controlado (política/URLs prefirmadas).
- **CloudWatch**: miro `CPUUtilization` de mi EC2 y creé una **alarma** (ej. CPU > 70%) que notifica por **SNS** (correo).
- **Respaldos**: activé los **automáticos** de RDS (retención X días) + un **snapshot manual**. Para 7h, propongo **EventBridge + Lambda** (diferenciándolo del respaldo nativo).

---

## ✅ Checklist de lo que debo tener listo para la defensa (5 min)
- [ ] **Demostración (1:00):** crear/editar un pedido desde el frontend → ver la respuesta de la API → verificar que quedó en **PostgreSQL (RDS)**.
- [ ] **Arquitectura (1:30):** índice de evidencias numerado + mostrar **API Gateway, RDS, S3** y sus configs de seguridad.
- [ ] **SAST/DAST/monitoreo (0:30):** resultados de **SonarQube, ZAP, CloudWatch** y respaldos (ya documentados).
- [ ] **2 preguntas (2:00):** responder concepto + aplicación (este documento).
- [ ] **Evidencias entregadas, numeradas y accesibles ANTES de la clase** (condición indispensable).

## 🧠 Frases de seguridad para la oral
- "Autenticar es *quién eres* (JWT), autorizar es *qué puedes hacer* (mis roles), rate limiting es *cuántas veces* (API Gateway), y DDoS es *un ataque masivo* (Shield/WAF). Son cuatro capas distintas."
- "Hash es unidireccional sin clave; cifrado es reversible con clave; codificación solo cambia el formato y no es seguridad."
- "El salt evita rainbow tables y hace únicos los hashes; PBKDF2 es lento a propósito (key stretching)."
- "Cifrado protege el dato, control de acceso decide quién entra, versionado permite recuperar: son tres controles distintos."
