# ADR 0043: An APT repository on GitHub Pages

- Status: Accepted
- Date: 2026-11-28
- Decided by: the maintainer
- Supersedes: the timing part of [ADR 0013](0013-packaging-and-installation.md) and the placement of the APT repository in [ADR 0017](0017-scope-of-version-1.md); every other part of those records governs as before

## Context

[ADR 0013](0013-packaging-and-installation.md) ships the tool as a Debian package on the GitHub release and plans an APT repository "after version 1.0", so that upgrades arrive with normal system updates. [ADR 0019](0019-repository-hosting.md) leaves the hosting of that repository as a decision of its own.

The maintainer decided on 2026-11-28 that the repository is set up now rather than after 1.0, that it is hosted on GitHub Pages in the project's own `gh-pages` branch, and that it holds the newest version only. This record replaces the timing part of ADR 0013, moves the APT repository from after version 1 into version 1 ([ADR 0017](0017-scope-of-version-1.md)), and answers the question that ADR 0019 leaves open; every other part of those records governs as before.

## Options considered

1. **Release assets only.** The current state: no repository, no automatic upgrades, and the one-command installation downloads a package that apt does not check against a signature.
2. **An APT repository on GitHub Pages.** The `gh-pages` branch of the same repository holds an `apt` directory with `dists`, `pool` and the public key; GitHub Pages serves it over HTTPS. `reprepro` builds and signs the repository in the release workflow. No server to run, and the project stays on the platform that ADR 0019 already chose.
3. **An external APT host** such as PackageCloud or a server of the maintainer. One more service to operate, one more account to trust, for a repository of a few hundred kilobytes.
4. **An unsigned repository with checksums only.** apt would need `trusted=yes` on every host; the checksum would protect only against a corrupted download, and HTTPS would be the only protection against a forged one. A signed repository costs one key and one secret.

## Decision

Option 2.

- The repository is published to the `gh-pages` branch of `florianpunz/pve-smart-alert` and served at `https://florianpunz.github.io/pve-smart-alert/apt`. The branch holds generated content only: `apt/dists`, `apt/pool` and `apt/pve-smart-alert.gpg`, plus an `index.html` that the job copies from `scripts/apt-index.html` and a `.nojekyll`, both written with a publication.
- `reprepro` builds the repository in the `apt` job of `.github/workflows/release.yml`, after the release job has published the `.deb`. The job downloads that exact package from the release, so the repository and the release carry the same bytes.
- Distribution metadata: `Origin` and `Label` are `PVE SMART Alert`, `Suite` and `Codename` are `stable`, the component is `main`, and the architecture is `amd64`. The package itself is `Architecture: all`; reprepro lists it in the `amd64` index.
- Every release replaces the repository; it holds the newest version only. A host that runs `apt upgrade` moves forward, and `apt install pve-smart-alert=<older>` is not possible from the repository. The older package stays downloadable from its GitHub release. A rerun of the job for an older release reads the published version and does nothing when that one is newer, so the repository cannot move backwards.
- The repository is signed with a dedicated key: RSA-4096, signing use only, created on 2026-11-28, expires on 2031-11-27, fingerprint `9F5D D025 6853 BA25 6C3C E2D5 5CB7 C9DD 3634 7C07`. The private part lives in the repository secret `APT_GPG_PRIVATE_KEY`; the workflow imports it, refuses to publish without it, and exports the public part as `apt/pve-smart-alert.gpg`.
- A host adds the public key to `/usr/share/keyrings/` and the repository to `/etc/apt/sources.list.d/` with `signed-by`, so that the key verifies this source only. The installation lines are in [README.md](../../README.md#installation) and on the repository's `index.html`.
- The signing key is separate from every key of another project. A key that signs two projects makes one compromise reach both.

## Consequences

- After the first release that runs the new job, `apt install pve-smart-alert` installs the tool and `apt upgrade` installs every new version. The one-command installation of ADR 0013 stays available for a host without the repository.
- The `gh-pages` branch is generated and is not edited by hand; the workflow replaces its `apt` directory on every release. Its history grows by one commit per release.
- A host cannot roll back to an older version with apt, because the repository keeps only the newest. Rolling back means installing the `.deb` of the older release.
- The release depends on the secret and on GitHub Pages. A missing secret fails the `apt` job after the release itself is published; re-running that job publishes the repository.
- GitHub Pages caches a file for a few minutes, so a new version can appear in `apt update` shortly after the release.
- Renewing the key means a new key, a new secret, and the new public key on every host that uses the repository. The expiry date is in the README, and `apt update` starts to fail near it.
- The repository is one more dependency on a proprietary platform besides the release hosting that ADR 0019 already accepted. Its content is portable: moving it means publishing the same directory elsewhere and changing one URL.

## Revisit when

- A released version has to stay installable after a newer one was published.
- The signing key approaches its expiry on 2031-11-27 or has to be replaced earlier.
- The repository outgrows GitHub Pages, or the project moves off GitHub.
