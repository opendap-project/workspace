# OpenDAP workspace

![OpenDAP T1 concept art: the T1 in graphite with its orange Action button and silver keys, playing "You Only Live Once" by The Strokes on Blackbird OS. Concept art, not a real device.](assets/concept.png)

OpenDAP is an Open Source, Open Hardware Digital Audio Player (DAP) that runs entirely on Linux. This is the root of its working tree: the contributor guide ([`CONTRIBUTING.md`](CONTRIBUTING.md), the rules for every repository, which Claude Code loads through `CLAUDE.md`), the workspace manifest (`manifest.toml`, the list of public repositories) and the bootstrap script.

## Set up

```sh
git clone https://github.com/opendap-project/workspace.git opendap
cd opendap
scripts/bootstrap.sh            # clone every repository you can access
public/tools/env/setup.sh       # install the developer host tools
odw init                        # run again to install pre-commit in every clone
```

- [`manifest.toml`](manifest.toml) lists the public repositories (`[[repository]]`: folder, GitHub repository, visibility); they are always cloned. It also names the private overlay (`[overlay]`), whose own manifest lists the private repositories; each one is cloned only if your git credentials can reach it, and the rest are reported as `skipped`. Nothing prompts for a password.
- `scripts/bootstrap.sh` needs only `git` and `python3` (3.9 or later, as macOS ships it): it clones `tools` first, then runs its `odw init`. Use `--public-only` to skip the private repositories, `--update` to also fast-forward the clean clones, `--dry-run` to see what it would do, `--json` for a machine-readable report (`opendap.workspace-clones/v1`). Its test is `python3 scripts/tests/test_bootstrap.py`.
- Afterwards, `odw init` clones what the manifest gained, `odw update` fast-forwards the clean clones and reports the dirty ones without touching them, and `odw status` reports each clone's branch, ahead/behind and dirty state; `odw manifest check` validates the manifest. Spec: [workspace manifest](https://github.com/opendap-project/tools/blob/main/workspace/docs/specs/workspace-manifest.md).
- `repos.tsv` is the former list, generated from `manifest.toml` (`odw manifest render`) for the tools that still read it, for one release; edit `manifest.toml`, never `repos.tsv`.

## Templates

[`templates/`](templates/) holds the boilerplate every repository shares (agent settings and rules, lint configuration); `odw sync --check` reports copies that drifted and `odw sync --apply` repairs them.

## Former repositories

The `[[former]]` tables of [`manifest.toml`](manifest.toml) map each repository that [RFC 0017](https://github.com/opendap-project/rfcs/blob/main/text/0017-naming-and-topology.md) merged into a root to the folder that holds its content now (`hat-standard` to `public/hats/standard`). Accepted RFCs keep the names they were accepted with; `odw docs rfc-status` reads these tables to find where each of them is recorded.

## Ownership

[`owners.tsv`](owners.tsv) says who owns each public repository (a repository path glob, optionally a path inside it, and GitHub owners). `odw sync` generates every public repository's `.github/CODEOWNERS` from it; edit `owners.tsv`, never a `CODEOWNERS` file.

## Brand

[`assets/brand/`](assets/brand/README.md) holds the OpenDAP project brand: the mark, the wordmark and the vertical lockup in every colour, the construction drawing, the avatar and the rules for using them. Its generator draws them with Blackbird UI's brand engine and tokens, read from Blackbird's pinned export.

## Specifications

[`docs/specs/`](docs/specs/) holds the specifications that span every repository: the [Rust crate architecture](docs/specs/rust-crate-architecture.md).

## Accepted RFCs

The workspace root records here the outcome of each accepted [RFC](https://github.com/opendap-project/rfcs) that changes it.

- [RFC 0003](https://github.com/opendap-project/rfcs/blob/main/text/0003-blackbird-os.md): the operating system is Blackbird OS; it lives in the `blackbird` root's `os/` folder (`public/blackbird`, RFC 0017).
- [RFC 0005](https://github.com/opendap-project/rfcs/blob/main/text/0005-blackbird-ui.md): the design system is Blackbird UI, the `blackbird` root's `ui/` folder.
- [RFC 0007](https://github.com/opendap-project/rfcs/blob/main/text/0007-virtual-devices.md): the virtual devices are the `blackbird` root's `emulator/` folder.
- [RFC 0008](https://github.com/opendap-project/rfcs/blob/main/text/0008-repository-restructure.md): a tool finds another repository through the workspace manifest (`repos.tsv` then, `manifest.toml` since HL-28) or `ODAP_<REPOSITORY>_DIR`; its grouping by audience and domain gave way to RFC 0017's roots.
- [RFC 0016](https://github.com/opendap-project/rfcs/blob/main/text/0016-outdoor-hat.md): the outdoor HAT is the `hats` root's `outdoor/` folder.
- [RFC 0021](https://github.com/opendap-project/rfcs/blob/main/text/0021-committed-visual-outputs.md): the templates roll out the visual-output hooks (`pre-commit/outputs`) and the `.gitattributes` fragment for outputs (`gitattributes/outputs`) to each repository that tracks an `outputs.toml`.
- [RFC 0017](https://github.com/opendap-project/rfcs/blob/main/text/0017-naming-and-topology.md): the workspace keeps its name and is the `workspace` root; the public repositories are the roots the workspace manifest lists (`blackbird`, `host`, `hats`, `libs`, `t1`, `tools`, with `rfcs`, `claude-plugins` and `.github`), each cut from its former repositories.

## License

This repository follows the [REUSE](https://reuse.software) layout: license texts live in `LICENSES/` and `REUSE.toml` maps each path to its license.

- Default (docs): **Creative Commons Attribution-ShareAlike 4.0** (`CC-BY-SA-4.0`)
- `scripts/`: **GNU GPL v3.0 or later** (`GPL-3.0-or-later`)
- `assets/brand/`: the brand assets under **Creative Commons Attribution-ShareAlike 4.0** (`CC-BY-SA-4.0`); their generator and tests, `assets/brand/*.py`, under **GNU GPL v3.0 or later** (`GPL-3.0-or-later`)
- `templates/`: **MIT** (`MIT`)

Copyright © 2026 The OpenDAP Project.
