# 0001 — Record architecture decisions

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The code is written with an AI assistant; the project owner designs, decides and reviews.
Decisions must be visible and reviewable, for the owner, future contributors and clients.

## Decision

Every important decision (data model, architecture, domain rules) is recorded as a short
ADR in `docs/decisions/`, numbered in order. ADRs are not rewritten: a changed decision
gets a new ADR that supersedes the old one.

## Consequences

- The "why" behind the code stays with the repo.
- Small overhead (5-10 minutes) per important decision.
- ADRs 0002-0007 were written retroactively for decisions taken during milestones M1-M2.
