-- Tables and validity rules (ADR 0010).
-- Wrong data is rejected at load time instead of producing wrong costs silently.
--
-- Conventions (ADR 0005): pack_price is VAT-excluded, menu_price is VAT-included.
-- waste_pct must be < 1 because unit costs divide by (1 - waste_pct).

CREATE TABLE ingredients (
    id          VARCHAR PRIMARY KEY,
    name        VARCHAR NOT NULL,
    unit        VARCHAR NOT NULL CHECK (unit IN ('g', 'ml', 'pz')),
    supplier    VARCHAR,
    pack_price  DOUBLE  NOT NULL CHECK (pack_price > 0),
    pack_size   DOUBLE  NOT NULL CHECK (pack_size > 0),
    waste_pct   DOUBLE  NOT NULL CHECK (waste_pct >= 0 AND waste_pct < 1)
);

-- In-house semi-finished products (dough balls, sauce) with their yield.
CREATE TABLE preparations (
    id          VARCHAR PRIMARY KEY,
    name        VARCHAR NOT NULL,
    yield_qty   DOUBLE  NOT NULL CHECK (yield_qty > 0),
    yield_unit  VARCHAR NOT NULL CHECK (yield_unit IN ('g', 'ml', 'pz')),
    waste_pct   DOUBLE  NOT NULL CHECK (waste_pct >= 0 AND waste_pct < 1)
);

-- A preparation is made of ingredients and/or other preparations (ADR 0012).
-- Exactly one of ingredient_id / sub_preparation_id is filled in each row.
-- Cycles and nesting deeper than 5 levels are checked after loading (db.py).
CREATE TABLE preparation_items (
    preparation_id      VARCHAR NOT NULL REFERENCES preparations (id),
    ingredient_id       VARCHAR REFERENCES ingredients (id),
    sub_preparation_id  VARCHAR REFERENCES preparations (id),
    qty                 DOUBLE  NOT NULL CHECK (qty > 0),
    CHECK ((ingredient_id IS NULL) <> (sub_preparation_id IS NULL))
);

-- The pizzas on the menu.
CREATE TABLE recipes (
    id          VARCHAR PRIMARY KEY,
    name        VARCHAR NOT NULL,
    category    VARCHAR,
    menu_price  DOUBLE  NOT NULL CHECK (menu_price > 0)
);

-- Exactly one of ingredient_id / preparation_id is filled in each row (ADR 0002).
CREATE TABLE recipe_items (
    recipe_id       VARCHAR NOT NULL REFERENCES recipes (id),
    ingredient_id   VARCHAR REFERENCES ingredients (id),
    preparation_id  VARCHAR REFERENCES preparations (id),
    qty             DOUBLE  NOT NULL CHECK (qty > 0),
    CHECK ((ingredient_id IS NULL) <> (preparation_id IS NULL))
);

-- Business parameters (ADR 0013): exactly one row, changed with UPDATE settings SET ...
CREATE TABLE settings (
    id                   INTEGER PRIMARY KEY CHECK (id = 1),
    -- VAT included in menu prices (10% for restaurants in Italy, ADR 0005)
    vat_rate             DOUBLE NOT NULL CHECK (vat_rate >= 0 AND vat_rate < 1),
    -- Food cost % above which a pizza is flagged (ADR 0006)
    food_cost_threshold  DOUBLE NOT NULL CHECK (food_cost_threshold > 0 AND food_cost_threshold < 1),
    -- Food cost % the suggested menu price brings a flagged pizza back to
    food_cost_target     DOUBLE NOT NULL CHECK (food_cost_target > 0 AND food_cost_target < 1),
    -- Suggested menu prices are rounded UP to a multiple of this amount (€)
    price_rounding       DOUBLE NOT NULL CHECK (price_rounding > 0),
    -- Menu engineering (ADR 0014): popular if share >= (1 / pizzas on menu) x factor
    popularity_factor    DOUBLE NOT NULL CHECK (popularity_factor > 0 AND popularity_factor <= 1),
    -- Analysis period for sales, inclusive; NULL = no limit on that side
    period_start         DATE,
    period_end           DATE,
    CHECK (period_start IS NULL OR period_end IS NULL OR period_start <= period_end)
);

INSERT INTO settings VALUES (1, 0.10, 0.25, 0.25, 0.50, 0.70, NULL, NULL);

CREATE TABLE sales (
    date       DATE    NOT NULL,
    recipe_id  VARCHAR NOT NULL REFERENCES recipes (id),
    qty_sold   INTEGER NOT NULL CHECK (qty_sold >= 0),
    PRIMARY KEY (date, recipe_id)
);


-- What-if simulator (ADR 0015). Always empty outside a simulation: the dashboard fills
-- them inside a transaction and rolls it back.
CREATE TABLE ingredient_price_changes (
    ingredient_id  VARCHAR PRIMARY KEY REFERENCES ingredients (id),
    -- +0.15 = +15%; a price cannot drop by 100% or more
    pct_change     DOUBLE NOT NULL CHECK (pct_change > -1)
);

CREATE TABLE menu_price_changes (
    recipe_id       VARCHAR PRIMARY KEY REFERENCES recipes (id),
    new_menu_price  DOUBLE NOT NULL CHECK (new_menu_price > 0)
);
