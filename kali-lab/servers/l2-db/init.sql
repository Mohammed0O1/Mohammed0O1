CREATE DATABASE IF NOT EXISTS shop;
USE shop;
CREATE TABLE IF NOT EXISTS users (id INT PRIMARY KEY AUTO_INCREMENT, username VARCHAR(50), password CHAR(32));
INSERT INTO users (username,password) VALUES ('admin',MD5('Passw0rd!')),('sara',MD5('sara2024')),('khaled',MD5('welcome1'));
CREATE TABLE IF NOT EXISTS secrets (id INT, note VARCHAR(200));
INSERT INTO secrets VALUES (1,'LAB{L2_db_flag_sqli_data_theft}'),(2,'ملف النسخ الاحتياطي على files: smb://10.20.20.40/backup');
CREATE USER IF NOT EXISTS 'webapp'@'%' IDENTIFIED BY 'webpass';
GRANT ALL ON shop.* TO 'webapp'@'%';   -- ضعف: صلاحيات واسعة لتطبيق الويب
GRANT FILE ON *.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
