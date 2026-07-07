CREATE DATABASE IF NOT EXISTS training_center_db;

USE training_center_db;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE
);

DELETE FROM students WHERE id IN (1, 2, 3);

INSERT INTO students (id, full_name, email) VALUES
(1, 'Nguyen Van A', 'vana@gmail.com'),
(2, 'Tran Thi B', 'thib@gmail.com'),
(3, 'Le Van C', 'vanc@gmail.com');

SELECT * FROM students; 
