# 0008 — Protected `main` branch: changes only via pull request with green CI

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The code is written by an AI assistant and reviewed by the project owner. A broken
`main` would break the public demo and the portfolio. GitHub Actions runs lint and tests
(`.github/workflows/ci.yml`) on every push and pull request.

## Decision

`main` is protected:

- every change goes through a pull request;
- a pull request can be merged only when the **CI** check is green;
- the branch must be up to date with `main` before merging.

## Alternatives considered

- **No protection**: CI only informs; faster for one-line fixes, but a red build can be
  merged in a hurry and direct pushes to `main` skip review.

## Consequences

- `main` always passes lint and tests.
- Even small fixes (docs, checklists) need a pull request: about one extra minute.
- The owner reviews every change before it reaches `main`.
