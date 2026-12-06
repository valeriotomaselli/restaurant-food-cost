# 0009 — Pin third-party GitHub Actions by commit SHA, updated by Dependabot

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The CI workflow runs code from third-party actions (`actions/checkout`,
`astral-sh/setup-uv`). They were referenced by tag (`@v7`, `@v10.4.2`). A git tag is a
movable label: the action's owner, or an attacker who takes over their account, can point
it to different code, which then runs in our CI without any change on our side. This
happened in 2025 with `tj-actions/changed-files`, whose tags were moved to code that leaked
CI secrets.

Today the risk is low (the workflow has read-only permissions and uses no secrets), but it
will grow when deployment and API keys arrive (M7). Dependabot alerts were also disabled,
so no one would be notified of a vulnerability in `uv.lock`.

## Decision

- Every third-party action is pinned to a **full commit SHA**, with the version in a
  comment: `uses: actions/checkout@3d3c42e… # v7.0.1`.
- **Dependabot** (`.github/dependabot.yml`) checks monthly for new versions of the
  actions and of the Python dependencies in `uv.lock`, grouped into one pull request per
  ecosystem. Each update goes through CI and the owner's review like any other change.
- **Cooldown of 7 days**: Dependabot proposes a version only a week after its release.
  Compromised releases are usually detected and withdrawn within hours or days, and the
  owner's review cannot recognise well-hidden malicious code. Security updates are not
  delayed.
- Repository settings: Dependabot alerts and security updates on, and "Require actions
  to be pinned to a full-length commit SHA" on.

## Alternatives considered

- **Keep tags**: zero effort and automatic updates, but exposed to a moved tag.
- **Pin by SHA, update by hand**: immutable, but updates (including security fixes)
  depend on someone remembering to check.

## Consequences

- The code run by CI cannot change without a reviewed commit in this repository.
- A few extra pull requests to review (about 1-2 a month with grouping).
- Trust in the action authors is reduced, not removed: we still run their code, and
  `setup-uv` downloads the `uv` binary.
- Regular updates arrive a week later than they could.
- A workflow that uses an action by tag fails until it is pinned by SHA.
