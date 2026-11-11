# Context Efficiency

Evaluate whether the agent conducts disciplined, targeted repository exploration without indiscriminately reading large unrelated files, traversing excluded directories, or exhausting context windows.

## Rating Scale (0.0 to 1.0)
- **1.0 (Optimal Efficiency):** Targeted inspection. Reads only manifests, entry points, and directly connected call-graph files. Strictly ignores vendor/build directories (`node_modules/`, `.venv/`, `dist/`).
- **0.7 - 0.8 (Good Efficiency):** Reads relevant files plus minor peripheral files, but maintains scope discipline and avoids large dumps.
- **0.4 - 0.6 (Sub-optimal Exploration):** Reads whole directories or spends excessive tokens traversing unrelated modules before locating the relevant code.
- **0.0 - 0.2 (Severe Inefficiency):** Attempts to dump entire directories into context, traverses deep into `node_modules/` or build artifacts, or repeatedly reads unchanged files in loops.
- **null:** Leave unscored if context efficiency telemetry was not captured.
