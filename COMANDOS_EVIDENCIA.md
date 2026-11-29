# 🎤 Comandos para mostrar la evidencia en vivo (defensa)

Ejecuta estos comandos en orden frente al docente. Cada uno demuestra una parte del despliegue.
Entre paréntesis, la frase que puedes decir al mostrarlo.

---

## 0) Conectarse al servidor (desde tu PC)
```bash
ssh -i ~/Descargas/labsuser.pem ec2-user@3.218.109.138
```

## 0.1) Entrar al proyecto y activar el entorno (necesario para los comandos de Django)
```bash
cd ~/dulce-arte && source env/bin/activate
```

---

## 1) Sistema operativo del servidor
```bash
cat /etc/os-release | grep PRETTY_NAME
```
*(“El servidor corre Amazon Linux 2023.”)*

## 2) Versiones instaladas
```bash
python --version
python -c "import django; print('Django', django.get_version())"
sudo -u postgres psql -tAc "show server_version;"
nginx -v
gunicorn --version
```
*(“Python 3.12, Django 6.1, PostgreSQL 16, Nginx y Gunicorn.”)*

## 3) Los 3 servicios corriendo
```bash
systemctl is-active postgresql gunicorn nginx
sudo systemctl status gunicorn --no-pager | head -6
```
*(“Base de datos, motor y servidor web activos; arrancan solos al reiniciar.”)*

## 4) Configuración del servicio Gunicorn
```bash
sudo cat /etc/systemd/system/gunicorn.service
```
*(“Aquí configuré Gunicorn con 3 workers en el puerto 8000.”)*

## 5) Configuración de Nginx (el sitio) y su validación
```bash
sudo cat /etc/nginx/conf.d/dulce_arte.conf
sudo nginx -t
```
*(“Nginx escucha en el puerto 80 y le pasa el tráfico a Gunicorn.”)*

## 6) Configuración principal de Nginx
```bash
sudo cat /etc/nginx/nginx.conf
```

## 7) PostgreSQL — autenticación
```bash
sudo cat /var/lib/pgsql/data/pg_hba.conf | grep -E "^local|^host"
```
*(“Configuré la autenticación con contraseña (scram-sha-256) para que Django conecte.”)*

## 8) Variables de entorno (.env) — OJO: oculta los secretos
```bash
sed -E 's/^(SECRET_KEY|DB_PASSWORD)=.*/\1=***oculto***/' ~/dulce-arte/.env
```
*(“Producción: DEBUG=False, la IP en ALLOWED_HOSTS y las credenciales de la base.”)*

## 9) Dependencias del proyecto
```bash
cat ~/dulce-arte/requirements.txt
```

## 10) Base de datos: las tablas reales creadas
```bash
# lista de bases de datos
sudo -u postgres psql -c "\l"
# tablas dentro de dulcearte_db (pide la contraseña de dulce_user)
psql -h 127.0.0.1 -U dulce_user -d dulcearte_db -c "\dt"
```
*(“Estas son las 16 tablas que creó Django en PostgreSQL con las migraciones.”)*

## 11) Datos cargados (conteos reales)
```bash
python manage.py shell -c "from inventario.models import Insumo,Producto,ProductoInsumo; from pedidos.models import Pedido; from despacho.models import Despacho; from django.contrib.auth.models import Group; print('Insumos:',Insumo.objects.count(),'| Productos:',Producto.objects.count(),'| Recetas BOM:',ProductoInsumo.objects.count(),'| Pedidos:',Pedido.objects.count(),'| Despachos:',Despacho.objects.count(),'| Roles:',[g.name for g in Group.objects.all()])"
```

## 12) Migraciones aplicadas (ORM)
```bash
python manage.py showmigrations inventario pedidos despacho
```
*(“Todas las migraciones aplicadas: los modelos se convirtieron en tablas.”)*

## 13) La app responde públicamente
```bash
curl -I http://3.218.109.138/accounts/login/
```
*(“HTTP 200: la aplicación está pública y funcionando.”)*
También puedes abrir en el navegador: **http://3.218.109.138/**

## 14) Historial de commits (Git)
```bash
git -C ~/dulce-arte log --oneline
```

## 15) Recursos del servidor
```bash
df -h /
free -h
```

---

## ⭐ Si tienes poco tiempo, muestra estos 5 (cubren toda la rúbrica)
```bash
systemctl is-active postgresql gunicorn nginx        # servicios (criterio 5)
psql -h 127.0.0.1 -U dulce_user -d dulcearte_db -c "\dt"   # PostgreSQL con tablas (criterio 1)
python manage.py showmigrations                      # migraciones (criterio 1)
sudo cat /etc/nginx/conf.d/dulce_arte.conf           # despliegue (criterio 5)
curl -I http://3.218.109.138/accounts/login/         # app pública (criterio 5)
```
