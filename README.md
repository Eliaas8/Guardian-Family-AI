# Guardian Family AI

Proyecto de Base de Datos II de Elias Villa, Eduardo Fernandes y Alexis Luo. La simulación clasifica dominios ficticios de una familia y registra los intentos riesgosos en MariaDB. No intercepta navegación real.

## Inicio en Windows

Para una instalación nueva, abre Docker Desktop con contenedores Linux y PowerShell en la carpeta de compose.yaml. Necesitas Python 3.12 y los puertos locales 3307 y 5000 libres.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe configurar.py
    docker compose up -d --wait
    docker compose ps
    .\.venv\Scripts\python.exe app.py

Abre http://127.0.0.1:5000 y usa el valor TOKEN de .env. Para arrancar de nuevo basta con las últimas tres instrucciones. Detén Flask con Ctrl+C y ejecuta docker compose stop. Conserva el volumen y las claves locales. Los scripts de sql se cargan automáticamente en el primer inicio de una base vacía.

Si ya tienes el entorno de la exposición, usa su carpeta original. Compose usa el nombre de carpeta para identificar el proyecto. No levantes dos copias en el mismo puerto. Un clon nuevo comienza con seis eventos y no contiene el volumen ni las claves de la demostración.

## Demostración

1. Selecciona Leo y escuela.test. Los totales se mantienen. Prueba apuestas.test, verifica el incremento y atiende la alerta.
2. Desde otra terminal ejecuta dos veces el ETL. Primero inserta cinco filas y luego cero sobre el CSV original.

       .\.venv\Scripts\python.exe etl.py

3. Abre tableau/Guardian_Visual.twb en Tableau Desktop con el controlador MariaDB ODBC de 64 bits. Usa 127.0.0.1, puerto 3307, usuario lector y BI_CLAVE. Conserva En tiempo real. Tras una visita, actualiza la fuente guardian.v_tablero.
4. Para comprobar directamente los registros, entra con DB_CLAVE y pega en MariaDB las consultas de sql/verificar.txt.

       docker compose exec db mariadb -u guardian_app -p guardian

## Pruebas y entregables

Con Node.js y npm instalados, ejecuta la colección de Postman con Newman. Reserva la regla adultos de Rosa para esta prueba. Cada ejecución correcta deja una visita con su alerta atendida. Los reportes nuevos se guardan aparte de los entregados.

    New-Item -ItemType Directory -Force evidencias
    npm install -g newman newman-reporter-htmlextra
    $token = ((Get-Content .env | Where-Object { $_ -like 'TOKEN=*' }) -split '=')[1]
    newman run pruebas/Guardian.postman_collection.json --env-var "token=$token" -r "cli,htmlextra" --reporter-htmlextra-export evidencias/Newman.html --reporter-htmlextra-omitHeaders

Para JMeter 5.6.3 con Java 8 o superior, ajusta la ruta si lo extrajiste fuera de Descargas.

    $jm = "$env:USERPROFILE\Downloads\apache-jmeter-5.6.3\bin\jmeter.bat"
    .\pruebas\carga.ps1 -JMeter $jm

Abre los HTML localmente tras descargar toda la carpeta. El reporte de Newman utiliza recursos web externos.

- [Informe con manual](docs/Guardian_BDII.pdf)
- [Modelo relacional](docs/DER.png)
- [Tableau](tableau/Guardian_Visual.twb)
- [Resultados de Postman](informes/Reporte_Postman.html)
- [Resultados de JMeter](informes/JMeter/html/index.html) y [muestras](informes/JMeter/datos.jtl)
