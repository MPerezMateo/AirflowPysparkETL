-- Customers
CREATE TABLE customers (
    id VARCHAR(20) PRIMARY KEY,
    full_name VARCHAR(100),
    birth_date DATE,
    CHECK (birth_date <= CURRENT_DATE)
);

-- Companies
CREATE TABLE companies (
    cuit VARCHAR(11) PRIMARY KEY,
    name VARCHAR(100),
    is_supplier BOOLEAN DEFAULT FALSE
);

-- Suppliers
CREATE TABLE suppliers (
    id VARCHAR(11) PRIMARY KEY,
    cuit VARCHAR(11) UNIQUE REFERENCES companies(cuit) ON DELETE CASCADE -- However if you delete company, it will be deleted as supplier too
);

-- Products
CREATE TABLE products (
    id VARCHAR(11) PRIMARY KEY,
    name VARCHAR(100),
    description TEXT,
    supplier_cuit VARCHAR(11) REFERENCES suppliers(cuit) ON DELETE SET NULL -- If provider dissapears, may not be good to delete all historic prods
);

-- Catalog
CREATE TABLE catalog (
    id VARCHAR(11) PRIMARY KEY,
    cuit VARCHAR(11) REFERENCES companies(cuit) ON DELETE CASCADE, -- If a company is deleted, its catalog is deleted too
    product_id VARCHAR(11) REFERENCES products(id) ON DELETE RESTRICT, -- But not the products
    price NUMERIC(10,2),
    UNIQUE(cuit, product_id)
);

-- Orders 
CREATE TABLE orders (
    id varchar(11) PRIMARY KEY,
    cuit VARCHAR(11) REFERENCES companies(cuit) ON DELETE NO ACTION, -- Never delete the list of orders just cause clients or companies are deleted
    customer_id VARCHAR(20) REFERENCES customers(id) ON DELETE NO ACTION,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_cost NUMERIC(10,2) DEFAULT 0
);

-- Order Items
CREATE TABLE order_items ( 
    id varchar(11) PRIMARY KEY,
    order_id varchar(11) REFERENCES orders(id) ON DELETE CASCADE, -- If the order is deleted, order items are deleted too
    product_id varchar(11) REFERENCES products(id) ON DELETE RESTRICT, -- but not delete order items cause product is deleted
    quantity INT NOT NULL DEFAULT 1,
    price NUMERIC(10,2) NOT NULL
);