# Edge Case: Empty Mark Input

1) Edge case identified
- The spec allows `mark` to be optional, but does not define what should happen when clients send empty values such as missing `mark`, `null`, `""`, or whitespace.
- This edge case can break stats calculations if empty marks are treated as numeric values or passed through without normalization.

2) How it is handled
- `name` / `course` normalization:
  - `POST /students` requires both fields to be non-empty strings after trimming whitespace.
  - `PUT /students/{id}` treats missing/empty `name` or `course` as "no update" for that field.
  - Invalid non-string values return `404`.
- `POST /students`:
  - Missing/empty `mark` is normalized to `null`.
  - `mark` must be a JSON integer in `[0, 100]` when provided.
  - Invalid mark values return `404`.
- `PUT /students/{id}`:
  - If `mark` is missing or empty, `mark` is not updated (existing value is kept).
  - If `mark` is provided, it must be a JSON integer in `[0, 100]`.
  - Invalid mark values return `404`.
- `GET /stats`:
  - Stats are computed only from integer marks.
  - `null` marks are ignored.
  - If no valid numeric marks exist, stats return:
    `{ "count": 0, "average": null, "min": null, "max": null }`.
