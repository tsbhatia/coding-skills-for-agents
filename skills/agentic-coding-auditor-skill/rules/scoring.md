# Scoring Framework

## Severity Weights

```
critical: 10
high:     5
medium:   2
low:      1
```

## Formula

```
TOTAL_POSSIBLE = sum(weight for each applicable rule)
PASSING_SCORE = sum(weight for each PASS rule)
WARN_SCORE = sum(weight * 0.5 for each WARN rule)
SCORE = (PASSING_SCORE + WARN_SCORE) / TOTAL_POSSIBLE * 100
```

WARN results receive 50% credit. This distinguishes "close but not yet passing" from "completely failing."

## Grade Map

| Grade | Score Range |
|-------|------------|
| A+ | >= 95 |
| A | 90-94 |
| B+ | 85-89 |
| B | 80-84 |
| C+ | 75-79 |
| C | 70-74 |
| D | 60-69 |
| F | < 60 |

## Minimum Viable Applicability

The must-pass rules include language-specific rules (e.g., 8.1.1 applies only to Python/TypeScript). If a must-pass rule does not apply to the detected languages, treat it as PASS for minimum viable purposes. Non-applicable rules are excluded from scoring.

## Report Template

```
EVALUATION_OUTPUT:
  overall_grade: [grade]
  overall_score: [0-100]
  dimensions:
    [dimension_name]:
      score: [0-100]
      pass_count: [N]
      warn_count: [N]
      fail_count: [N]
      critical_failures: [rule IDs]
  recommendations:
    critical: [ordered list of most impactful fixes]
    high_priority: [list]
    improvements: [list]
```
