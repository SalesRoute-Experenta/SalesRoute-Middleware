# Configuración de Salesforce para el NUGO Standard Middleware

Metadata que necesita una org de Salesforce para las **solicitudes** (Case) y los permisos del usuario de integración. Se construyó y probó en la sandbox `experenta--nugostndrd` el 2026-12-09. Contrato: `Claude outputs/CONTRATO-app-solicitudes-v1.md`, sección 5.

## Contenido

| Ruta | Qué es | ¿Se despliega? |
|---|---|---|
| `force-app/.../objects/Case/fields/UUID__c` | Campo `Case.UUID__c` (texto de 36, External ID y Unique) | Sí |
| `force-app/.../objects/Case/businessProcesses/Solicitudes_NUGO` | Proceso de soporte: New (por defecto), In Progress, Aprobada, Rechazada | Sí |
| `force-app/.../objects/Case/recordTypes/Solicitud_NUGO` | Tipo de registro «Solicitud NUGO» con ese proceso. Origin por defecto App NUGO y los 3 tipos de solicitud | Sí |
| `force-app/.../objects/Case/listViews/Solicitudes_NUGO_abiertas` | Vista para la oficina: origen App NUGO y sin cerrar | Sí |
| `force-app/.../permissionsets/NUGO_Middleware` | Permisos del usuario de integración: objetos, 200+ campos, «Access Activities» y visibilidad del tipo de registro | Sí, **solo si** el usuario de integración no es administrador |
| `referencia/standardValueSets/` | Listas estándar `CaseOrigin`, `CaseType` y `CaseStatus`, tal como quedaron en la sandbox | **No.** Solo como referencia (ver el paso 1) |
| `herramientas/` | Scripts que generaron el conjunto de permisos | No |

## Pasos para pasar a producción

El orden importa: el proceso y el tipo de registro dependen de los valores de lista.

1. **A mano en Setup de producción, primero.** Agregar los valores de las listas estándar de Case:
   - `Case Origin`: **App NUGO**.
   - `Case Type`: **Cambio de datos**, **Cambio de ubicación** e **Inactivar cliente**.
   - `Case Status`: **Aprobada** y **Rechazada**, las dos con «Closed» marcado.

   No se despliegan desde `referencia/`: un deploy de `StandardValueSet` **reemplaza la lista completa** y desactivaría los valores que producción tenga y la sandbox no. Los change sets tampoco las llevan.
2. **Revisar el acceso por defecto de Case** (Sharing Settings). La oficina debe poder editar y cerrar casos cuyo dueño es un vendedor. En la sandbox está en «Public Read/Write/Transfer».
3. **Desplegar `force-app/`.** Con el CLI, autenticado en producción con otro alias:
   ```
   sf project deploy start --target-org <alias-produccion> --source-dir force-app --dry-run
   sf project deploy start --target-org <alias-produccion> --source-dir force-app
   ```
   La alternativa es armar un change set en la sandbox con los mismos componentes. Si el usuario de integración de producción es administrador (hoy es Jorge Lanza), se puede omitir `NUGO_Middleware`.
4. **Permisos de los vendedores.** Cada usuario vendedor necesita leer Case, para poder ser dueño de un caso.
5. **Secreto del tenant en AWS** (`nugo/credentials/<tenant>`): agregar `"solicitudes_tipo_registro": "Solicitud_NUGO"`.
6. **Probar** con el usuario de Cognito del tenant: crear una solicitud de cada tipo y revisarlas en la vista «Solicitudes NUGO abiertas».

Antes de tocar producción se necesita la aprobación de Jorge (nivel ALTO, normas de uso de IA de Experenta).

## Regenerar el conjunto de permisos

```
python herramientas/describe.py <alias> Account Order OrderItem Lead Event Case Product2 Pricebook2 PricebookEntry Modulo__c Promocion__c Promocion_lista_precios__c Marca__c PromoAccion__c PromoCondicion__c
python herramientas/gen.py
```

- `usados.txt` es la lista de campos estándar que usa `adapters/salesforce.py`.
- `skip.txt` son los campos que Salesforce no acepta sueltos, como los componentes de dirección y de geolocalización. En su lugar se usan los campos compuestos.
- Con la licencia Salesforce Integration, **«Access Activities» (`ActivitiesAccess`) es obligatorio** para que Event funcione. «View All Activities» no lo permite la licencia.
- **«Activar pedidos» (`ActivateOrder`) es obligatorio** para `POST /pedidos`: sin él, Salesforce rechaza el paso a `Activated` con `FAILED_ACTIVATION` y la app recibe `502 Error del CRM: 400`.
