CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    customer_name VARCHAR(100),
    customer_segment VARCHAR(20),
    customer_signup_date DATE,
    customer_home_city VARCHAR(50),
    customer_loyalty_tier VARCHAR(20)
);

CREATE TABLE properties (
    property_id INT PRIMARY KEY,
    property_name VARCHAR(100),
    property_city VARCHAR(50),
    property_star_rating DECIMAL(2,1),
    property_type VARCHAR(50),
    property_total_rooms INT,
    UNIQUE(property_name, property_city)
);

CREATE TABLE bookings (
    booking_id INT PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    property_id INT REFERENCES properties(property_id),
    booking_date DATE,
    checkin_date DATE,
    checkout_date DATE,
    room_type VARCHAR(20),
    num_rooms INT,
    booking_channel VARCHAR(50),
    adr DECIMAL(10,2),
    discount_amount DECIMAL(10,2),
    total_amount DECIMAL(12,2),
    booking_status VARCHAR(20),
    CHECK (checkout_date > checkin_date)
);

CREATE INDEX idx_customer
ON bookings(customer_id);