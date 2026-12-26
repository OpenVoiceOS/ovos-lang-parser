# Coverage

<!-- agent-hint
covers: the wordlists, the language tags that use them and the regional entries
source: ovos_lang_parser/res/, ovos_lang_parser/__init__.py
generated: no, but docs/check_examples.py compares the table with ovos_lang_parser/res/
verify: python3 docs/check_examples.py
see: api.md, extending.md
-->

This page shows which languages a text can be written in, and what each wordlist holds.

## Languages of the text

The `lang` argument of each function selects a wordlist. The package has wordlists for 21 languages.

A row with a regional tag names the wordlist that the tag uses.
**Entries** is the number of language codes in the wordlist file.
**Regional entries** are the codes with a region or a script that the file names.

| Tag | Language | Wordlist | Entries | Regional entries |
| :--- | :--- | :--- | ---: | :--- |
| `pt-PT` | Portuguese (Portugal) | `pt` | 187 | `en-us`, `pt-br` |
| `pt-BR` | Portuguese (Brazil) | `pt` | 187 | `en-us`, `pt-br` |
| `es-CO` | Spanish (Colombia) | `es` | 153 | `en-us`, `pt-br` |
| `fr-FR` | French (France) | `fr` | 153 | `en-us`, `pt-br` |
| `it-IT` | Italian (Italy) | `it` | 153 | `en-us`, `pt-br` |
| `de-DE` | German (Germany) | `de` | 184 | none |
| `nl-NL` | Dutch (Netherlands) | `nl` | 153 | `en-us`, `pt-br` |
| `da-DK` | Danish (Denmark) | `da` | 154 | `en-us`, `pt-br` |
| `kab` | Kabyle | `kab` | 135 | none |
| `hi-IN` | Hindi (India) | not supported | | |
| `bn-IN` | Bengali (India) | not supported | | |
| `mwr` | Marwari | not supported | | |
| `an` | Aragonese | `an` | 242 | none |
| `ar` | Arabic | `ar` | 134 | none |
| `ast` | Asturian | `ast` | 182 | none |
| `bg` | Bulgarian | `bg` | 148 | none |
| `ca` | Catalan | `ca` | 153 | `en-us`, `pt-br` |
| `en` | English | `en` | 153 | `en-us`, `pt-br` |
| `eu` | Basque | `eu` | 141 | none |
| `fy` | Western Frisian | `fy` | 169 | none |
| `gl` | Galician | `gl` | 153 | `en-us`, `pt-br` |
| `hr` | Croatian | `hr` | 148 | none |
| `oc` | Occitan | `oc` | 156 | `nl-be`, `sw-cd`, `zh-hans`, `zh-hant` |
| `ro` | Romanian | `ro` | 153 | `en-us`, `pt-br` |
| `sk` | Slovak | `sk` | 148 | none |

This command prints the list of the installed package:

```bash
python -c "import ovos_lang_parser; print(ovos_lang_parser.LANGS)"
```

## Languages that a text can name

The codes in a wordlist are far more than the 21 languages above.
For example, the `en` wordlist names Swahili, although no wordlist for Swahili exists.

The loader joins old codes with their current code, so a loaded table can hold fewer codes than the file.
This command prints the number of codes in each loaded table:

```bash
python -c "import ovos_lang_parser as p; print({l: len(set(p.get_lang_data(l).values())) for l in p.LANGS})"
```

A code that a wordlist does not hold can still have a CLDR name. [API](api.md) gives the order.

---
[← Prev](api.md) · [Home](index.md) · [Next →](extending.md)
