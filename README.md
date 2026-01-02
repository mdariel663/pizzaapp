# PizzaApp - Sistema de Gestión de Pizzería

Aplicación de gestión de pizzería con arquitectura cliente-servidor separada aplicando principios SOLID.

## Arquitectura

El proyecto está organizado siguiendo principios SOLID:

- **S (Single Responsibility)**: Cada módulo tiene una única responsabilidad
- **O (Open/Closed)**: Sistema de despacho de métodos extensible mediante registro
- **L (Liskov Substitution)**: Uso de interfaces abstractas para transportes
- **I (Interface Segregation)**: Interfaces específicas para cada servicio
- **D (Dependency Inversion)**: Inyección de dependencias en servicios

## Estructura de Directorios

```
pizzaapp/
├── server/           # Implementación del servidor
│   ├── impl/         # Implementación concreta
│   ├── interfaces/   # Interfaces de servicios
│   └── main.py       # Entry point del servidor
├── client/           # Implementación del cliente
│   ├── services/     # Clientes RPC
│   ├── presenters/   # Facade para UI
│   └── main.py       # Entry point del cliente
├── domain/           # Lógica de dominio (DDD)
│   ├── entities/     # Entidades de dominio
│   └── repositories/ # Interfaces de repositorios
├── infrastructure/    # Implementación de infraestructura
│   └── repositories/ # Repositorios concretos (SQLite)
├── application/      # Servicios de aplicación
│   └── services/     # Casos de uso
├── shared/           # Código compartido
│   └── interfaces/   # Interfaces de transporte
└── main.py           # Entry point principal (compatibilidad)
```

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

### Modo servidor independiente

```bash
python main.py server --host 127.0.0.1 --port 6000
```

O directamente:
```bash
python -m server.main --host 127.0.0.1 --port 6000
```

### Modo cliente independiente

```bash
python main.py client --host 127.0.0.1 --port 6000
```

Con transporte local (para pruebas):
```bash
python main.py client --local
```

O directamente:
```bash
python -m client.main --host 127.0.0.1 --port 6000
```

### Modo combinado (servidor + cliente)

```bash
python main.py all --port 6000
```

### Modo legacy (compatibilidad)

```bash
python main.py -p 6000
```

## Desarrollando

### Agregar nuevos servicios

1. Crear interfaz en `server/interfaces/`
2. Implementar servicio en `application/services/`
3. Crear adapter RPC en `server/impl/services.py`
4. Crear cliente RPC en `client/services/`
5. Registrar en el dispatcher del servidor

### Patrón Command (Dispatcher)

El servidor usa un despachador de métodos que permite agregar nuevas acciones sin modificar el código existente:

```python
self._dispatcher.register_service('product', self.product_service, [
    'add', 'get_all', 'get_by_name', 'update', 'delete', 'update_stock', 'get_by_id'
])
```

### Inyección de Dependencias

Los servicios aceptan implementaciones alternativas vía constructor:

```python
server = RPCServerImpl(
    db_path='pizzeria.db',
    product_service=custom_product_service,
    unit_service=custom_unit_service
)
```

## Testing

Para pruebas sin servidor, usa el modo local:

```bash
python -m client.main --local
```

Esto crea una base de datos en memoria y ejecuta todo en proceso.

## Configuración

La base de datos se configura automáticamente en `modules/config.py`.

Por defecto usa `pizzeria.db` en el directorio raíz.
