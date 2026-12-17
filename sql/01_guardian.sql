CREATE DATABASE guardian CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE guardian;
CREATE TABLE tutores(
 id INT PRIMARY KEY AUTO_INCREMENT,
 nombre VARCHAR(70) NOT NULL,
 correo VARCHAR(120) NOT NULL UNIQUE
);
CREATE TABLE equipos(
 id INT PRIMARY KEY AUTO_INCREMENT,
 tutor_id INT NOT NULL REFERENCES tutores(id),
 nombre VARCHAR(60) NOT NULL,
 UNIQUE(tutor_id,nombre)
);
CREATE TABLE perfiles(
 id INT PRIMARY KEY AUTO_INCREMENT,
 equipo_id INT NOT NULL REFERENCES equipos(id),
 nombre VARCHAR(60) NOT NULL,
 tipo ENUM('infantil','mayor') NOT NULL,
 UNIQUE(equipo_id,nombre)
);
CREATE TABLE reglas(
 id INT PRIMARY KEY AUTO_INCREMENT,
 perfil_id INT NOT NULL REFERENCES perfiles(id),
 categoria ENUM('apuestas','phishing','estafa','adultos') NOT NULL,
 riesgo ENUM('medio','alto') NOT NULL,
 accion ENUM('advertir','bloquear') NOT NULL,
 UNIQUE(perfil_id,categoria)
);
CREATE TABLE eventos(
 id INT PRIMARY KEY AUTO_INCREMENT,
 perfil_id INT NOT NULL REFERENCES perfiles(id),
 dominio VARCHAR(150) NOT NULL CHECK(dominio LIKE '%.test'),
 fecha DATETIME(6) NOT NULL,
 categoria ENUM('apuestas','phishing','estafa','adultos') NOT NULL,
 riesgo ENUM('medio','alto') NOT NULL,
 accion ENUM('advertir','bloquear') NOT NULL,
 origen ENUM('panel','csv','demo') NOT NULL,
 UNIQUE(perfil_id,dominio,fecha),
 INDEX(fecha)
);
CREATE TABLE alertas(
 evento_id INT PRIMARY KEY REFERENCES eventos(id),
 atendida DATETIME(6) NULL
);
CREATE VIEW v_detalle AS
 SELECT e.*,p.nombre perfil,q.nombre equipo,t.nombre tutor,a.atendida
 FROM eventos e JOIN perfiles p ON p.id=e.perfil_id
 JOIN equipos q ON q.id=p.equipo_id JOIN tutores t ON t.id=q.tutor_id
 LEFT JOIN alertas a ON a.evento_id=e.id;
CREATE VIEW v_tablero AS
 SELECT DATE(fecha) dia,equipo,categoria,riesgo,COUNT(*) total,
 SUM(accion='bloquear') bloqueos,SUM(atendida IS NULL) pendientes
 FROM v_detalle GROUP BY DATE(fecha),equipo,categoria,riesgo;
DELIMITER //

CREATE PROCEDURE registrar(IN perfil INT,IN sitio VARCHAR(150),IN momento DATETIME(6),
 IN clase VARCHAR(20),IN nivel VARCHAR(10),IN decision VARCHAR(12),IN fuente VARCHAR(10))
BEGIN
 INSERT INTO eventos(perfil_id,dominio,fecha,categoria,riesgo,accion,origen)
 VALUES(perfil,sitio,momento,clase,nivel,decision,fuente);
 INSERT INTO alertas(evento_id) VALUES(LAST_INSERT_ID());
END//
CREATE PROCEDURE atender(IN codigo INT)
BEGIN
 UPDATE alertas SET atendida=COALESCE(atendida,NOW(6)) WHERE evento_id=codigo;
END//
DELIMITER ;
INSERT INTO tutores VALUES(1,'Ana Ruiz','ana@example.test');
INSERT INTO equipos VALUES(1,1,'Laptop familiar'),(2,1,'PC de sala');
INSERT INTO perfiles VALUES(1,1,'Leo','infantil'),(2,2,'Rosa','mayor');
INSERT INTO reglas(perfil_id,categoria,riesgo,accion) VALUES
 (1,'apuestas','alto','bloquear'),(1,'adultos','alto','bloquear'),
 (2,'phishing','alto','bloquear'),(2,'estafa','medio','advertir');
START TRANSACTION;
CALL registrar(1,'apuestas.test','2026-12-10 10:00','apuestas','alto','bloquear','demo');
CALL registrar(2,'premio.test','2026-12-11 14:00','estafa','medio','advertir','demo');
CALL registrar(2,'banco-falso.test','2026-12-12 09:00','phishing','alto','bloquear','demo');
CALL registrar(1,'adultos.test','2026-12-13 10:00','adultos','alto','bloquear','demo');
CALL registrar(2,'premio.test','2026-12-14 11:00','estafa','medio','advertir','demo');
CALL registrar(1,'apuestas.test','2026-12-15 17:00','apuestas','alto','bloquear','demo');
CALL atender(1);
COMMIT;
