# 0005 — Purchase prices VAT-excluded, menu prices VAT-included

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

In Italy menu prices include VAT (10% for restaurants), while a business deducts the
VAT paid on purchases. Comparing a VAT-included price with a VAT-excluded cost
would distort food cost and margins.

## Decision

- `ingredients.pack_price` is **VAT-excluded** (what the business really pays).
- `recipes.menu_price` is **VAT-included** (as printed on the menu).
- Net price = `menu_price / 1.10`; food cost % and contribution margin are always
  computed on the **net** price.

## Consequences

- Costs and revenues are compared net to net.
- The VAT rate (1.10) must be a named constant, not repeated in the code.
- Users importing their own data (M8) must enter purchase prices VAT-excluded:
  the import screen must say so clearly.
