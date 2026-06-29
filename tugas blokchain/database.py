CREATE DATABASE medicine_blockchain;

USE medicine_blockchain;

CREATE TABLE users(
id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(100),
email VARCHAR(100),
password VARCHAR(255),
role ENUM(
'user',
'doctor',
'pharmacy'
)
);

CREATE TABLE medicines(
id INT AUTO_INCREMENT PRIMARY KEY,
medicine_name VARCHAR(100),
batch_number VARCHAR(100),
manufacturer VARCHAR(100),
dosage VARCHAR(100),
stock INT,
expiry_date DATE,
alert TEXT
);

CREATE TABLE blockchain(
id INT AUTO_INCREMENT PRIMARY KEY,
medicine_id INT,
hash_value TEXT,
previous_hash TEXT,
timestamp DATETIME
);