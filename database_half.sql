-- Lost and Found Management System 
CREATE DATABASE IF NOT EXISTS reclaim_half_db;
USE reclaim_half_db;

-- Drop tables if they exist
DROP TABLE IF EXISTS found_item;
DROP TABLE IF EXISTS lost_item;
DROP TABLE IF EXISTS category;
DROP TABLE IF EXISTS user;

-- Users Table
CREATE TABLE user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(20) DEFAULT 'user'
);

-- Category Table
CREATE TABLE category (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
);

-- Lost Item Table
CREATE TABLE lost_item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    category_id INT,
    location_lost VARCHAR(100),
    date_lost DATE,
    contact_info VARCHAR(100),
    FOREIGN KEY (category_id) REFERENCES category(id)
);

-- Found Item Table
CREATE TABLE found_item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    category_id INT,
    location_found VARCHAR(100),
    date_found DATE,
    contact_info VARCHAR(100),
    FOREIGN KEY (category_id) REFERENCES category(id)
);

-- Insert Sample Data
INSERT INTO user (full_name, email, phone, role) VALUES
('Admin User', 'admin@lostfound.com', '9876543210', 'admin'),
('John Doe', 'john@example.com', '9123456780', 'user');

INSERT INTO category (name) VALUES
('Electronics'), ('Bags'), ('Books'), ('Keys'), ('Clothing');

INSERT INTO lost_item (title, description, category_id, location_lost, date_lost, contact_info)
VALUES
('Lost iPhone', 'Black iPhone lost near cafeteria', 1, 'Cafeteria', '2024-03-10', 'john@example.com');

INSERT INTO found_item (title, description, category_id, location_found, date_found, contact_info)
VALUES
('Found Backpack', 'Blue backpack found in library', 2, 'Library', '2024-03-11', 'admin@lostfound.com');

SELECT 'Simplified database setup completed successfully!' AS Status;
