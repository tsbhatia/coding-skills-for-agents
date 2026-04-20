import { type CalculationResult, type CalculationError, isCalculationError } from './calculator.js';

type CalculationOutcome = CalculationResult | CalculationError;

/** Formats a calculation outcome as a human-readable string. */
export function formatResult(outcome: CalculationOutcome): string {
  if (isCalculationError(outcome)) {
    return `Error (${outcome.operation}): ${outcome.error}`;
  }
  return `${outcome.operation}: ${outcome.value}`;
}

/** Formats multiple results as a newline-separated summary. */
export function formatBatch(outcomes: CalculationOutcome[]): string {
  return outcomes.map(formatResult).join('\n');
}
