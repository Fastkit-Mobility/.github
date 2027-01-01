# Organization defaults

## Prose check

Fastkit-Mobility repositories check their Markdown with [Vale](https://vale.sh) and the
[ai-tells](https://github.com/tbhb/vale-ai-tells) rules. The settings are in `vale/vale.ini`.

Add the hook to `.pre-commit-config.yaml`, using the latest commit of this repository as `rev`.

```yaml
  - repo: https://github.com/Fastkit-Mobility/.github
    rev: <commit>
    hooks:
      - id: vale-ai-tells
```

Add `.github/workflows/vale.yml`.

```yaml
name: Vale
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  vale:
    uses: Fastkit-Mobility/.github/.github/workflows/vale.yml@main
```

CI reads the rules from `main`. A change merged here applies to each repository on its next run. Hooks keep the
pinned `rev` until you run `pre-commit autoupdate`.

To skip a path, list its glob in a `.valeignore` file at the repository root.
