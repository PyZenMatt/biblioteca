# Definition of Done

An issue is complete only when all applicable requirements below are satisfied.

## Implementation

- Implement only the approved issue scope.
- Preserve existing functionality and backward compatibility.
- Do not introduce dependencies, architectural changes or unrelated refactoring without approval.
- Inspect existing source before changing implementation.
- Keep technical documentation accurate to verified source behavior.

## Verification

- Run the verification required for the issue type.
- Backend changes require relevant Django tests and `manage.py check`.
- Frontend changes require TypeScript compilation, linting and a production build.
- Documentation-only changes require path, reference and command verification.
- Run `git diff --check`.
- Inspect both tracked and untracked changes in the final scope.
- Report actual results; never fabricate verification results.

## Source and runtime evidence

Distinguish source-code inspection from runtime verification:

- Source inspection establishes what the repository contains.
- Runtime verification establishes behavior observed through executed commands or tests.
- Documentation must identify assumptions, planned work and verified behavior clearly.

## Reporting

The completion report must contain:

- implementation summary;
- modified and created files;
- tests or documentation checks performed;
- commands executed;
- actual verification results;
- known limitations;
- specification deviations;
- architectural concerns;
- remaining work.

## Review and approval

- Mark implementation complete only after verification.
- Set the proposed status to `READY FOR REVIEW`.
- Stop and await architectural review.
- Product Owner approval is required for final implementation approval.
- Only the Product Owner may authorize merge or push operations.
- Never mark architectural review or final Product Owner approval as completed before those actions occur.
