# License and privacy audit

Scope: the files published under 03-FrostBloom and the related root README changes. PASS means that no issue was found within the recorded checks.

| Area | Status | Evidence and action |
| --- | --- | --- |
| Project code | PASS | Examined the release Python files, their imports, source history in the working files and dependency boundaries. The scripts implement the project geometry, node graphs, generated masks, Blender capture and encoding. Searches for license headers, external URLs, pasted-source markers and credential patterns found no external code attribution or credential in the shipped scripts. External libraries are dependencies only. |
| Scene and maps | PASS | Inspected Blender data blocks and paths. The scene contains 815 meshes, 834 objects, 12 materials, one node group, 757 actions and three packed procedural PNG masks. Packed bytes match the distributed PNGs. No linked libraries, fonts, sound, movie clips, external cache, or sequencer strips were present. Reopened the release scene and checked evaluated geometry and camera against all 330 approved poses. |
| Preview and font | PASS | Preview uses the project's own viewport and Cycles output. The labels are rasterized Windows Segoe UI Semibold. Microsoft distinguishes rendered text in graphics and video from font-file redistribution. No font data or third-party screenshots were found in the release set. |
| External tools | PASS | Compared release contents against the dependencies listed in THIRD_PARTY_NOTICES.md. Their executables, packages and SDKs are absent. |
| AI-assisted provenance | PASS | The release records the role of AI and limits the asset license to rights the creator can grant. The OpenAI terms do not convey third-party rights. No material provenance problem surfaced in the inspected release files. |
| Personal data and credentials | PASS | Scanned release text and the uncompressed Blender binary for personal paths, identifying metadata and credential patterns. Replaced four residual path fields in the Blender copy with relative references and reopened it. Checked image headers and video/container metadata, and excluded logs, caches, dependencies, local verification scripts and Git settings from the release. Only the established public attribution and account name are published. |
| Universal similarity and legal status | REVIEW REQUIRED | No worldwide source or trademark similarity search, jurisdiction-specific legal opinion or universal copyrightability determination was performed. No specific conflicting work or disputed component was identified in this scoped audit. |

The source package excludes prior design versions, raw render frames and temporary artifacts. The 1080p preview is available as a separate file. GitHub warns above 50 MiB and blocks regular Git files above 100 MiB. [GitHub file size guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
