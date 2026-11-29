# 🚀 Comandos de despliegue — Dulce Arte (AWS EC2)

Registro completo de **todos los comandos, servicios y configuraciones** usados para dejar
el proyecto funcionando en internet. Sirve como guía de defensa y para volver a desplegar.

> **Sistema del servidor:** Amazon Linux 2023 · **Usuario:** `ec2-user`
> **Proyecto en el servidor:** `/home/ec2-user/dulce-arte`
> **App pública:** http://3.218.109.138/ · **Repo:** https://github.com/planbkid/dulce-arte
> 🔒 Las contraseñas reales NO están en este archivo (ver nota al final).

---

## 0) Datos y herramientas usadas
| Pieza | Para qué |
|---|---|
| **EC2 (Amazon Linux 2023)** | El servidor en la nube |
| **PostgreSQL 16** | Base de datos |
| **Python 3.12 + venv** | Correr Django (exige 3.12+) |
| **Gunicorn** | Motor que ejecuta Django |
| **Nginx** | Servidor web / puerta pública (puerto 80) |
| **systemd** | Mantiene los servicios encendidos |
| **Git + GitHub (gh)** | Versionar y publicar el código |

---

## 1) Subir el código a GitHub (desde tu PC)
```bash
cd ~/Documentos/backend/eva3
git init
git add .
git commit -m "Proyecto Dulce Arte"
# crea el repo publico y lo sube (requiere gh con sesion iniciada)
gh repo create dulce-arte --public --source=. --push
```
> `.env` y `db.sqlite3` quedan fuera gracias a `.gitignore` (nunca se suben contraseñas).

---

## 2) Lanzar la instancia EC2 (consola AWS Academy)
1. **Start Lab** → esperar punto verde → **AWS**.
2. **EC2 → Launch instance**: Amazon Linux 2023, tipo `t2.micro`, llave `vockey`.
3. **Security Group (Inbound):** abrir puerto **22 (SSH)** y **80 (HTTP)**.
4. Copiar la **IP pública** (aquí: `3.218.109.138`, una Elastic IP fija).

---

## 3) Conectarse por SSH (desde tu PC)
```bash
chmod 400 ~/Descargas/labsuser.pem
ssh -i ~/Descargas/labsuser.pem ec2-user@3.218.109.138
```

---

## 4) Instalar los programas del sistema (en el servidor)
```bash
sudo dnf install -y python3.12 python3.12-pip postgresql16 postgresql16-server nginx git
```
> Instala Python 3.12, PostgreSQL 16, Nginx y Git de una vez.

---

## 5) Base de datos PostgreSQL (en el servidor)
```bash
# inicializar el cluster y encender el servicio
sudo postgresql-setup --initdb
sudo systemctl enable --now postgresql

# permitir login con contraseña por 127.0.0.1 (cambia ident -> scram-sha-256)
sudo sed -i 's/ident$/scram-sha-256/' /var/lib/pgsql/data/pg_hba.conf
sudo sed -i 's/peer$/scram-sha-256/'  /var/lib/pgsql/data/pg_hba.conf
sudo systemctl restart postgresql

# crear el usuario y la base de datos (reemplaza TU_CLAVE_BD por tu contraseña)
sudo -u postgres psql -c "CREATE USER dulce_user WITH PASSWORD 'TU_CLAVE_BD';"
sudo -u postgres psql -c "CREATE DATABASE dulcearte_db OWNER dulce_user;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE dulcearte_db TO dulce_user;"
```
📁 **Config de autenticación:** `/var/lib/pgsql/data/pg_hba.conf`

---

## 6) Traer el proyecto y crear el entorno Python (en el servidor)
```bash
cd ~
git clone https://github.com/planbkid/dulce-arte.git
cd dulce-arte
python3.12 -m venv env
source env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 7) Crear el archivo .env de producción (en el servidor)
```bash
nano ~/dulce-arte/.env
```
Contenido (reemplaza los valores TU_...):
```ini
SECRET_KEY=TU_CLAVE_SECRETA_LARGA
DEBUG=False
ALLOWED_HOSTS=3.218.109.138,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://3.218.109.138
DB_NAME=dulcearte_db
DB_USER=dulce_user
DB_PASSWORD=TU_CLAVE_BD
DB_HOST=localhost
DB_PORT=5432
USAR_HTTPS=False
```
> **Diferencias con tu PC:** `DEBUG=False`, la IP real en `ALLOWED_HOSTS` y PostgreSQL en vez de SQLite.
📁 **Ruta:** `/home/ec2-user/dulce-arte/.env`

---

## 8) Preparar la aplicación (en el servidor, con el venv activo)
```bash
python manage.py migrate              # crea las tablas en PostgreSQL
python manage.py seed_demo            # carga roles, insumos, productos y pedidos de ejemplo
python manage.py collectstatic --noinput   # junta los estáticos (CSS del admin)
python manage.py createsuperuser      # crea el usuario administrador
```

---

## 9) Gunicorn como servicio (en el servidor)
Crear el archivo del servicio:
```bash
sudo nano /etc/systemd/system/gunicorn.service
```
Contenido:
```ini
[Unit]
Description=gunicorn daemon dulce arte
After=network.target

