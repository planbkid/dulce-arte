# Evidencia de despliegue — Dulce Arte (AWS EC2)

> Capturas reales tomadas del servidor en producción.
> **Fecha:** 2026-11-09 18:30 · **Servidor:** ip-172-31-27-123.ec2.internal · **IP pública:** 3.218.109.138
> **App:** http://3.218.109.138/ · **Repo:** https://github.com/planbkid/dulce-arte

---
## 1) Sistema operativo del servidor
```
Amazon Linux 2023.12.20261102
usuario: ec2-user   |   uptime:up 39 minutes
```

## 2) Versiones instaladas
```
Python (venv): Python 3.12.15
Django       : 6.1.1
PostgreSQL   : 16.15
Nginx        : nginx version: nginx/1.30.6
Gunicorn     : gunicorn (version 26.2.0)
```

## 3) Servicios activos (corren y arrancan solos al reiniciar)
```
postgresql  -> activo: active | habilitado: enabled
gunicorn    -> activo: active | habilitado: enabled
nginx       -> activo: active | habilitado: enabled
```
```
● gunicorn.service - gunicorn daemon dulce arte
     Loaded: loaded (/etc/systemd/system/gunicorn.service; enabled; preset: disabled)
     Active: active (running) since Mon 2026-11-09 18:18:15 UTC; 12min ago
   Main PID: 4084 (gunicorn)
      Tasks: 5 (limit: 1113)
     Memory: 134.8M
```

## 4) Archivo de servicio Gunicorn
Ruta: `/etc/systemd/system/gunicorn.service`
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

## 5) Configuración de Nginx — sitio Dulce Arte
Ruta: `/etc/nginx/conf.d/dulce_arte.conf`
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
Validación `nginx -t`:
```
nginx: [warn] could not build optimal types_hash, you should increase either types_hash_max_size: 1024 or types_hash_bucket_size: 64; ignoring types_hash_bucket_size
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

## 6) Configuración de Nginx — principal
Ruta: `/etc/nginx/nginx.conf`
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

## 7) PostgreSQL — autenticación (pg_hba.conf)
Ruta: `/var/lib/pgsql/data/pg_hba.conf` (líneas activas)
```
local   all             all                                     peer
host    all             all             127.0.0.1/32            scram-sha-256
host    all             all             ::1/128                 scram-sha-256
local   replication     all                                     peer
host    replication     all             127.0.0.1/32            scram-sha-256
host    replication     all             ::1/128                 scram-sha-256
```

## 8) Variables de entorno de producción (.env)
Ruta: `/home/ec2-user/dulce-arte/.env` — secretos ocultos
```ini
SECRET_KEY=********(oculto)
DEBUG=False
ALLOWED_HOSTS=3.218.109.138,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://3.218.109.138
DB_NAME=dulcearte_db
DB_USER=dulce_user
DB_PASSWORD=********(oculto)
DB_HOST=localhost
DB_PORT=5432
USAR_HTTPS=False
```

## 9) Dependencias del proyecto (requirements.txt)
```
Django==6.1.1
djangorestframework==3.18.1
django-filter==26.1
psycopg[binary]==3.3.6
python-dotenv==1.2.4
pillow==13.0.0
gunicorn==26.2.0
```

## 10) Base de datos PostgreSQL — bases y tablas
Bases de datos existentes:
```
     Name     |   Owner    | Encoding | Locale Provider | Collate |  Ctype  | ICU Locale | ICU Rules |     Access privileges     
 dulcearte_db | dulce_user | UTF8     | libc            | C.UTF-8 | C.UTF-8 |            |           | =Tc/dulce_user           +
 postgres     | postgres   | UTF8     | libc            | C.UTF-8 | C.UTF-8 |            |           | 
 template0    | postgres   | UTF8     | libc            | C.UTF-8 | C.UTF-8 |            |           | =c/postgres              +
 template1    | postgres   | UTF8     | libc            | C.UTF-8 | C.UTF-8 |            |           | =c/postgres              +
```
Tablas dentro de dulcearte_db:
```
                    List of relations
 Schema |            Name            | Type  |   Owner    
--------+----------------------------+-------+------------
 public | auth_group                 | table | dulce_user
 public | auth_group_permissions     | table | dulce_user
 public | auth_permission            | table | dulce_user
 public | auth_user                  | table | dulce_user
 public | auth_user_groups           | table | dulce_user
 public | auth_user_user_permissions | table | dulce_user
 public | despacho_despacho          | table | dulce_user
 public | django_admin_log           | table | dulce_user
 public | django_content_type        | table | dulce_user
 public | django_migrations          | table | dulce_user
 public | django_session             | table | dulce_user
 public | inventario_insumo          | table | dulce_user
 public | inventario_producto        | table | dulce_user
 public | inventario_productoinsumo  | table | dulce_user
 public | pedidos_detallepedido      | table | dulce_user
 public | pedidos_pedido             | table | dulce_user
(16 rows)

```

## 11) Datos cargados en la base (conteos reales)
```
Insumos        : 5
Productos      : 2
Recetas (BOM)  : 8
Pedidos        : 2
Despachos      : 1
Usuarios       : 4
Roles (grupos) : ['Cajero', 'Cocina', 'Despacho']
```

## 12) Migraciones aplicadas (ORM de Django)
```
inventario
 [X] 0001_initial
pedidos
 [X] 0001_initial
despacho
 [X] 0001_initial
```

## 13) Verificación HTTP (la app responde públicamente)
```
HTTP/1.1 200 OK
Server: nginx/1.30.6
Date: Mon, 09 Nov 2026 18:30:19 GMT
Content-Type: text/html; charset=utf-8
---
login        -> HTTP 200
admin        -> HTTP 200
estaticos    -> HTTP 200
API sin ses. -> HTTP 403 (403=protegida)
```

## 14) Historial de commits (git)
```
53994bf Arreglar logout: usar POST (Django 5+ no acepta GET en LogoutView)
77dd946 Agregar IP publica de AWS EC2 y usuarios de demo
0baf394 Comentarios en minusculas y breves; URL de repo en la documentacion
9fa7fa0 Limpieza, comentarios de logica y endurecimiento de seguridad
9bde86d Proyecto Dulce Arte: sistema de trazabilidad y pedidos (Django/DRF + PostgreSQL)
```

## 15) Recursos del servidor (incluye swap agregado)
```
Disco: 4.3G de 8.0G (53%)
               total        used        free      shared  buff/cache   available
Mem:           957Mi       322Mi       296Mi        15Mi       338Mi       484Mi
Swap:          2.0Gi          0B       2.0Gi
```

---
_Documento generado automáticamente desde el servidor de producción._
