-- Cost calculations, built in steps (ADR 0010):
--   ingredient_unit_cost -> preparation_tree -> preparation_unit_cost
--   -> recipe_cost_lines -> recipe_cost
-- Values are kept at full precision; round only when displaying them.

-- € per unit (g, ml, pz) of each ingredient, waste included.
CREATE VIEW ingredient_unit_cost AS
SELECT
    id AS ingredient_id,
    name,
    unit,
    pack_price / pack_size / (1 - waste_pct) AS unit_cost
FROM ingredients;


-- Every preparation expanded into the preparations it contains, at any depth (ADR 0012).
--
-- One row per (root preparation, preparation reached from it). `multiplier` is how many
-- "batches" of that preparation go into ONE unit of the root (one dough ball, one gram
-- of sauce). A batch is yield_qty * (1 - waste_pct) usable units, so:
--   root:   multiplier = 1 / (yield * (1 - waste))
--   child:  multiplier = parent multiplier * qty used / (child yield * (1 - child waste))
-- The cost of one unit of the root is then the sum, over every row, of
-- multiplier * (cost of that preparation's raw ingredients for one batch).
--
-- The recursion stops at a cycle (a preparation already in the path) and after level 5;
-- `preparation_tree_errors` reports both, and db.py rejects the data.
CREATE VIEW preparation_tree AS
WITH RECURSIVE tree (root_id, node_id, depth, path, multiplier, is_cycle) AS (
    SELECT
        p.id,
        p.id,
        1,
        [p.id],
        1 / (p.yield_qty * (1 - p.waste_pct)),
        false
    FROM preparations AS p

    UNION ALL

    SELECT
        t.root_id,
        pi.sub_preparation_id,
        t.depth + 1,
        list_append(t.path, pi.sub_preparation_id),
        t.multiplier * pi.qty / (child.yield_qty * (1 - child.waste_pct)),
        list_contains(t.path, pi.sub_preparation_id)
    FROM tree AS t
    JOIN preparation_items AS pi
        ON pi.preparation_id = t.node_id AND pi.sub_preparation_id IS NOT NULL
    JOIN preparations AS child
        ON child.id = pi.sub_preparation_id
    WHERE NOT t.is_cycle AND t.depth <= 5
)
SELECT * FROM tree;


-- Problems found while expanding the preparations: cycles and nesting deeper than 5.
CREATE VIEW preparation_tree_errors AS
SELECT
    root_id,
    CASE WHEN is_cycle THEN 'cycle' ELSE 'too deep' END AS problem,
    array_to_string(path, ' -> ') AS path
FROM preparation_tree
WHERE is_cycle OR depth > 5;


-- € per unit of yield (one dough ball, one gram of sauce) of each preparation.
CREATE VIEW preparation_unit_cost AS
SELECT
    p.id AS preparation_id,
    p.name,
    p.yield_unit AS unit,
    SUM(t.multiplier * pi.qty * iuc.unit_cost) AS unit_cost
FROM preparations AS p
JOIN preparation_tree AS t
    ON t.root_id = p.id AND NOT t.is_cycle
JOIN preparation_items AS pi
    ON pi.preparation_id = t.node_id AND pi.ingredient_id IS NOT NULL
JOIN ingredient_unit_cost AS iuc
    ON iuc.ingredient_id = pi.ingredient_id
GROUP BY p.id, p.name, p.yield_unit;


-- Each line of each recipe with its cost: useful to check a pizza by hand.
CREATE VIEW recipe_cost_lines AS
SELECT
    ri.recipe_id,
    CASE WHEN ri.ingredient_id IS NOT NULL THEN 'ingredient' ELSE 'preparation' END
        AS component_type,
    COALESCE(ri.ingredient_id, ri.preparation_id) AS component_id,
    COALESCE(iuc.name, puc.name) AS component_name,
    ri.qty,
    COALESCE(iuc.unit, puc.unit) AS unit,
    COALESCE(iuc.unit_cost, puc.unit_cost) AS unit_cost,
    ri.qty * COALESCE(iuc.unit_cost, puc.unit_cost) AS line_cost
FROM recipe_items AS ri
LEFT JOIN ingredient_unit_cost AS iuc
    ON iuc.ingredient_id = ri.ingredient_id
LEFT JOIN preparation_unit_cost AS puc
    ON puc.preparation_id = ri.preparation_id;


-- Ingredient cost of each pizza (food cost in €), next to its menu price (VAT-included).
CREATE VIEW recipe_cost AS
SELECT
    r.id AS recipe_id,
    r.name,
    r.category,
    r.menu_price,
    SUM(l.line_cost) AS ingredient_cost
FROM recipes AS r
JOIN recipe_cost_lines AS l
    ON l.recipe_id = r.id
GROUP BY r.id, r.name, r.category, r.menu_price;


-- Profitability of each pizza (M4), using the parameters in `settings` (ADR 0013).
--   net_price            = menu_price / (1 + VAT)       (menu prices include VAT)
--   food_cost_pct        = ingredient_cost / net_price  (a fraction: 0.137 = 13.7%)
--   contribution_margin  = net_price - ingredient_cost  (what is left to pay rent,
--                                                       staff, bills and then profit)
--   suggested_menu_price = only for pizzas above the threshold: the menu price (VAT
--                          included) that brings food cost back to the target, rounded
--                          UP to a multiple of price_rounding
CREATE VIEW recipe_margins AS
WITH m AS (
    SELECT
        c.recipe_id,
        c.name,
        c.category,
        c.menu_price,
        c.menu_price / (1 + s.vat_rate) AS net_price,
        c.ingredient_cost,
        s.vat_rate,
        s.food_cost_threshold,
        s.food_cost_target,
        s.price_rounding
    FROM recipe_cost AS c
    CROSS JOIN settings AS s
)
SELECT
    recipe_id,
    name,
    category,
    menu_price,
    net_price,
    ingredient_cost,
    ingredient_cost / net_price AS food_cost_pct,
    net_price - ingredient_cost AS contribution_margin,
    ingredient_cost / net_price > food_cost_threshold AS above_threshold,
    CASE
        WHEN ingredient_cost / net_price > food_cost_threshold THEN
            -- round(..., 6) first, so that floating-point noise (29.0000000001)
            -- does not push an exact multiple up to the next one
            ceil(round(
                ingredient_cost / food_cost_target * (1 + vat_rate) / price_rounding, 6
            )) * price_rounding
    END AS suggested_menu_price
FROM m;
