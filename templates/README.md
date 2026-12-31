# Templates

The boilerplate every OpenDAP repository shares, kept once. [`sync.toml`](sync.toml) says which template goes to which path of which repositories; `odw sync --check` reports drift and `odw sync --apply` repairs it ([workspace sync](https://github.com/opendap-project/tools/blob/main/workspace/docs/specs/workspace-sync.md)). Edit a template here, never its copies.

| Template | Copied to |
|---|---|
| `claude/settings.json` | `.claude/settings.json` of every public repository |
| `markdownlint-cli2.jsonc` | `.markdownlint-cli2.jsonc` of every public repository |
| `claude/rules/*.md` | `.claude/rules/` of the repositories that work in that domain (KiCad, FreeCAD, Blender, exports, firmware, simulation) |
| `gitignore/*`, `gitattributes/*` | The managed block at the top of each repository's `.gitignore` and `.gitattributes`, fragment by fragment according to what the repository tracks (KiCad, FreeCAD, Blender, Rust, Python, CAD binaries in LFS, visual outputs declared by an `outputs.toml`) |
| `../owners.tsv` (generated, not copied) | `.github/CODEOWNERS` of the workspace and of every public repository, rendered by the `codeowners` generator |
| `sync.toml` `[[block]]` for `.pre-commit-config.yaml`, `pre-commit/outputs` | The managed block at the end of the pre-commit configuration of each listed repository: the odw check hooks rendered from its `check.toml` files (generator `odw-check`, tools [workspace sync](https://github.com/opendap-project/tools/blob/main/workspace/docs/specs/workspace-sync.md#odw-check-hooks)), and the visual-output hooks of [RFC 0021](https://github.com/opendap-project/rfcs/blob/main/text/0021-committed-visual-outputs.md) where the repository tracks an `outputs.toml` |
| `github/profile.md.in`, `github/profile.toml` (generated, not copied) | `.github`'s `profile/README.md`, the organisation profile: the prose of `profile.md.in` with the repository table rendered from `profile.toml` and the workspace manifest and the license table from `licensing.toml` (generator `profile`) |
| `../CONTRIBUTING.md`, `../assets/concept.png` (copied byte for byte) | `.github`'s `CONTRIBUTING.md` and `profile/concept.png` (generator `copy`) |
| `claude/contributor` | The managed block after the title and first paragraph of each public repository's `CLAUDE.md`: the link to the contributor guide |

[`licensing.toml`](licensing.toml) is the license policy as data (`opendap.licensing/v1`): the contributor guide's "Licensing" rule in words, the profile's license table, `odw license check` holds each repository's `REUSE.toml` to it and `odw license policy` prints it ([licensing check](https://github.com/opendap-project/tools/blob/main/workspace/docs/specs/license.md)). It is read, not copied.

An overlay of the workspace may carry its own `templates/sync.toml` for the boilerplate only its repositories share; `odw sync` applies it to the repositories that overlay lists and nowhere else, and takes the shared templates from this folder ([overlay template sets](https://github.com/opendap-project/tools/blob/main/workspace/docs/specs/workspace-sync.md#overlay-template-sets)).

`.pre-commit-config.yaml` profiles and `REUSE.toml` skeletons generated from the policy follow.
