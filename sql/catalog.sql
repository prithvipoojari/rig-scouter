-- Each source is one visit to a canonical public page on a UTC date.
CREATE TABLE IF NOT EXISTS sources (
    source_id VARCHAR PRIMARY KEY,
    publisher VARCHAR NOT NULL,
    url VARCHAR NOT NULL,
    accessed_on DATE NOT NULL,
    UNIQUE (url, accessed_on)
);

-- A manufacturer can reuse a model name or even revise a SKU.
CREATE TABLE IF NOT EXISTS configurations (
    config_id VARCHAR PRIMARY KEY,
    spec_source_id VARCHAR NOT NULL REFERENCES sources(source_id),
    manufacturer VARCHAR NOT NULL,
    lineup VARCHAR NOT NULL,
    model VARCHAR NOT NULL,
    sku VARCHAR NOT NULL,
    revision INTEGER NOT NULL CHECK (revision > 0),
    system_type VARCHAR NOT NULL CHECK (system_type IN ('desktop', 'laptop')),
    cpu VARCHAR NOT NULL,
    gpu VARCHAR NOT NULL,
    ram_gb INTEGER NOT NULL CHECK (ram_gb > 0),
    ram_detail VARCHAR,
    storage_gb INTEGER NOT NULL CHECK (storage_gb > 0),
    storage_detail VARCHAR,
    motherboard VARCHAR,
    psu_watts INTEGER CHECK (psu_watts > 0),
    cooling VARCHAR,
    warranty_months INTEGER CHECK (warranty_months >= 0),
    UNIQUE (manufacturer, sku, revision)
);

-- Prices and stock describe an observation, never the identity of a system.
CREATE TABLE IF NOT EXISTS offers (
    source_id VARCHAR NOT NULL REFERENCES sources(source_id),
    config_id VARCHAR NOT NULL REFERENCES configurations(config_id),
    seller VARCHAR NOT NULL,
    market VARCHAR NOT NULL CHECK (regexp_full_match(market, '[A-Z]{2}')),
    currency VARCHAR NOT NULL CHECK (currency IN ('USD', 'CAD', 'GBP', 'EUR')),
    terms VARCHAR NOT NULL,
    stock VARCHAR NOT NULL CHECK (stock IN ('in_stock', 'out_of_stock', 'preorder', 'unknown')),
    price_cents BIGINT NOT NULL CHECK (price_cents > 0),
    regular_price_cents BIGINT CHECK (regular_price_cents >= price_cents),
    PRIMARY KEY (source_id, config_id, seller, market, currency, terms)
);

CREATE VIEW IF NOT EXISTS offer_history AS
SELECT
    o.*, s.accessed_on AS captured_on, s.url AS offer_url,
    c.manufacturer, c.lineup, c.model, c.sku, c.revision, c.spec_source_id
FROM offers AS o
JOIN sources AS s ON s.source_id = o.source_id
JOIN configurations AS c ON c.config_id = o.config_id;
