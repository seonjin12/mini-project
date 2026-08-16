DROP TABLE IF EXISTS stores;
DROP TABLE IF EXISTS population;
DROP TABLE IF EXISTS business_stats;

CREATE TABLE stores (
    store_id VARCHAR(50) PRIMARY KEY,
    store_name VARCHAR(255) NOT NULL,
    branch_name VARCHAR(255),
    industry_middle_name VARCHAR(100),
    adstrd_code VARCHAR(20) NOT NULL,
    adstrd_name VARCHAR(50),
    longitude DECIMAL(10, 7),
    latitude DECIMAL(10, 7),
    INDEX idx_stores_adstrd (adstrd_code),
    INDEX idx_stores_industry (industry_middle_name)
);


CREATE TABLE population (
    adstrd_code VARCHAR(20) PRIMARY KEY,
    adstrd_name VARCHAR(50),
    total_pop INT,
    pop_2030 INT,
    pop_over60 INT
);


CREATE TABLE business_stats (
    adstrd_code VARCHAR(20) PRIMARY KEY,
    adstrd_name VARCHAR(50),
    total_biz INT,
    corp_biz INT,
    private_biz INT,    
    total_workers INT
);