[Service]
User=ec2-user
Group=ec2-user
WorkingDirectory=/home/ec2-user/dulce-arte
ExecStart=/home/ec2-user/dulce-arte/env/bin/gunicorn \
          --workers 3 \
          --bind 127.0.0.1:8000 \
          dulce_arte.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```
Encenderlo:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now gunicorn
sudo systemctl status gunicorn        # debe decir "active (running)"
```
📁 **Ruta:** `/etc/systemd/system/gunicorn.service`

---

## 10) Nginx como proxy inverso (en el servidor)
### 10.1 Config principal
```bash
sudo nano /etc/nginx/nginx.conf
```
```nginx
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log notice;
pid /run/nginx.pid;
events { worker_connections 1024; }
http {
    include       /etc/nginx/mime.types;
    default_type  application/octet-stream;
    sendfile      on;
    keepalive_timeout 65;
    include /etc/nginx/conf.d/*.conf;
}
```
### 10.2 Config del sitio
```bash
sudo nano /etc/nginx/conf.d/dulce_arte.conf
```
```nginx
server {
    listen 80 default_server;
    server_name 3.218.109.138;
    client_max_body_size 10M;   # permite subir imagenes (diseño/firma)

    location /static/ { alias /home/ec2-user/dulce-arte/staticfiles/; }
    location /media/  { alias /home/ec2-user/dulce-arte/media/; }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
### 10.3 Permisos, validar y encender
```bash
chmod o+x /home/ec2-user          # que nginx pueda leer los estáticos del home
sudo nginx -t                     # valida la configuración
sudo systemctl enable --now nginx
sudo systemctl restart nginx
```
📁 **Rutas:** `/etc/nginx/nginx.conf` y `/etc/nginx/conf.d/dulce_arte.conf`

---

## 11) Verificar que quedó público
```bash
curl -I http://3.218.109.138/           # desde el servidor o tu PC
```
> O abrir en el navegador: **http://3.218.109.138/** (y probar desde el celular con datos móviles).

---

## 12) Flujo de la petición (la frase para la defensa)
```
Navegador ──80──> NGINX ──8000──> GUNICORN ──> DJANGO ──> POSTGRESQL
                   │
                   └── /static/ y /media/ los entrega Nginx directo
```

---

## 🔧 Comandos de mantenimiento (día de la defensa)

### Ver una configuración (para mostrar al profe)
```bash
sudo cat /etc/systemd/system/gunicorn.service
sudo cat /etc/nginx/conf.d/dulce_arte.conf
sudo cat /var/lib/pgsql/data/pg_hba.conf
cat ~/dulce-arte/dulce_arte/settings.py
```

### Ver estado de los servicios
```bash
systemctl is-active postgresql gunicorn nginx
sudo systemctl status gunicorn
```

### Reiniciar si cambias algo
```bash
sudo systemctl restart gunicorn
sudo systemctl restart nginx
```

### Ver errores (si algo falla)
```bash
sudo journalctl -u gunicorn -n 30       # últimos 30 mensajes de gunicorn
sudo tail -n 30 /var/log/nginx/error.log
```

### Si reinicias el Lab y la app no carga
1. **Start Lab** y espera a que la instancia esté *Running*.
2. Como es **Elastic IP**, la dirección sigue siendo la misma.
3. Los 3 servicios están `enabled`, así que arrancan solos. Si no, reiníciarlos con los comandos de arriba.

---

## 🔑 Credenciales (NO incluidas aquí por seguridad)
Las contraseñas reales (admin, usuarios de rol y base de datos) **no se escriben en este archivo**
para poder subirlo a GitHub sin filtrarlas. Guárdalas aparte; se entregan al docente en la defensa.
