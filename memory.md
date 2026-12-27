# Memory: pyexcel-odsr

Read alongside [AGENT.md](AGENT.md). This package is a read-only pyexcel-io plugin for ODS and flat ODS (FODS), based on a tailored messytables reader. It also exposes `get_data()`, which delegates to `pyexcel_io.io.get_data`; a stream without an explicit file type defaults to ODS.

## Registration and data flow
- `pyexcel_odsr/__init__.py` registers readers with `IOPluginInfoChainV2`: ODS file/memory use binary streams and `odsr.ODSBook`; FODS file/memory use text streams and `odsr.FODSBook`. Content registrations use binary streams and `ODSBookInContent` / `FODSBookInConent` (the spelling is present in the implementation and registration). Content wrappers use `BytesIO`.
- `odsr.py`: `ODSBook` implements pyexcel-io's `IReader`, builds named table entries, and returns `ODSSheet` instances. `FODSBook` swaps in `FODSTableSet`. `ODSSheet` implements `ISheet`, iterates raw rows and converts cells using `pyexcel_io.service.VALUE_CONVERTERS`; integral floats are converted to ints when `auto_detect_int` is enabled. The other auto-detection options are stored but not consulted by this conversion method.
- `messyods.py`: ODS opens the ZIP's `content.xml`; FODS reads flat XML. Both retain the complete XML content in memory, extract table and row fragments using regexes, then parse each row with `lxml.etree.iterparse`. Cells include type/value pairs, repeated columns are expanded, and text paragraphs are joined with newlines. This is not a constant-memory streaming reader, even though row/column slicing is exposed through pyexcel-io. XML namespace and line-format assumptions are important when changing parsing.
- Select this reader explicitly with `library="pyexcel-odsr"` in integration tests when multiple ODS plugins are installed. File-content and file/stream registrations differ; test each affected route, including FODS, rather than assuming they are equivalent.

## Dependencies and tests
- Declared runtime dependencies are `pyexcel-io>=0.6.2` and `lxml>=3.2`. The package metadata specifies Python >=3.6. Tests additionally list pytest, pyexcel, psutil, pyexcel-ods and pyexcel-xls; the latter plugins provide writers/formats used by tests.
- Run from the repository root: `test.sh` invokes pytest with doctest modules under coverage; `make` runs lint first. Tests cover ODS/FODS fixtures, types, file and memory input, sheet selection, pagination, repeated cells, multiline text, and regressions. Some tests create files in the working directory; the network test is skipped unless `TRAVIS` is set.

## Generation and maintenance
- `.moban.yml` uses shared pyexcel-mobans overrides plus `pyexcel-odsr.yml` and local `.moban.d` templates. Its explicit targets include README, setup.py, tests/requirements.txt, tests/base.py, and `pyexcel_odsr/_version.py`. Check the configuration and templates before editing generated outputs; shared overrides can define additional targets.
- `docs/`, `lint.sh`, `format.sh`, and `Makefile` provide documentation and development tooling. `_version.py` is generated; version metadata also appears in the project YAML and generated packaging files.