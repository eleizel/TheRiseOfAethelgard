---
trigger: always_on
---

# Roadmap Task Workflow

Whenever you implement or modify any task included in `docs/ROADMAP.md`:

1. **Update tests:** Add or update unit/integration tests covering the new or modified behavior.
2. **Run full verification until all pass:** Run `.venv\Scripts\python.exe -m ruff check src tests` and `.venv\Scripts\python.exe -m pytest -q`, fixing any issues until **all** checks and tests pass with 0 failures before claiming completion.
3. **Update the roadmap:** Update `docs/ROADMAP.md` with the current status (`✅ Completada` / progress, implementation summary, and updated next priority).
