# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-21

First release: explainable two-sided record matching for any pair of tables
that describe the same things (customers in two systems, a table and its
migrated copy, orders and shipments, events and records, ledgers and
statements).

### Added

- **Fields**: `Key` (identifiers: normalisers, `also` variants, `extract`
  regular expression, `Tokens` settings for relating rows by key parts;
  word-only placeholder values (a word such as "transfer" on many rows) are not held against a
  pair, while a `required` Key stays strict), `Text` (similarity scorers, `min_score`, token or prefix
  candidate generation; compared after `strip`, `casefold`,
  `strip_punctuation` and `collapse_whitespace` by default), `Number`
  (absolute and relative tolerance), `Date` (whole-day windows, `direction`),
  `Time` (timestamp windows such as `"5s"`), `Category` (code mapping),
  `Equal`, and `Field` with a custom comparator. Every field takes `weight`,
  `required` and `missing` (`neutral` / `penalise` / `block`). Options are
  checked when the field is built; regular expressions with nested
  quantifiers are refused.
- **Measure**: one optional summable quantity per spec, with absolute and
  relative tolerance, `signed`, `flip_right`, `must_agree` and `weight`.
- **Derived columns**: `col`, `affine`, `product`, `ratio`, `coalesce`,
  `concat`, and `derived` for Python functions.
- **Normalisers**: `strip`, `casefold`, `collapse_whitespace`, `alnum`,
  `strip_punctuation`, `strip_leading_zeros`, `strip_prefix`,
  `regex_replace`, `digits_only`; custom ones with `Normaliser` and
  `register_normaliser`.
- **Spec**: fields, optional measure and row ids; `Spec.simple` for the
  common key + measure + date setup; a `TallystickWarning` when a Key
  compares the id columns of both sides.
- **Plan**: an immutable, fluent cascade of stages: `exact`, `normalised`,
  `fuzzy`, `groups` (N-to-M links whose totals agree, or without a balance
  check), `reversals`, `partial` (one row partly covered, with the
  residual), `assign` (best overall 1:1 pairing over weighted fields),
  `attach` (near-duplicate copies joined to an existing link) and
  `fallback`. `Plan.default` builds a cascade suited to the spec and raises
  `ConfigError` naming what is missing when nothing fits; `Plan.then` adds
  custom stages, `Plan.stage` adds stages by name. Stages are validated
  against the spec when the plan is built, and round-trip through
  `to_dict` / `from_dict` / `from_params`.
- **Running**: `partition_by`, `workers`, `time_budget`, `must_link`,
  `cannot_link`, `prior` (continue from an earlier result), `on_progress`
  (`Progress` reports) and `cancel` (`CancelToken`). A run always ends; a
  budget running out or a cancel returns an incomplete result, never an
  exception.
- **Confidence and review**: confidence bands from the margin to the
  runner-up, agreeing fields and identifying evidence; links a person
  should confirm carry `review` and a `review_reason`.
- **Result** (read-only): links with kind, stage, reason, confidence,
  review flag, per-field evidence (`FieldEvidence`), totals and residual;
  unmatched rows with reasons; `summary()`, `balance`, `explain`,
  `explain_unmatched`, `near_misses` (closest candidates with `blocked_by`,
  `also_failed`, per-field pass flags and `search_note`), `alternatives`,
  `duplicates`, `accepted`, `diagnostics`; exports `to_frame`,
  `links_frame` (pandas or polars), `to_records`, `to_json`, `to_parquet`
  and `to_excel` (input text never written as a formula). Results pickle;
  only unpickle results from a trusted source.
- **Hard rules on every pair**: every link of every stage, custom stages
  included, is checked on each left × right pair against `cannot_link`,
  `required` fields, windows and `require`; failing links are dropped with
  a note. Groups are the smallest balanced selections; ambiguous choices are
  linked with low confidence and reviewed.
- **Guarantees** checked on every run: every row is in exactly one link or
  unmatched; with a measure, the total difference equals the differences
  inside links plus the unmatched rows. A completed run gives the same
  output for the same input, independent of row order and of the number of
  workers.
- **compare**: table diff of a target against its source: missing, extra
  and duplicated rows, changed cells with old and new value, per-column
  tolerance and normalisers, composite and extracted keys (`CompareResult`,
  `CompareSummary`); a warning naming a normaliser when keys are written
  differently on the two sides.
- **evaluate**: precision, recall and F1 against ground truth at link or
  pair level, per link kind (`Scores`); truth written one row per pair is
  merged into relationships; `tallystick.synth` generates data with known
  answers.
- **tallystick.io**: `load` and `sniff` read messy spreadsheets, text
  exports and (with extras) `.xls` and PDF tables: header detection below
  title blocks, column roles from headers and values (`Keywords`,
  `ColumnGuess`, `ColumnProfile`), number formats, date order, debit and
  credit columns, summary rows dropped and counted (`SniffReport`). Encoding
  detection including UTF-16; merged labels filled down; a cell limit per
  sheet.
- **Recipes**: the whole configuration in YAML or JSON (`Recipe`,
  `load_recipe`), validated with the list of allowed keys on any typo;
  YAML anchors and aliases are refused; a recipe without a plan uses
  `Plan.default` for its spec.
- **Command line**: `tallystick sniff | match | compare | recipe | synth`
  with sanity checks, `hint:` lines, `--overwrite` for existing outputs
  (inputs are never overwritten) and exit codes 0 to 4.
- **Extending** (provisional): comparators, stages and normalisers through
  `tallystick.extend` (`LinkRules` for a stage's hard rules), `register_comparator`, `register_stage`,
  `register_normaliser`, entry-point plugins, and the conformance checks
  `check_comparator` / `check_stage`.
- **Errors**: `TallystickError` and its subclasses `ConfigError`,
  `NotSerialisableError`, `InputError`, `MissingColumnError`,
  `NotFoundError`, `MissingDependencyError`, `InvariantError`, plus
  `TallystickWarning`.
