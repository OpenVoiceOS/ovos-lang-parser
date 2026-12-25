# AGENTS.md

`ovos-lang-parser` maps language names to BCP-47 codes and back, from wordlists inside the package.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_lang_parser/__init__.py` | All the code. Public: `extract_langcode`, `extract_language`, `pronounce_lang`, `get_lang_data`, `LANGS` |
| `ovos_lang_parser/res/<lang>/langs.json` | One wordlist for each language of the text |
| `ovos_lang_parser/version.py` | The version. The release workflows write it |
| `requirements.txt` | The dependencies that `pyproject.toml` reads |
| `test/` | `test_lang_parser.py`, `test_packaging.py`, `test_requirements.py` |
| `examples/` | Three scripts that use the public functions |
| `docs/` | The documentation. `docs/check_examples.py` compares it with the source |
| `downstream_report.txt` | `downstream.yml` writes it |

## Setup and tests

The install and `pytest` commands follow `.github/workflows/unit_tests.yml`.
No workflow runs `docs/check_examples.py`.
Run it after each change of the source, a test, a wordlist or a page.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest pytest-timeout pytest-cov packaging
.venv/bin/python -m pytest --cov=ovos_lang_parser --cov-report xml test
python3 docs/check_examples.py
```

No workflow runs a lint command.

## Rules that the tests enforce

- Each wordlist holds more than 100 codes.
- The first name of each code gives that code again, with confidence 1.0.
- A loaded table holds no `iw`, `jw` or `mo` code.
- `version.py` keeps the `START_VERSION_BLOCK` and `END_VERSION_BLOCK` lines and four integer values between them.
- Each `res/**/*.json` file is in the installed package.
- `requirements.txt` asks for `ovos-utils` with a version constraint and no extra.

## Workflows

- `unit_tests.yml` runs on a pull request to `dev`.
- `release_workflow.yml` publishes an alpha when a pull request merges into `dev`.
- `publish_stable.yml` publishes a stable release from `master`.

Do not edit `version.py`.
