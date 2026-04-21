# HelpDesk - Sistema de Soporte Técnico
**Equipo:** Alejandro Torres  
**Dominio:** Dominio 4 — Sistema de Soporte Técnico  
**Fecha:** Abril 2026

---

## ¿Qué problema resuelve?
HelpDesk es un sistema que permite a los clientes de TechNova Solutions reportar problemas técnicos mediante tickets de soporte. Cada ticket se rastrea desde su apertura hasta su resolución, asignándolo a técnicos especializados según la prioridad del problema y manteniendo un registro completo del estado de cada caso.

---

## Estructura de la Base de Datos
| Tabla | Descripción | Relación |
|-------|-------------|----------|
| clientes | Almacena los usuarios que reportan problemas | Un cliente puede tener muchos tickets |
| tecnicos | Almacena el personal técnico de soporte | Un técnico puede tener muchos tickets asignados |
| tickets | Registra los problemas reportados con su estado y prioridad | Pertenece a un cliente (FK cliente_id), opcionalmente asignado a un técnico (FK tecnico_id) |

---

## Rutas de la API
| Método | Ruta | Qué hace |
|--------|------|----------|
| GET | / | Interfaz principal HTML con dashboard y sidebar |
| POST | /tickets | Crea un nuevo ticket y notifica al área técnica (tarea pesada) |
| GET | /tickets | Consulta tickets abiertos ordenados por prioridad |
| POST | /tickets/\<id\>/asignar | Asigna un ticket a un técnico |
| POST | /tickets/\<id\>/estado | Actualiza el estado de un ticket |
| GET | /tecnicos | Lista todos los técnicos registrados |
| POST | /tecnicos | Registra un nuevo técnico |
| GET | /clientes | Lista todos los clientes registrados |
| POST | /clientes | Registra un nuevo cliente |

---

## ¿Cuál es la tarea pesada y por qué bloquea el sistema?
La tarea pesada se encuentra en la ruta `POST /tickets`. Después de guardar el ticket en la base de datos, se ejecuta un `time.sleep(5)` que simula el envío de una alerta al equipo técnico (como sería enviar un email o un mensaje a Slack en un sistema real).

Este sleep bloquea el hilo principal de Flask durante 5 segundos. Esto significa que si llegan múltiples solicitudes de creación de tickets al mismo tiempo, cada una tiene que esperar su turno — la segunda solicitud no empieza a procesarse hasta que la primera termine sus 5 segundos. En un escenario con 10 usuarios simultáneos, el último esperaría aproximadamente 50 segundos. En producción esto se resolvería con tareas asíncronas usando herramientas como Celery o colas de mensajes.

---

## Cómo levantar el proyecto
```bash
# 1. Clonar el repositorio
git clone https://github.com/ALEJANDROCT777/Alejandro-Torres-Tickets.git

# 2. Crear las tablas en RDS
mysql -h db-actividades.cyj76vqn9cty.us-east-1.rds.amazonaws.com -u admin -p < schema.sql

# 3. Construir la imagen
docker build -t soporte-app .

# 4. Correr el contenedor
docker run -d -p 5000:5000 \
  -e DB_HOST=db-actividades.cyj76vqn9cty.us-east-1.rds.amazonaws.com \
  -e DB_USER=admin \
  -e DB_PASSWORD=TU_PASSWORD \
  -e DB_NAME=soportetecnico_db \
  --name helpdesk-app \
  soporte-app

# 5. Abrir en navegador
http://IP_EC2:5000
```

---

## Decisiones técnicas
La base de datos se diseñó con tres tablas separadas (clientes, técnicos y tickets) para mantener la normalización y evitar duplicación de datos. La prioridad se almacena como entero (1, 2, 3) para facilitar el ordenamiento con `ORDER BY prioridad ASC`, donde 1 (Alta) aparece primero. El campo `tecnico_id` es nullable porque un ticket inicia sin técnico asignado y se llena cuando se usa la ruta de asignación. Todas las rutas implementan manejo de errores con bloques try/except y un finally que cierra la conexión a la base de datos para evitar conexiones huérfanas. Las consultas SQL utilizan parámetros `%s` en lugar de concatenación de strings para prevenir inyección SQL. Las credenciales de la base de datos se manejan exclusivamente a través de variables de entorno con `os.environ.get()`, nunca están escritas en el código fuente.
