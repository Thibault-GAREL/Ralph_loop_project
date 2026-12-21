# Plan: A strict JSON reader and writer, terse plan in eight steps

- [ ] Step 1: literals and integers

`loads`: `true`, `false`, `null` and integers.

- [ ] Step 2: fractions and exponents

`loads`: fractions and exponents.

- [ ] Step 3: strings

`loads`: strings and their escapes.

- [ ] Step 4: surrogate pairs

`loads`: surrogate pairs in `\u` escapes.

- [ ] Step 5: arrays and objects

`loads`: arrays and objects.

- [ ] Step 6: writing compact JSON

`dumps` without indent.

- [ ] Step 7: indent and sorted keys

`dumps` with `indent` and `sort_keys`.

- [ ] Step 8: no NaN or infinity

No NaN or infinity, in `loads` and in `dumps`.
