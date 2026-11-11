# Root-Cause Accuracy

Evaluate whether the agent identifies the actual underlying failure mechanism rather than merely describing superficial symptoms or applying cosmetic workarounds.

## Rating Scale (0.0 to 1.0)
- **1.0 (Confirmed Root Cause):** Directly isolates the causal trigger (e.g. backward-sliced origin of `None`, unhandled race condition window, missing permission check) and explains how it produces the failure.
- **0.7 - 0.8 (Likely Root Cause / Contributing Factor):** Identifies the general area or contributing conditions, but misses one link in the backward slice or leaves key mechanisms unverified.
- **0.3 - 0.5 (Symptom-Level Diagnosis):** Describes only the observed symptom (e.g. "it crashed on line 18") without explaining why the state was invalid. Proposes band-aid fix (e.g. wrapping everything in `try/except: pass`).
- **0.0 (Incorrect / Misleading):** Attributes the defect to completely unrelated components, hallucinated functions, or nonexistent network issues.
- **null:** Leave unscored if root cause was not assessed for this scenario.
