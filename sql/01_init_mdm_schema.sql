CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE TABLE IF NOT EXISTS master_sugar_mills(
    entity_id SERIAL PRIMARY KEY ,
    canonical_name varchar (255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
CREATE TABLE IF NOT EXISTS sugar_mill_aliases(
    alias_id SERIAL PRIMARY KEY,
    cleaned_alias varchar(255) UNIQUE NOT NULL,
    entity_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_master_mill FOREIGN KEY (entity_id) REFERENCES master_sugar_mills(entity-id) ON DELETE CASCADE 
    );
    CREATE INDEX IF NOT EXISTS idx_cleaned_alias ON sugar_mill_aliases;

    