# Observabilidad y Monitorización con Docker, Prometheus, Grafana y ELK Stack

Arquitectura contenerizada de monitorización de métricas y centralización de logs aplicada a una aplicación web en **Python (Flask)** dentro de la asignatura **Ciberseguridad en Desarrollo (OCY1102)**.

## Arquitectura del Sistema

Los servicios se comunican a través de la red compartida `monitor-net`:

- **Flask App (`flask-app`, puerto `5000`):** Expone `/metrics` para Prometheus, atiende `/hello` y `/error`, y envía eventos estructurados en formato JSON hacia Logstash.
- **Prometheus (`prometheus`, puerto `9090`):** Recolecta métricas cada `15s` desde `localhost:9090` y `flask-app:5000`.
- **Grafana (`grafana`, puerto `3000`):** Conecta con Prometheus (`http://prometheus:9090`) para visualizar disponibilidad (`up`) y tasa de peticiones HTTP (`rate(http_requests_total[5m])`).
- **ELK Stack (`elasticsearch` `9200`, `logstash` `5044`, `kibana` `5601`):** Logstash recibe los logs por HTTP en el puerto `5044`, los indexa diariamente en Elasticsearch (`logstash-flask-YYYY.MM.DD`) y Kibana permite explorarlos y filtrarlos (`level: "ERROR"`).

## Decisiones de Configuración

- **Puerto `5044` en Logstash:** Se cambió el puerto de ingesta HTTP de Logstash de `5000` a `5044` para evitar conflictos con el servicio Flask (`5000`).
- **Red compartida `monitor-net`:** Permite la resolución por nombre de servicio entre contenedores (`flask-app`, `prometheus`, `logstash`, `elasticsearch`) en lugar de depender de `localhost`.
- **Instrumentación en `app.py`:** Incluye contadores y resúmenes con `prometheus_client` y envío de logs estructurados (`timestamp`, `level`, `service`, `message`) hacia Logstash.

## Estructura del Proyecto

```text
.
├── app.py
├── Dockerfile
├── docker-compose.yml
├── docker-compose-elk.yml
├── prometheus.yml
├── logstash.conf
├── .gitignore
└── README.md
```

## Despliegue Rápido

1. Levantar la red, Flask, Prometheus y Grafana:

```bash
docker compose up -d --build
```

2. Levantar ELK Stack conectado a `monitor-net`:

```bash
docker compose -f docker-compose-elk.yml up -d
```

3. Generar tráfico de prueba para métricas y logs:

```bash
curl -s "http://localhost:5000/hello?name=Developer"
curl -s "http://localhost:5000/error"
```

## Accesos Locales

- **Flask App:** `http://localhost:5000/hello` y `http://localhost:5000/metrics`
- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000`
- **Kibana:** `http://localhost:5601`

## Consideraciones de Seguridad para Producción

Este entorno está configurado para pruebas locales. Antes de llevarlo a producción se recomienda:

- Habilitar autenticación y TLS (**X-Pack Security**) en Elasticsearch y Kibana.
- Cambiar las credenciales por defecto de Grafana y gestionar secretos mediante variables de entorno o gestores de secretos.
- Ejecutar la aplicación Flask con un servidor WSGI (como Gunicorn) y `debug=False`.
- Configurar alertas en Grafana o Alertmanager y políticas de retención/ILM de datos.