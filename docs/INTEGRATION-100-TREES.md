# 100-trees (ctree) integration

CORTEX-LATTICE can explicitly delegate a task to the separately maintained
[100-trees](https://github.com/ljrseals-dev/100-trees) command-line tool.

## Install

The integration is optional and does not change the default runtime dependencies:

```bash
python -m pip install -e ".[orchestration]"
```

The optional extra pins the 100-trees source revision used when this integration
was added. To install or update 100-trees independently, follow its own README.

## Use

```bash
lattice ctree -- route "review the CORTEX-LATTICE conversion pipeline"
lattice ctree -- eval --spec oss-moe-30b
lattice ctree -- portfolio
```

Arguments after `--` are passed to the external `ctree` executable unchanged.
The wrapper returns the delegated command's exit status. It does not import,
vendor, or silently start ctree.

## Boundaries and safety

- No ctree process runs during import, installation, conversion, verification,
  inspection, or ordinary lattice CLI use.
- Delegation occurs only after the operator explicitly invokes `lattice ctree`.
- Arguments are passed as an argument vector; no shell is invoked.
- ctree's HTTP backends can transmit prompts and source to the configured
  endpoint. Review endpoint settings and data-handling terms before using them.
- ctree review/run modes may execute generated code or test commands. Use a
  disposable, isolated environment for untrusted tasks; a subprocess timeout is
  not a security sandbox.
- CORTEX-LATTICE does not claim that ctree routing, benchmarks, or review output
  establishes correctness.
