# Contributing to DevPilot

Thank you for your interest in contributing to DevPilot! We welcome contributions that improve workflow precision, extend multi-agent compatibility, add evaluation scenarios, and strengthen safety boundaries.

---

## 1. Code of Conduct

All contributors and participants are expected to adhere to our [Code of Conduct](CODE_OF_CONDUCT.md). Please treat all members of the community with respect and courtesy.

---

## 2. Guiding Principles for Contributions

When modifying or expanding DevPilot, keep our core principles in mind:
- **Evidence Before Opinion:** Do not add guidance that encourages agents to make unsubstantiated claims.
- **Safety First:** Never loosen default read-only policies or weaken prompt injection defense.
- **Concise Core:** Keep `SKILL.md` lean. Put deep, domain-specific instructions into modular files under `references/`.
- **Honest Compatibility:** Never label an agent as `Verified` unless end-to-end testing has been actively performed and documented.

---

## 3. How You Can Contribute

1. **Expanding Reference Workflows:** Enhance documents in `references/` with language-specific tracing patterns (e.g., Go, Rust, Python, TypeScript).
2. **Adding Evaluation Scenarios:** Add new benchmark test cases in `tests/scenarios/` and corresponding fixtures in `tests/fixtures/`.
3. **Improving Agent Compatibility:** Document or verify installation procedures for additional AI coding environments in `docs/installation.md` and `docs/compatibility.md`.
4. **Fixing Documentation & Links:** Improve clarity, resolve broken links, or add FAQ entries in `docs/faq.md`.

---

## 4. Local Development & Verification

Before submitting a pull request, run the static validation suite locally to ensure all links, frontmatter, and file references are valid:

```bash
# Run automated validation
python tests/validate.py
```

All validation checks must pass:
- `SKILL.md` frontmatter must be valid YAML with `name: devpilot`.
- All relative Markdown links must resolve to existing files.
- No live secret tokens or credentials may be committed.

---

## 5. Pull Request Process

1. Fork the repository (`https://github.com/PrithviWH/DevPilot.git`) and create a feature branch (`git checkout -b feature/my-new-workflow`).
2. Make surgical, well-documented changes.
3. Run `python tests/validate.py` and verify all tests pass.
4. Ensure your commit messages clearly explain the motivation for the change.
5. Submit a pull request describing the change, the agent(s) tested on, and the evaluation results.
