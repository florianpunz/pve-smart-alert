# ADR 0044: License MIT

- Status: Accepted
- Date: 2026-12-16
- Decided by: the maintainer
- Supersedes: [ADR 0015](0015-license.md)

## Context

[ADR 0015](0015-license.md) licensed the project under AGPL-3.0-or-later and named its own revisit condition: "The maintainer prefers a permissive license. This is cheapest before the first external contribution."

The maintainer decided on 2026-12-16 to license the project under MIT, so that it can spread and find users more easily.

Facts that bear on the change:

- The maintainer is the only author and the only holder of the rights. The tool was written in the maintainer's free time. The only other commit, by Dependabot, changes the version range of a development tool in `pyproject.toml` and creates no rights of its own. No external contribution has been merged.
- For a user who only runs the tool, the AGPL restricted nothing: the tool offers no network service. What a permissive license changes is reuse: organizations with a policy against AGPL software, packagers, and other projects under permissive licenses can take the code.
- The notify bridge loads `PVE::Notify` of Proxmox VE (AGPL-3.0-or-later) at run time. The bridge contains no code of Proxmox VE, and the package does not ship any. Code under MIT may be combined with code under the AGPL; whoever distributes such a combination carries the duties of the AGPL for the part that is under it. Neither the project nor its users are restricted by that.
- One fixture, `tests/fixtures/pvesh/builtin-default`, is derived from `DEFAULT_CONFIG` in `proxmox-notify/src/context/pve.rs`, which is under AGPL-3.0-or-later (`debian/copyright` of `proxmox-notify`: "2019 - 2023 Proxmox Server Solutions GmbH", `AGPL-3.0-or-later`).
- Other fixtures come from projects under LGPL-2.1-or-later, Apache-2.0 and MIT, and keep their licenses ([ADR 0026](0026-recordings-of-scsi-drives-and-of-other-projects.md)).

This record is an engineering decision, not legal advice.

## Options considered

| License | For | Against |
| --- | --- | --- |
| AGPL-3.0-or-later, unchanged | Code can be taken from Proxmox VE and smartmontools. Improvements stay open. | Keeps out organizations that avoid AGPL software, and projects under permissive licenses cannot reuse the code. |
| **MIT** | The most common permissive license, short and widely understood. Anyone can reuse the code. | Forks can be closed. Code from Proxmox VE or smartmontools cannot be copied into the project. |
| Apache-2.0 | Permissive, with a patent grant. | Longer, and asks for a notice of changes. The patent grant matters little for a tool of this kind. |

## Decision

- The project is licensed under the **MIT license**. SPDX identifier: `MIT`; in `debian/copyright` the license is named `Expat`, as Debian names it. The full text is in `LICENSE`. Copyright: 2026 Florian Punz.
- Every source file starts with an SPDX license identifier line, as before ([NFR-20](../../REQUIREMENTS.md)).
- Contributions are accepted under the same license ("inbound equals outbound"). No contributor license agreement.
- The fixtures the maintainer recorded or derived from the maintainer's own recordings, the golden files, the state files and the recordings of the notification configuration of the maintainer's hosts are licensed under MIT, like the code.
- Fixtures of third parties keep their license and are recorded in `tests/fixtures/SOURCES.md`, `THIRD-PARTY-NOTICES.md` and `debian/copyright`. `tests/fixtures/pvesh/builtin-default` stays under AGPL-3.0-or-later, as a fixture derived from Proxmox VE.
- `scripts/make_fixtures.py import` keeps the list of licenses it accepts ([ADR 0026](0026-recordings-of-scsi-drives-and-of-other-projects.md)). Imported data is kept as separate files under their own license, used by the tests only and not installed, so it does not need to be compatible with MIT.
- The change applies from the first release after this record. Versions 0.5.1 and earlier stay available under AGPL-3.0-or-later.

## Consequences

- Anyone can use, change and redistribute the tool, also in closed products, as long as the copyright notice and the license text are kept.
- Code from Proxmox VE, smartmontools or other copyleft projects cannot be copied into the tool. The tool keeps calling them as separate programs and modules, as it does now ([ADR 0003](0003-implementation-language.md), [ADR 0008](0008-notification-integration.md)).
- The repository holds data under several licenses: the project under MIT, and fixtures under their own licenses. `THIRD-PARTY-NOTICES.md` lists them.
- A later change of the license needs the consent of every contributor whose contribution is still in the project.

## Revisit when

- An external contribution is to be merged under terms other than MIT.
- The project is proposed for inclusion in a collection that requires a specific license.
