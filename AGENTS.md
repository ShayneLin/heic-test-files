# HEIC test files

This standalone repository is for public HEIC decoder and conversion fixtures. Keep the website and its history separate.

- Root holds this policy, README.md, LICENSE, requirements.txt, manifest.json and SHA256SUMS. Keep documentation and code in English.
- samples/ holds only the six reviewed CC0 HEIC derivatives. Use scene-WIDTHxHEIGHT.heic. Record authors, Commons links and transformations. Never add personal files or unreviewed originals.
- orientation/ holds generated transform fixtures named by source orientation. metadata/ holds generated controls named by the tags they contain. All tags must be fictitious.
- scripts/ holds lower-case Python utilities for generation, verification and measurement. benchmarks/ holds reproducible reference results named by encoder and settings. Never present reference encodes as browser results.
- Retain versioned artifacts. Define conventions here before adding directories. Keep temporary runs outside the repository. Ask the owner before removing files, publishing, pushing, changing CI or installing global dependencies.
- Run python scripts/verify.py and python scripts/verify.py --decode before publishing. Verify benchmarks with python scripts/benchmark.py. Rebuild the manifest only after reviewing intentional fixture changes. Never commit credentials or private metadata.
