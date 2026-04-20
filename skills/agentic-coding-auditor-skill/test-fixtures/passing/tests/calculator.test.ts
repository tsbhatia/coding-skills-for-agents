import { describe, it, expect } from 'vitest';
import { add, subtract, multiply, divide, isCalculationError } from '../src/calculator.js';

describe('add', () => {
  it('should_return_sum_when_given_two_positive_numbers', () => {
    const result = add(2, 3);
    expect(result.value).toBe(5);
    expect(result.operation).toBe('add');
  });

  it('should_handle_negative_numbers_correctly', () => {
    const result = add(-1, -2);
    expect(result.value).toBe(-3);
  });
});

describe('subtract', () => {
  it('should_return_difference_when_subtracting', () => {
    const result = subtract(10, 4);
    expect(result.value).toBe(6);
  });
});

describe('multiply', () => {
  it('should_return_product_of_two_numbers', () => {
    const result = multiply(3, 7);
    expect(result.value).toBe(21);
  });

  it('should_return_zero_when_multiplied_by_zero', () => {
    const result = multiply(5, 0);
    expect(result.value).toBe(0);
  });
});

describe('divide', () => {
  it('should_return_quotient_when_divisor_is_nonzero', () => {
    const result = divide(10, 2);
    expect(isCalculationError(result)).toBe(false);
    if (!isCalculationError(result)) {
      expect(result.value).toBe(5);
    }
  });

  it('should_return_error_when_dividing_by_zero', () => {
    const result = divide(10, 0);
    expect(isCalculationError(result)).toBe(true);
    if (isCalculationError(result)) {
      expect(result.error).toContain('Division by zero');
    }
  });
});
