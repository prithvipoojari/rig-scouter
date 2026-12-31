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

-- Only exact models belong in these tables. Chipset and GPU family names
-- from a prebuilt listing do not identify a specific board or cooler.
CREATE TABLE IF NOT EXISTS processors (
    cpu VARCHAR PRIMARY KEY,
    source_id VARCHAR NOT NULL REFERENCES sources(source_id),
    socket VARCHAR NOT NULL CHECK (socket IN ('AM5', 'LGA1851'))
);

CREATE TABLE IF NOT EXISTS boards (
    motherboard VARCHAR PRIMARY KEY,
    source_id VARCHAR NOT NULL REFERENCES sources(source_id),
    socket VARCHAR NOT NULL CHECK (socket IN ('AM5', 'LGA1851')),
    memory_type VARCHAR,
    memory_slots INTEGER CHECK (memory_slots > 0),
    board_max_ram_gb INTEGER CHECK (board_max_ram_gb > 0),
    form_factor VARCHAR
);

CREATE TABLE IF NOT EXISTS graphics_cards (
    card VARCHAR PRIMARY KEY,
    source_id VARCHAR NOT NULL REFERENCES sources(source_id),
    length_mm INTEGER CHECK (length_mm > 0),
    recommended_psu_watts INTEGER CHECK (recommended_psu_watts > 0),
    power_connectors VARCHAR
);

CREATE TABLE IF NOT EXISTS chassis (
    case_sku VARCHAR PRIMARY KEY,
    case_model VARCHAR NOT NULL,
    source_id VARCHAR NOT NULL REFERENCES sources(source_id),
    max_gpu_length_mm INTEGER CHECK (max_gpu_length_mm > 0)
);

-- A hypothetical swap never modifies the build that was actually quoted.
CREATE OR REPLACE VIEW cpu_socket_checks AS
SELECT
    c.config_id, c.cpu AS listed_cpu, c.motherboard, p.cpu AS candidate_cpu,
    b.socket AS board_socket, p.socket AS cpu_socket,
    c.spec_source_id, b.source_id AS board_source_id, p.source_id AS cpu_source_id,
    CASE
        WHEN b.socket IS NULL THEN 'insufficient_information'
        WHEN p.socket <> b.socket THEN 'incompatible'
        ELSE 'conditional'
    END AS socket_result
FROM configurations c
CROSS JOIN processors p
LEFT JOIN boards b ON c.motherboard = b.motherboard
WHERE c.system_type = 'desktop';

-- A positive margin only passes the published length limit. Width, height,
-- installed radiators, power leads and mounting position still need review.
CREATE OR REPLACE VIEW gpu_length_checks AS
SELECT
    g.card, t.case_sku, t.case_model, g.length_mm, t.max_gpu_length_mm,
    t.max_gpu_length_mm - g.length_mm AS margin_mm,
    g.source_id AS card_source_id, t.source_id AS case_source_id,
    CASE
        WHEN t.max_gpu_length_mm IS NULL OR g.length_mm IS NULL THEN 'insufficient_information'
        WHEN g.length_mm > t.max_gpu_length_mm THEN 'incompatible'
        ELSE 'conditional'
    END AS length_result
FROM graphics_cards g CROSS JOIN chassis t;
