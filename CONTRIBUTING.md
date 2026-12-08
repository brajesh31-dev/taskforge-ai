# Contributing

Use the [developer guide](docs/reference.md) to set up the project. Keep the Click revision pinned and preserve the license notices. Include a focused regression test when changing a benchmark gate or package format.

Run pytest, Ruff and the documentation generator before review. Build the distributions and verify the wheel in a clean environment. For a pipeline change, exercise replay in a disposable checkout with Python 3.12+ and Docker. Keep new results with their exact commit and environment.

## Releases

1. Update the version in `factory/__init__.py` and the changelog. Build the wheel and sdist and check their metadata and installed CLI.
2. Run required hosted checks on the candidate commit. Dispatch the benchmark workflow from the same commit and review its artifact.
3. Tag the candidate version and publish release notes with verified results, limitations, build artifacts and SHA-256 checksums.
4. Verify the published Pages and versioned static assets over HTTPS. PyPI publishing requires separate namespace authorization.
