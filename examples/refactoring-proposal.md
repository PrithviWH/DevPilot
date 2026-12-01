# Architectural Refactoring Proposal: Order Calculation Engine

*Generated with DevPilot*  
**Date:** 2026-11-11  
**Target Module:** `src/domain/order/order-calculator.ts`  
**Inspected Commit:** `8f2c19a`  

---

## 1. Motivation & Problem Statement

### Identified Architectural Smells
1. **God Function / Excessive Complexity:**
   `calculateFinalOrderSummary` spans 260 lines (`src/domain/order/order-calculator.ts:35-295`) with a cyclomatic complexity score of 31.
2. **Mixed Responsibilities:**
   The function simultaneously:
   - Queries database discount vouchers via injected ORM.
   - Computes state and country tax rates with deeply nested conditional branches.
   - Formats multi-currency display strings with locale formatting.
   - Calculates shipping tier pricing based on weight and volume.
3. **Impaired Testability:**
   Because tax calculation is tightly coupled with database voucher lookup, unit testing requires heavy, brittle mocks.

**Goal:** Decompose `calculateFinalOrderSummary` into pure, decoupled domain functions while preserving exact financial calculations and public interface contracts.

---

## 2. Invariants & Contract Preservation

- **Public Signature:**
  ```typescript
  export async function calculateFinalOrderSummary(
    order: RawOrderInput,
    options?: CalculationOptions
  ): Promise<OrderSummaryResult>
  ```
- **Financial Precision:** All intermediate currency arithmetic must continue to use integer cents (`BigInt` / cents integers) to eliminate floating-point rounding errors.
- **Error Exceptions:** Thrown domain exceptions (`VoucherExpiredException`, `InvalidShippingAddressException`) must continue to be raised under identical edge conditions.

---

## 3. Characterization Test Strategy

Prior to applying any structural changes, capture current behavior across all edge cases:
- Existing test suite: `tests/unit/order-calculator.test.ts` (covers 4 baseline scenarios).
- **New Characterization Tests Required:**
  1. Multi-tier discount stacking with voucher code.
  2. Zero-tax jurisdiction orders (e.g., tax-exempt B2B entities).
  3. Oversized package shipping surcharges.
  4. Currency conversion with non-standard decimal fractions (e.g. JPY with 0 decimal places).

All characterization tests must pass against unchanged code before refactoring begins.

---

## 4. Incremental Refactoring Sequence

```text
Step 1: Extract Pure Tax Engine ──► Step 2: Extract Shipping Matrix ──► Step 3: Pure Discount Applier
                                                                                     │
Step 6: Run Full Test Suite ◄── Step 5: Compose in Calculator ◄── Step 4: Add Unit Tests
```

### Step 1: Extract Pure Tax Calculation
- Create `src/domain/tax/tax-calculator.ts`.
- Extract lines 84-142 into `computeSalesTax(subtotalCents: number, jurisdiction: TaxJurisdiction): TaxBreakdown`.
- Unit test in `tests/unit/tax-calculator.test.ts` with zero database dependencies.

### Step 2: Extract Shipping Tier Matrix
- Create `src/domain/shipping/shipping-calculator.ts`.
- Extract lines 145-198 into `computeShippingRate(weightGrams: number, destination: Address): ShippingFee`.
- Add isolated unit tests.

### Step 3: Extract Voucher & Discount Applier
- Create `src/domain/discounts/discount-applier.ts`.
- Extract lines 200-245 into `applyDiscounts(items: OrderLineItem[], voucher?: Voucher): DiscountSummary`.

### Step 4: Orchestrate in Main Service
- Refactor `calculateFinalOrderSummary` to act purely as an orchestrator composing the extracted domain services.
- Cyclomatic complexity of orchestrator reduced from 31 to 4.

---

## 5. Risk & Compatibility Assessment

| Potential Risk | Severity | Mitigation |
| :--- | :--- | :--- |
| Floating point precision regression | High | Enforce integer cents throughout extracted helpers. |
| Missing export contract break | Medium | Retain legacy re-exports in `order-calculator.ts` with deprecation warnings if required. |
| Performance overhead from function calls | Negligible | In-memory synchronous function invocation has microsecond overhead. |

---

## 6. Verification Plan

1. Run existing and characterization unit tests:
   ```bash
   npm test tests/unit/order-calculator.test.ts
   npm test tests/unit/tax-calculator.test.ts
   npm test tests/unit/shipping-calculator.test.ts
   ```
2. Run end-to-end integration test:
   ```bash
   npm test tests/integration/checkout-flow.test.ts
   ```
3. Inspect `git diff` to ensure zero unintended changes outside the refactoring scope.

---

## 7. Scope & Limitations Statement

- **Inspected Files:** `src/domain/order/order-calculator.ts`, `tests/unit/order-calculator.test.ts`, and internal callers in `src/routes/order.routes.ts`.
- **Excluded Areas:** Downstream billing webhooks and async invoice PDF rendering were not inspected.
- **Verification Limitations:** Complexity counts and extraction boundaries are derived from static code inspection; characterization tests have not yet been executed against a live database.
