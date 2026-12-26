# Add a language

<!-- agent-hint
covers: the wordlist format, the loader rules and the tests that a wordlist must pass
source: ovos_lang_parser/__init__.py, test/test_lang_parser.py, test/test_packaging.py
generated: no
verify: python3 docs/check_examples.py
see: coverage.md, api.md
-->

This page shows how to add a wordlist, so that a text in one more language can name languages.

## Steps

1. Make the file `ovos_lang_parser/res/<lang>/langs.json`. `<lang>` is the BCP-47 code of the language of the names.
2. Add one entry for each target language. The key is its code. The value is its name in `<lang>`.

   ```json
   {
     "en": "engelska",
     "de": "tyska",
     "pt": "portugisiska",
     "pt-br": "brasiliansk portugisiska"
   }
   ```

   This fragment shows the format. A full wordlist needs more than 100 codes.
3. Run the tests.

`LANGS` reads the directory at import time, so the code needs no change.
The package data includes each `res/*/*.json` file.
Then add a row to the table in [Coverage](coverage.md).
Change the number of languages in `README.md`, `docs/index.md` and `docs/coverage.md`.
`python3 docs/check_examples.py` reports a missing row or a wrong number.

## Values

A value is a string or a list of strings.
The first name of a code is the name that `pronounce_lang` returns.

A string can hold alternatives as `(a|b)`. The loader makes one name from each alternative:

```json
{ "el": "(nygrekiska|grekiska)" }
```

The loader does not expand alternatives inside a list.

## Tests that a wordlist must pass

The tests are in `test/test_lang_parser.py`.

- The table holds more than 100 codes.
- `pronounce_lang` gives a name, not the code, for each code of the table.
- `extract_langcode` of that name gives the same code, with confidence 1.0.
  Thus the first name of a code must not be a name of another code, with or without capitals.
- No code is `iw`, `jw` or `mo` after the load. The loader changes these codes for you.
- `test_unsupported_language_raises` uses `ja` and `ru` as languages with no wordlist.
  When you add one of them, remove it from the list in that test.

The command is:

```bash
pytest test
```

---
[← Prev](coverage.md) · [Home](index.md)
