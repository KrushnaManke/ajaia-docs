# Contributing

Thanks for your interest in Ajaia Docs. Small, focused improvements are easiest to review.

## Before opening a pull request

1. Check existing issues and discussions for related work.
2. Keep changes scoped to one bug or feature.
3. Add or update tests when behavior changes.
4. Run the checks below.
5. Explain the problem, solution, and verification in the pull request.

## Local checks

```bash
cd backend
python3 -m pytest -q

cd ../frontend
bun run build
```

## Pull request checklist

- [ ] The change is focused and documented.
- [ ] Tests cover behavior changes.
- [ ] No secrets, local databases, or generated bundles are included.
- [ ] README and setup steps remain accurate.

## Reporting a bug

Include steps to reproduce, expected and actual behavior, relevant error output, and environment details. Never include passwords, tokens, private documents, or other sensitive information.
