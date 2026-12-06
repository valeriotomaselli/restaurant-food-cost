# 0006 — Default food cost alert threshold: 25%

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The generic restaurant reference for food cost is 20-30%. Pizza has one of the lowest
food costs in the industry: in the sample data it ranges from ~6% (marinara) to ~26%
(bufala e crudo), average ~18%. The owner confirmed these figures as realistic.

## Decision

A pizza triggers an alert when its food cost % on the net price is **above 25%**.
The threshold is configurable.

## Consequences

- Only clearly expensive pizzas are flagged (in the sample: bufala e crudo).
- Other kinds of restaurants will need a different threshold: it must be easy to change
  (setting in the dashboard).
