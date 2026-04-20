/**
 * Core arithmetic operations with input validation.
 * Business rule: division by zero returns an explicit error rather than Infinity.
 */

export interface CalculationResult {
  value: number;
  operation: string;
}

export interface CalculationError {
  error: string;
  operation: string;
}

type CalculationOutcome = CalculationResult | CalculationError;

/** Adds two numbers and returns a labeled result. */
export function add(augend: number, addend: number): CalculationResult {
  return { value: augend + addend, operation: 'add' };
}

/** Subtracts the subtrahend from the minuend. */
export function subtract(minuend: number, subtrahend: number): CalculationResult {
  return { value: minuend - subtrahend, operation: 'subtract' };
}

/** Multiplies two numbers. */
export function multiply(multiplicand: number, multiplier: number): CalculationResult {
  return { value: multiplicand * multiplier, operation: 'multiply' };
}

/**
 * Divides the dividend by the divisor.
 * Returns CalculationError if divisor is zero to avoid silent Infinity propagation.
 */
export function divide(dividend: number, divisor: number): CalculationOutcome {
  if (divisor === 0) {
    return { error: 'Division by zero is not allowed', operation: 'divide' };
  }
  return { value: dividend / divisor, operation: 'divide' };
}

/** Type guard to distinguish error results from successful calculations. */
export function isCalculationError(
  result: CalculationOutcome,
): result is CalculationError {
  return 'error' in result;
}
