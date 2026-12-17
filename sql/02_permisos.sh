#!/bin/sh
mariadb --protocol=socket -uroot -p"$MARIADB_ROOT_PASSWORD" <<SQL
CREATE USER 'guardian_app'@'%' IDENTIFIED BY '$DB_CLAVE';
CREATE USER 'lector'@'%' IDENTIFIED BY '$BI_CLAVE';
GRANT SELECT, EXECUTE ON guardian.* TO 'guardian_app'@'%';
GRANT INSERT, UPDATE, DELETE ON guardian.reglas TO 'guardian_app'@'%';
GRANT SELECT ON guardian.v_tablero TO 'lector'@'%';
SQL
