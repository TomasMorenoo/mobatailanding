# CLAUDE.md — mobataihome

## Qué es este proyecto

Landing page pública de **MOBATAI** (`mobatai.com`).

MOBATAI es un SaaS multi-tenant para trabajadores independientes y pequeñas empresas. Permite gestionar clientes, visitas, cobros mensuales, stock y más. El sistema en sí vive en `/mnt/c/Users/Moren/Desktop/Programas/mobatai` y está deployado en `system.mobatai.com`.

## Objetivo de esta landing

- Presentar el producto y sus planes
- Permitir el registro de nuevos negocios
- Integrar una **pasarela de pagos** para suscripciones (pendiente)

## Estado actual

App Flask propia (`app.py`, `templates/`, `static/landing.css`). Repo separado del sistema: se conecta solo por API.

- Planes, precios y prueba: `GET {SISTEMA_API_URL}/cuenta/api/planes` desde el servidor, cacheado 5 min. Si falla, muestra aviso.
- Registro (`/registro`) y botones de baja/arrepentimiento: el navegador postea directo al sistema (CORS).
- `/admin` + `config.json`: WhatsApp, negocios activos y texto de ahorro anual (token `ADMIN_TOKEN`).

El sitio está containerizado con Docker (`Dockerfile` + `docker-compose.yml`) y deployado en `mobatai.com` via Nginx Proxy Manager en el VPS `66.97.38.2`.

## Pendiente

- [ ] Integrar pasarela de pagos para los planes (MercadoPago o Stripe)
- [ ] Conectar el registro con el backend de `system.mobatai.com`
- [ ] SEO básico (meta tags, og:image)

## Stack

Flask + Jinja + gunicorn. JS vanilla. Bootstrap Icons + Google Fonts (Inter).

Local: `SISTEMA_URL=http://localhost:5001 python app.py` (puerto 5010). Agregar el origen local a `CORS_ORIGINS` del sistema.

## Deploy

VPS: `66.97.38.2`, acceso SSH puerto `5598`, usuario `tomas`.
Archivos en `/vps/clientes/mobataihome/` (o similar).
Dominio: `mobatai.com` → proxy NPM → puerto del contenedor.

## Desarrollador

Tomás Moreno Bauer — morenobauer10@gmail.com
