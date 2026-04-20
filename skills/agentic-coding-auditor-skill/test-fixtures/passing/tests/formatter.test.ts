import { describe, it, expect } from 'vitest';
import { formatResult, formatBatch } from '../src/formatter.js';

describe('formatResult', () => {
  it('should_format_successful_result_with_operation_and_value', () => {
    const output = formatResult({ value: 42, operation: 'add' });
    expect(output).toBe('add: 42');
  });

  it('should_format_error_result_with_operation_and_message', () => {
    const output = formatResult({ error: 'Division by zero', operation: 'divide' });
    expect(output).toBe('Error (divide): Division by zero');
  });
});

describe('formatBatch', () => {
  it('should_join_multiple_results_with_newlines', () => {
    const outcomes = [
      { value: 5, operation: 'add' },
      { error: 'fail', operation: 'divide' },
    ];
    const output = formatBatch(outcomes);
    expect(output).toContain('add: 5');
    expect(output).toContain('Error (divide): fail');
  });
});
