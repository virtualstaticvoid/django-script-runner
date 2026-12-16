# Contributing

Bug reports and pull requests are welcome. The aim is to stay small: one command, with no dependencies other than
Django. Please open an issue to discuss a new feature before working on it.

## Development

You need [uv](https://docs.astral.sh/uv/).

```shell
# run the tests
uv run python -m django test --settings=tests.settings

# run the tests with specific versions
uv run --isolated -p 3.12 --with "django~=5.2.0" python -m django test --settings=tests.settings

# lint and format
uv run ruff check .
uv run ruff format .
```

## Releasing

1. Set the version with `uv version <version>`, and the version and date in `CHANGELOG.md`, then commit and push.
2. Publish a GitHub release with the tag `v<version>`, such as `v0.1.0`.
   The publish workflow uploads the package to PyPI.

The workflow uses [Trusted Publishing][publishing]. On PyPI, the publisher has to be set up with this repository, the
workflow `publish.yml` and the environment `pypi`.

<!-- links -->

[publishing]: https://docs.pypi.org/trusted-publishers/
