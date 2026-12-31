# OpenDAP workspace

![OpenDAP T1 concept art: the T1 in graphite with its orange Action button and silver keys, playing "You Only Live Once" by The Strokes on Blackbird OS. Concept art, not a real device.](assets/concept.png)

OpenDAP is an Open Source, Open Hardware Digital Audio Player (DAP) that runs entirely on Linux. This is the root of its working tree: the contributor guide ([`CONTRIBUTING.md`](CONTRIBUTING.md), the rules for every repository, which Claude Code loads through `CLAUDE.md`), the list of public repositories and the bootstrap script.

## Set up

```sh
git clone https://github.com/opendap-project/workspace.git opendap
cd opendap
scripts/bootstrap.sh            # clone every repository you can access
public/tools/env/setup.sh       # install the developer host tools
scripts/bootstrap.sh            # run again to install pre-commit in every clone
```

- Public repositories are listed in `repos.tsv` and always cloned.
- Private repositories are listed in the private overlay (`opendap-project/workspace-private`); each one is cloned only if you have access to it. Use `--public-only` to skip them, `--update` to fast-forward existing clones, `--json` for a machine-readable report.

## Templates

[`templates/`](templates/) holds the boilerplate every repository shares (agent settings and rules, lint configuration); `odw sync --check` reports copies that drifted and `odw sync --apply` repairs them.

## Former repositories

[`former-repos.tsv`](former-repos.tsv) maps each repository that [RFC 0017](https://github.com/opendap-project/rfcs/blob/main/text/0017-naming-and-topology.md) merged into a root to the folder that holds its content now (`hat-standard` to `public/hats/standard`). Accepted RFCs keep the names they were accepted with; `odw docs rfc-status` reads this table to find where each of them is recorded.

## Ownership

[`owners.tsv`](owners.tsv) says who owns each public repository (a repository path glob, optionally a path inside it, and GitHub owners). `odw sync` generates every public repository's `.github/CODEOWNERS` from it; edit `owners.tsv`, never a `CODEOWNERS` file.

## Specifications

[`docs/specs/`](docs/specs/) holds the specifications that span every repository: the [Rust crate architecture](docs/specs/rust-crate-architecture.md).

## Accepted RFCs

The workspace root records here the outcome of each accepted [RFC](https://github.com/opendap-project/rfcs) that changes it.

- [RFC 0003](https://github.com/opendap-project/rfcs/blob/main/text/0003-blackbird-os.md): the operating system is Blackbird OS; it lives in the `blackbird` root's `os/` folder (`public/blackbird`, RFC 0017).
- [RFC 0005](https://github.com/opendap-project/rfcs/blob/main/text/0005-blackbird-ui.md): the design system is Blackbird UI, the `blackbird` root's `ui/` folder.
- [RFC 0007](https://github.com/opendap-project/rfcs/blob/main/text/0007-virtual-devices.md): the virtual devices are the `blackbird` root's `emulator/` folder.
- [RFC 0008](https://github.com/opendap-project/rfcs/blob/main/text/0008-repository-restructure.md): a tool finds another repository through `repos.tsv` or `ODAP_<REPOSITORY>_DIR`; its grouping by audience and domain gave way to RFC 0017's roots.
- [RFC 0016](https://github.com/opendap-project/rfcs/blob/main/text/0016-outdoor-hat.md): the outdoor HAT is the `hats` root's `outdoor/` folder.
- [RFC 0021](https://github.com/opendap-project/rfcs/blob/main/text/0021-committed-visual-outputs.md): the templates roll out the visual-output hooks (`pre-commit/outputs`) and the `.gitattributes` fragment for outputs (`gitattributes/outputs`) to each repository that tracks an `outputs.toml`.
- [RFC 0017](https://github.com/opendap-project/rfcs/blob/main/text/0017-naming-and-topology.md): the workspace keeps its name and is the `workspace` root; the public repositories are the roots `repos.tsv` lists (`blackbird`, `host`, `hats`, `libs`, `t1`, `tools`, with `rfcs`, `claude-plugins` and `.github`), each cut from its former repositories.

## License

This repository follows the [REUSE](https://reuse.software) layout: license texts live in `LICENSES/` and `REUSE.toml` maps each path to its license.

- Default (docs): **Creative Commons Attribution-ShareAlike 4.0** (`CC-BY-SA-4.0`)
- `scripts/`: **GNU GPL v3.0 or later** (`GPL-3.0-or-later`)
- `templates/`: **MIT** (`MIT`)

Copyright © 2026 The OpenDAP Project.
