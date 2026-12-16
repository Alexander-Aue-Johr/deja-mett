# Changelog

Diese Datei wird aus Git erzeugt. Jeder Eintrag entspricht genau einem Commit; Betreff, Beschreibung und direkte Tags werden unverändert übernommen.

Stand: `452df099d158b37f36878b87cfc020120ae34edf` · 131 Commits · 171 direkte Tags.

App-Tags versionieren Funktionen; `data/<land>/…` versioniert die jeweilige Datenreihe. Die Nummern beschreiben Bearbeitungsstände, keine Vollständigkeit. Commits ohne Tag gehören ebenfalls zur Historie.

Aktualisieren: `python -B -m tools.update_changelog`
Prüfen: `python -B -m tools.update_changelog --check`

## 131. fix(data-mv): clarify soil and water conditions

`452df09` · 2026-12-16T10:56:47+01:00

Tags: `data/mv/0.3.1`

## 130. docs(changelog): record MV soil and water release

`d8129d5` · 2026-12-14T14:57:16+01:00

Tags: kein direkter Tag

## 129. feat(data-mv): add soil and water measures from 2023

`7fda947` · 2026-12-14T14:56:58+01:00

Tags: `data/mv/0.3.0`

## 128. docs(changelog): record HALM 2020 review corrections

`b49a810` · 2026-12-14T13:24:38+01:00

Tags: kein direkter Tag

## 127. fix(data-he): qualify HALM 2020 evidence and classifications

`e920551` · 2026-12-14T13:24:32+01:00

Tags: `data/he/0.3.1`

## 126. docs(changelog): record HALM 2020 data release

`2b940a3` · 2026-12-14T12:27:33+01:00

Tags: kein direkter Tag

## 125. feat(data-he): add historical HALM 2020 measures

`69b5988` · 2026-12-14T12:27:27+01:00

Tags: `data/he/0.3.0`

## 124. docs(changelog): record organic and genetic resource review

`301e751` · 2026-12-14T09:30:48+01:00

Tags: kein direkter Tag

## 123. fix(data-bb): qualify organic obligations and combinations

`311a7ee` · 2026-12-14T09:30:42+01:00

Tags: `data/bb/0.7.1`, `data/be/0.3.1`

## 122. docs(changelog): record organic and genetic resource releases

`2438439` · 2026-12-13T17:58:10+01:00

Tags: kein direkter Tag

## 121. feat(data-bb): add organic farming and genetic resource measures

`c4b2ee8` · 2026-12-13T17:58:03+01:00

Tags: `data/bb/0.7.0`, `data/be/0.3.0`

## 120. docs(changelog): record KULAP review corrections

`f785196` · 2026-12-13T10:18:05+01:00

Tags: kein direkter Tag

## 119. fix(data-bb): correct KULAP 2020 requirement assignments

`607224a` · 2026-12-13T10:18:00+01:00

Tags: `data/bb/0.6.1`, `data/be/0.2.1`

## 118. docs(changelog): record KULAP and changelog releases

`086b1f8` · 2026-12-12T17:06:11+01:00

Tags: kein direkter Tag

## 117. feat(data-bb): add KULAP 2014 measures from the 2020 directive

`9cb9a6a` · 2026-12-12T17:06:04+01:00

Tags: `data/bb/0.6.0`, `data/be/0.2.0`

## 116. feat(changelog): show commits and version tags

`a2024a8` · 2026-12-12T16:58:07+01:00

Tags: `app/v0.51.0`

## 115. fix(vocabulary): remove unsupported branch thickness qualifier

`4297041` · 2026-12-11T17:13:48+01:00

Tags: `data/bb/0.5.1`

The pollard-willow criterion counts branches without specifying their thickness. Correct the unit note and record the independent review of the Brandenburg cooperative and conservation measures.

## 114. feat(data-bb): add cooperative and contract conservation measures

`7f07fa3` · 2026-12-11T15:55:15+01:00

Tags: `data/bb/0.5.0`

Capture the 2023 cooperative programme and the 2024 open-land and woodland measures with source-linked conditions and payments. Keep the missing combination table and case-specific calculations explicit.

## 113. docs(data-bb): record climate and water source review

`4506ad3` · 2026-12-11T10:11:10+01:00

Tags: kein direkter Tag

Document the independent review of the 2023 measures and their source coverage. Preserve unresolved source conflicts and external dependencies.

## 112. feat(data-bb): add 2023 climate and water measures

`3a8dbef` · 2026-12-11T09:15:57+01:00

Tags: `data/bb/0.4.0`

Capture the five guideline sections as thirteen funded variants, with shared conditions, payments and source anchors. Preserve the 2023 edition and document unresolved source conflicts.

## 111. fix(data-mv): preserve FP 520 source qualifiers

`5ddad8f` · 2026-12-11T03:36:25+01:00

Tags: `data/mv/0.2.1`

Restore the severity condition for weather events and remove an unsupported annual qualifier for the guidance leaflet. Document the independent review of FP 520.

## 110. feat(data): add source editions and MV crop diversification

`5b1cab7` · 2026-12-11T02:33:26+01:00

Tags: `data/mv/0.2.0`

Register the approved source documents and their original components. Capture MV FP 520 with source-linked requirements, payments and combination rules; record the remaining extraction work.

## 109. feat(deploy): publish static versions through interactive SSH

`42ba51c` · 2026-12-09T12:39:31+01:00

Tags: `app/v0.50.0`

Build and verify the site, derive default folder from commit count, and publish a checksummed release atomically without overwriting existing versions. Add a VS Code folder prompt and native OpenSSH authentication, plus corruption and stale-package checks.

## 108. fix(classification): qualify Bayern input and subsidy references

`80b9b45` · 2026-12-09T12:27:38+01:00

Tags: `data/by/0.10.8`

Add scoped references for historical arable conditions, fertilizer and pesticide restrictions, and subsidy context. Preserve deferred and newly stale decisions without reconfirming them.

## 107. fix(classification): add source-qualified Bayern references

`988b67e` · 2026-12-09T03:37:30+01:00

Tags: `data/by/0.10.7`

Record supported land-use, input and subsidy references. Keep decisions made stale by source-context additions separate from current review results.

## 106. docs(review): record Bayern decisions and scoped followups

`345a70e` · 2026-12-09T02:36:29+01:00

Tags: kein direkter Tag

Keep the canonical assertions unchanged. Separate supported, rejected and unclear decisions, and retain the H/F mowing qualifications for targeted followup.

## 105. docs(review): prioritize future packets by relevant topics

`997060c` · 2026-12-09T01:36:57+01:00

Tags: kein direkter Tag

## 104. fix(classification): qualify Bayern fertilizer and idle-land rules

`1efb990` · 2026-12-09T00:50:43+01:00

Tags: `data/by/0.10.6`

Add JRC F1X and G21 references with their source context. Preserve deferred decisions and review progress.

## 103. fix(classification): record qualified grazing activity for Bayern A27

`f4a3809` · 2026-12-08T22:11:22+01:00

Tags: `data/by/0.10.5`

Add the CAPRI GRAS activity reference alongside the existing land-use and JRC mappings. Keep deferred and changed contexts distinct from completed reviews.

## 102. fix(classification): record conditional wildlife work restriction for G28

`d0f1754` · 2026-12-08T18:41:55+01:00

Tags: `data/by/0.10.4`

Add the historical Z16 reference with its annual-work condition. Keep changed review contexts open for recheck.

## 101. fix(classification): qualify Bayern manure and land-use references

`2c6393a` · 2026-12-08T17:28:15+01:00

Tags: `data/by/0.10.3`

Add source-qualified manure, pesticide and grassland references. Retain the review decisions and remaining work without replacing existing assertions.

## 100. fix(classification): add seventeen qualified mappings from round three

`ecf47eb` · 2026-12-08T16:06:05+01:00

Tags: `data/bb/0.3.2`, `data/bw/0.1.1`, `data/he/0.2.3`, `data/ni/0.3.2`, `data/nw/0.10.2`, `data/rp/0.1.2`, `data/sh/0.1.3`, `data/sl/0.2.1`, `data/sn/0.1.2`, `data/st/0.1.1`, `data/th/0.4.1`

Resolve stale reviews and preserve the source scope of conditions, prohibitions and exceptions. Record unresolved contexts without treating them as confirmed mappings.

## 99. fix(classification): add nine qualified mappings from embedding review

`beb5352` · 2026-12-08T14:24:08+01:00

Tags: `data/bb/0.3.1`, `data/hb/0.2.1`, `data/ni/0.3.1`, `data/rp/0.1.1`, `data/sh/0.1.2`, `data/sn/0.1.1`

Preserve prohibitions, exceptions and eligibility conditions as detail references rather than characterizing labels. Keep stale and unresolved review decisions separate from accepted mappings.

## 98. fix(classification): record historical arable-land condition for H20

`7fd2014` · 2026-12-08T14:23:53+01:00

Tags: `data/by/0.10.2`

Add the qualified CAPRI ARAC reference without implying current arable use.

## 97. feat(tasks): add long-text review and combined embedding run

`9014c73` · 2026-11-12T13:24:25+01:00

Tags: `app/v0.49.0`

## 96. feat(tasks): add local embedding preparation and candidate search workflow

`a4fa1ff` · 2026-11-12T13:24:24+01:00

Tags: `app/v0.48.0`

## 95. feat(pdf-atlas): anchor pins to text and add curved light beams

`8936684` · 2026-11-05T12:17:20+01:00

Tags: `app/v0.47.0`

## 94. feat(pdf-atlas): add custom grids, assignment filters and page-local layout

`fcb44c2` · 2026-11-05T12:17:05+01:00

Tags: `app/v0.46.0`

## 93. feat(pdf-atlas): add spatial document overview

`05f7c55` · 2026-11-05T12:16:38+01:00

Tags: `app/v0.45.0`

## 92. feat(review): persist candidate decisions and exchange SCE review packets

`6c5b5ed` · 2026-10-30T19:09:37+01:00

Tags: `app/v0.44.0`

## 91. feat(review): show full requirement text in console output

`3f53a31` · 2026-10-30T16:30:56+01:00

Tags: `app/v0.43.0`

## 90. feat(classification): add local candidate search and retrieval evaluation

`bd4d07b` · 2026-10-30T16:30:37+01:00

Tags: `app/v0.42.0`

## 89. feat(review): flag suspicious requirement texts with source context

`fd121fd` · 2026-10-30T14:38:02+01:00

Tags: `app/v0.41.0`

## 88. fix(data-he): correct D1 drainage classification and source evidence

`eb76976` · 2026-10-30T11:21:56+01:00

Tags: `data/he/0.2.2`

## 87. fix(data-sh): preserve grazing exceptions and correct mowing classifications

`731e5cb` · 2026-10-30T02:24:18+01:00

Tags: `data/sh/0.1.1`

## 86. fix(data-mv): correct DGL exceptions and source conditions

`45e239b` · 2026-10-30T02:17:05+01:00

Tags: `data/mv/0.1.1`

## 85. fix(data-bb): correct AUKM conditions and add combination rules

`fc8a2b0` · 2026-10-29T21:04:35+01:00

Tags: `data/bb/0.3.0`

Preserve variant-specific eligibility and source conflicts when recording the 2026 combination matrix. Keep totals undetermined where the sources do not establish a payment calculation.

## 84. fix(data-hh): preserve commitment conditions and VNS exceptions

`7f50673` · 2026-10-29T20:50:28+01:00

Tags: `data/hh/0.1.1`

Keep commitment transfers and adaptations bound to their source conditions. Preserve VNS permissions and case-specific exceptions, and distinguish Werktage from Arbeitstage.

## 83. feat(data-hh): add AUKM, VNS and summer grazing programmes

`3f34a24` · 2026-10-29T19:01:04+01:00

Tags: `data/hh/0.1.0`

Include the plant-protection compensation scheme and retain programme-specific conditions and sources.

## 82. feat(sources): add Hamburg programme PDFs and acquisition inventory

`569786d` · 2026-10-29T14:55:39+01:00

Tags: kein direkter Tag

## 81. feat(data-sl): complete SEPL V4 procedures 421, 422, 423 and 427

`79890eb` · 2026-10-29T00:59:00+01:00

Tags: `data/sl/0.2.0`

## 80. feat(data-th): expand KULAP annex coverage and classifications

`d1083fc` · 2026-10-28T19:59:37+01:00

Tags: `data/th/0.4.0`

Add source-backed combination links and classification evidence while retaining unresolved source questions.

## 79. fix(data-th): preserve KULAP annex conditions and applicability

`3d8408e` · 2026-10-28T16:09:13+01:00

Tags: `data/th/0.3.1`

Restore organic farming and livestock-conversion conditions, narrow UNB consultation to K2 and correct combination targets.

## 78. feat(data-th): structure KULAP 2022 grassland requirements

`82b8e2c` · 2026-10-23T13:22:33+02:00

Tags: `data/th/0.3.0`

Add grassland facts and rules, shared applicability and variant-specific payment combinations.

## 77. chore(data-th): checkpoint incomplete KULAP grassland imports

`9d5904d` · 2026-10-23T12:08:08+02:00

Tags: kein direkter Tag

Record the M/W/H/BE/G/K source contexts before structured extraction. Applicability assignments and review reasons are missing, so catalogue validation fails at this checkpoint.

## 76. feat(data-th): add KULAP 2022 arable and special measures

`e6a602f` · 2026-10-23T03:19:58+02:00

Tags: `data/th/0.2.0`

Preserve the first-publication conditions, payment alternatives and organic subsidy caps.

## 75. perf(sources): compress processing PDFs and retain viewer originals

`458edcb` · 2026-10-23T02:46:11+02:00

Tags: `app/v0.40.1`

## 74. refactor(sources): separate processing PDFs from viewer assets

`a3f7e75` · 2026-10-23T02:46:09+02:00

Tags: `app/v0.40.0`

Use verified processing copies for extraction and retain compatible originals for the viewer.

## 73. fix(data-he): preserve HIAP alternatives and variant combinations

`0b8bc41` · 2026-10-22T20:03:38+02:00

Tags: `app/v0.39.2`, `data/he/0.2.1`

Separate the GV alternative from the RGV minimum and retain both sanction years. Bind combination rules to their documented payment variants.

## 72. fix(sources): avoid JSON links to absent measure fields

`b1d5ba9` · 2026-10-22T19:53:10+02:00

Tags: `app/v0.39.1`

## 71. fix(data-bb): qualify KULAP 2007 exceptions and classifications

`8640485` · 2026-10-22T19:53:08+02:00

Tags: `data/bb/0.2.1`, `data/be/0.1.1`

Require an issued pesticide permit and bind mowing conditions to their documented triggers.

## 70. feat(data-ni): add NiB-AUM 2021 for Niedersachsen and Bremen

`6498efc` · 2026-10-22T19:52:36+02:00

Tags: `app/v0.39.0`, `data/hb/0.2.0`, `data/ni/0.3.0`

Keep calculated payments separate from their coefficients and preserve conditional combination exclusions.

## 69. feat(sources): use searchable SEPL PDFs and retain originals

`1838382` · 2026-10-22T19:51:02+02:00

Tags: `app/v0.38.0`

Keep the original editions separately and identify the searchable working copies in the PDF viewer.

## 68. feat(data-ni): add NAU/BAU 2010 for Niedersachsen and Bremen

`7268e7a` · 2026-10-22T11:52:25+02:00

Tags: `data/hb/0.1.0`, `data/ni/0.2.0`

## 67. feat(data-he): add HIAP and AGZ from the 2007 directive

`50654ce` · 2026-10-22T08:57:55+02:00

Tags: `data/he/0.2.0`

Preserve historical payment alternatives, contract limits and pending approval conditions.

## 66. feat(data-bb): add KULAP 2007 for Brandenburg and Berlin

`95c8bc2` · 2026-10-22T03:43:37+02:00

Tags: `app/v0.37.0`, `data/bb/0.2.0`, `data/be/0.1.0`

Represent shared state applicability in filters, CSV exports and SQL without duplicating measures.

## 65. feat(sources): add historical BB, HE and NI programme PDFs

`b8c24c6` · 2026-10-22T01:12:25+02:00

Tags: kein direkter Tag

## 64. feat(data): add Saarland programmes and Thueringen KULAP 2023

`8ca1f95` · 2026-10-21T18:46:31+02:00

Tags: `data/sl/0.1.0`, `data/th/0.1.0`

Add Saarland SEPL programmes with 2026 guidance and Thueringen measures
from the original 2023 publication. Keep the unapplied 2024 amendment
explicit and retain edition-specific evidence and payment alternatives.

## 63. feat(data-rp): add four GAP programmes with source evidence

`da5f20c` · 2026-10-21T16:43:23+02:00

Tags: `data/rp/0.1.0`

Add grassland conversion, extensive grassland management, biological
pest control in vineyards and arable margins. Include official sources,
statement-bound classification contexts and payment alternatives.

## 62. feat(data): add BB AUKM, ST MSUL and MV grassland programmes

`3dce946` · 2026-10-21T13:15:39+02:00

Tags: `data/bb/0.1.0`, `data/mv/0.1.0`, `data/st/0.1.0`

Add Brandenburg AUKM 2026, Sachsen-Anhalt commitments starting in 2027
and Mecklenburg-Vorpommern grassland variants. Retain source-specific
conditions, payment alternatives and documented coverage limits.

## 61. feat(data): add NI, SN and SH programmes for 2026

`34be10a` · 2026-10-21T08:38:19+02:00

Tags: `app/v0.36.0`, `data/ni/0.1.0`, `data/sh/0.1.0`, `data/sn/0.1.0`

Add Niedersachsen AUKM, Sachsen AUK and Schleswig-Holstein VNS records
with official PDFs, edition-specific requirements and payment options.
Preserve point-based payment denominators and support gram quantities
without mixing incompatible units.

## 60. feat(data-he): add HALM 2 measures and evidence for 2026

`f4a431a` · 2026-10-21T05:55:37+02:00

Tags: `app/v0.35.1`, `data/he/0.1.0`

Add records from the 2025 directive and supporting 2026 documents with
requirements, payment variants, classification contexts and land-use
code eligibility. Render fence voltage with its own dimension and unit.

## 59. feat(query-lab): add SQL queries and Baden-Wuerttemberg FAKT II

`c83f4e3` · 2026-10-21T04:37:36+02:00

Tags: `app/v0.35.0`, `data/bw/0.1.0`

Project canonical statements into a read-only SQLite dataset with guided
queries, SQL editing and source-linked results. Bundle sql.js locally
and add the 2026 FAKT II records with their official source documents.

## 58. fix(assets): complete the grass model and handle Windows symlink limits

`cae1963` · 2026-10-21T04:36:27+02:00

Tags: `app/v0.34.1`

Bundle the missing farm grass model and texture. Skip symlink-specific
tests only when Windows denies symlink creation, while retaining the
separate path-escape checks.

## 57. feat(filters): expand source-bound subject search

`9d71ce6` · 2026-10-21T03:03:43+02:00

Tags: `app/v0.34.0`, `data/by/0.10.1`, `data/nw/0.10.1`

Add role-specific concepts and statement-bound search coverage. Refine
atlas compositions and register the supplied illustration assets.

## 56. feat(taxonomy): add maximized views and model visibility controls

`94fa32f` · 2026-10-20T20:14:22+02:00

Tags: `app/v0.33.0`

Keep visible models within the atlas viewport and expose a configurable
minimum model size alongside dialog maximization.

## 55. refactor(assets): retire the taxonomy model installer

`0c2052b` · 2026-10-20T18:19:46+02:00

Tags: kein direkter Tag

Remove the one-time installer while retaining asset availability and
integrity checks for the bundled models.

## 54. build(assets): bundle verified taxonomy models and textures

`12aea08` · 2026-10-20T18:14:50+02:00

Tags: `app/v0.32.1`

Include the registered model payloads, textures and downloader with
integrity checks for local atlas rendering.

## 53. feat(taxonomy): add licensed illustrations across classification atlases

`88e22c6` · 2026-10-20T18:13:55+02:00

Tags: `app/v0.32.0`

Register model assets and illustration assignments with source and
license metadata. Render compositions across classification atlases
and validate their assignment semantics.

## 52. feat(tasks): restart local Windows dashboard servers

`6d8920d` · 2026-10-20T18:02:32+02:00

Tags: `app/v0.31.0`

## 51. docs(sources): remove export handover logs from the review report

`ac70555` · 2026-10-20T15:50:11+02:00

Tags: kein direkter Tag

## 50. feat(sources): bundle supplementary PDFs and a download helper

`f43da80` · 2026-10-20T15:49:38+02:00

Tags: `app/v0.30.0`

Include the registered supplementary PDFs and a helper for obtaining
and verifying the original source files.

## 49. feat(sources): resolve classification gaps with supplementary evidence

`818e8fc` · 2026-10-20T15:49:20+02:00

Tags: `app/v0.29.0`, `data/by/0.10.0`, `data/nw/0.10.0`

Register supplementary source documents and bind revised facts and
classification decisions to their evidence. Expose supplements through
the existing source navigation while preserving edition-specific scope.

## 48. docs(classification): remove delivery logs from the review report

`8dedcbc` · 2026-10-20T01:57:45+02:00

Tags: kein direkter Tag

## 47. fix(classification): refine source-bound decisions and applicability

`73f9d93` · 2026-10-20T01:56:30+02:00

Tags: `app/v0.28.1`, `data/by/0.9.0`, `data/nw/0.9.0`

Add missing fact and classification evidence and correct source-specific
roles, alternatives and applicability in the context projection.

## 46. feat(classification)!: unify source-bound contexts and label preferences

`e35b05e` · 2026-10-19T19:18:02+02:00

Tags: `app/v0.28.0`, `data/by/0.8.0`, `data/nw/0.8.0`

Represent CAPRI, JRC, JRC-CSP and animal references through shared
classification contexts. Retain source-specific applicability and review
status, and distinguish display preferences from factual assignments.

BREAKING CHANGE: Unified classification contexts replace legacy measure labels and the separate animal review model.

## 45. fix(taxonomy): align chapter surfaces on a common depth plane

`e6d6dbf` · 2026-10-19T14:22:04+02:00

Tags: `app/v0.27.2`

## 44. test(taxonomy): avoid timestamp rounding in camera assertions

`12c614f` · 2026-10-19T14:19:46+02:00

Tags: kein direkter Tag

## 43. fix(taxonomy): place JRC section parents beside the first tier

`f835d97` · 2026-10-19T14:19:45+02:00

Tags: `app/v0.27.1`

## 42. feat(taxonomy): connect classes with interactive relationship bands

`3c3a090` · 2026-10-19T14:12:55+02:00

Tags: `app/v0.27.0`

## 41. fix(taxonomy): keep wheel zoom consistent across chapter depths

`fffc989` · 2026-10-19T12:56:50+02:00

Tags: `app/v0.26.1`

## 40. feat(taxonomy): add continuous atlas navigation and animal previews

`34d41e3` · 2026-10-19T12:41:37+02:00

Tags: `app/v0.26.0`

Keep navigation continuous across atlas chapters and provide animal
previews alongside readable label placement.

## 39. feat(animals): show groups and nearby models in the atlas

`a106fa4` · 2026-10-19T06:14:51+02:00

Tags: `app/v0.25.0`

Render animal groups and nearby model instances with separate display
planning and resource handling.

## 38. feat(animals): add local Quaternius farm models

`ae9a6a5` · 2026-10-19T06:14:02+02:00

Tags: `app/v0.24.0`

Bundle horse, cow, llama and pug models with their original idle action,
source hashes, conversion settings, previews and CC0 license evidence.

## 37. feat(animals): add eleven CC0 atlas models

`a8ecaac` · 2026-10-19T05:47:37+02:00

Tags: `app/v0.23.0`

Bundle animal models and previews with their source and license records.

## 36. feat(animals): reuse ancestor illustrations for subclasses

`18c6e8e` · 2026-10-19T05:37:28+02:00

Tags: `app/v0.22.0`

Resolve missing illustrations through explicit subclass edges. Keep
statistical groups and other relation types out of model inheritance.

## 35. refactor(animals): extract controls and share browser check setup

`fc54174` · 2026-10-19T05:28:16+02:00

Tags: `app/v0.21.1`

Extract filter markup and review-state handling from app.js. Share
browser setup and reporting, and replace repeated release notes with
focused usage and source documentation.

## 34. feat(animals): add classification filters and atlas illustrations

`1d6c6e1` · 2026-10-19T05:21:33+02:00

Tags: `app/v0.21.0`

Expose animal classification filters and local 3D illustrations in the
taxonomy atlas, with source navigation and licensed assets.

## 33. feat(classification): add source-bound animal references and scope checks

`f12d547` · 2026-10-19T05:21:24+02:00

Tags: `app/v0.20.0`, `data/by/0.7.0`, `data/nw/0.7.0`

Record animal mentions with their role, scope and PDF evidence. Reuse
existing facts and rules, retain unresolved mappings, and validate
review coverage and applicability during catalogue builds.

## 32. feat(taxonomy): add source-backed Eurostat animal categories

`51313ad` · 2026-10-19T05:21:03+02:00

Tags: `app/v0.19.0`

Pin ANIMALS 7.0 with bilingual labels and supporting definitions. Keep
statistical groups, subclasses and reporting units distinct, and build
the registry from local source evidence.

## 31. feat(taxonomy): render the atlas with Three.js and typed CAPRI relations

`f3ab535` · 2026-10-19T03:28:43+02:00

Tags: `app/v0.18.0`

Add an offline WebGL atlas with deterministic layouts, camera controls
and a 2D fallback. Derive typed CAPRI relations from local source evidence
while preserving class identities and existing measure assignments.

## 30. feat(taxonomy): add bilingual labels and depth navigation

`c25b518` · 2026-10-19T03:27:41+02:00

Tags: `app/v0.17.0`

Share German and English display labels across filters and taxonomy views.
Preserve source labels and qualified class IDs, and add section navigation
with keyboard controls and remembered view preferences.

## 29. chore(migrations): retire the relation-context migration

`7476d25` · 2026-10-19T00:00:36+02:00

Tags: kein direkter Tag

Keep the exact migration proof in the preceding commit. Retain the reusable context expander, strict validators and JSON-navigation regression tests without one-off audit tooling in the current tree.

## 28. refactor(relations)!: share repeated rules through canonical contexts

`576a8fa` · 2026-10-19T00:00:29+02:00

Tags: `app/v0.16.0`

Store repeated relation descriptors once and expand them for catalogue
consumers. Preserve relation IDs, evidence, order and conditions, and keep
both the relation and its shared context accessible in the JSON inspector.

BREAKING CHANGE: Canonical relations can reference shared relation contexts.

## 27. chore(migrations): retire the PDF owner-cache migration

`2043ba7` · 2026-10-18T23:56:24+02:00

Tags: kein direkter Tag

Keep the migration and its exact deletion checks in the preceding commit. Retain only the reusable projection, authoring support, scope tests and source-integrity validators in the current tree.

## 26. refactor(sources)!: derive PDF owners from canonical evidence

`2c8d795` · 2026-10-18T23:56:08+02:00

Tags: `app/v0.15.0`

Derive reverse PDF indexes during catalogue loading instead of persisting
them in source annotations. Retain introductory evidence on requirements
and validate source reachability and fact scope.

BREAKING CHANGE: Annotation owners are generated rather than authored fields.

## 25. refactor(sources): retire obsolete snapshot and text-repair migrations

`6d75d74` · 2026-10-18T23:46:09+02:00

Tags: kein direkter Tag

Remove the one-time history retirement checker and the old version-2 patch manifest. Keep general geometry and semantic authoring tools, current-source preservation and reusable data-integrity tests without producing new editorial snapshots.

## 24. refactor(data)!: keep editorial snapshots in Git

`9624593` · 2026-10-18T23:43:45+02:00

Tags: `app/v0.14.0`

Remove editorial revision snapshots from canonical records while preserving
historical funding periods and document editions. Validate current source
references and keep earlier editorial states accessible in Git.

BREAKING CHANGE: Canonical JSON no longer contains editorial history fields.

## 23. chore(history): retain the visual identity backport checkpoint

`c7e75d6` · 2026-10-18T20:52:00+02:00

Tags: kein direkter Tag

Empty checkpoint after visual identity and server tasks were backported.

## 22. chore(history): retain the deployment documentation checkpoint

`cdfbe30` · 2026-10-18T20:19:12+02:00

Tags: kein direkter Tag

Empty checkpoint after deployment documentation was backported.

## 21. chore(history): retain the follow-up history checkpoint

`0e5b797` · 2026-10-18T20:12:20+02:00

Tags: kein direkter Tag

Empty checkpoint after the version documentation was backported.

## 20. chore(history): retain the version-history checkpoint

`2d035eb` · 2026-10-18T20:11:35+02:00

Tags: kein direkter Tag

Empty checkpoint after the version documentation was backported.

## 19. docs(history): explain archive imports and history editing

`a54cf36` · 2026-10-18T20:11:05+02:00

Tags: kein direkter Tag

## 18. feat(sources)!: add PDF target guides and retire review tools

`a6e6941` · 2026-10-18T19:58:36+02:00

Tags: `app/v0.13.0`

Add clickable guides for selected evidence outside the visible PDF
area. Prevent cached application modules from mixing incompatible
release files after an update.

Remove the temporary assignment comparison workspace and its
server-side feedback support while retaining the canonical catalogue.

BREAKING CHANGE: Remove the assignment review page and its comment API.

## 17. fix(review): repair feedback requests and comparison groups

`cf14810` · 2026-10-18T19:58:25+02:00

Tags: `app/v0.12.1`

Calling the native fetch function with the wrong receiver can prevent
comments from loading or saving. Preserve its global receiver and
resolve the feedback endpoint relative to the dashboard URL.

Refine comparison groups and carry existing comments across the
revised grouping without changing canonical assignments.

## 16. feat(review): add assignment comparison and persistent comments

`ab1f8e8` · 2026-10-18T19:58:16+02:00

Tags: `app/v0.12.0`

Provide a separate workspace for comparing manual classification
assignments with catalogue evidence. Group related cases and reuse
the existing PDF, JSON and taxonomy views.

Store reviewer comments through a local API without writing review
choices back into canonical country data.

## 15. feat(taxonomy): add class navigation and scoped search

`fdff1b3` · 2026-10-18T19:58:06+02:00

Tags: `app/v0.11.0`

Show classification definitions and hierarchies in a taxonomy dialog
with separate PDF and JSON actions. Include measure counts without
counting repeated evidence as additional measures.

Allow catalogue searches to target measure codes, titles or
requirement text while leaving country records unchanged.

## 14. feat(server): support HTTPS for the local dashboard

`5c48049` · 2026-10-18T19:57:53+02:00

Tags: `app/v0.10.0`, `data/by/0.6.4`, `data/nw/0.6.4`

Allow the local server to use an explicit certificate, private key
and public URL. Handle bind addresses and ports explicitly and
serve application files with the appropriate content types.

Apply source-backed CSP assignment corrections and expose animal
references in fact segments without changing original source PDFs.

## 13. chore(audits): remove completed review artifacts

`ac33233` · 2026-10-18T19:57:43+02:00

Tags: kein direkter Tag

Remove one-off audit reports, revision scripts and their dedicated
tests after their results have been incorporated into canonical data.
Keep the application behavior and reusable validation tools.

## 12. feat(developer): add catalogue inspection filters

`463ee96` · 2026-10-18T19:57:32+02:00

Tags: `app/v0.9.0`, `data/by/0.6.3`, `data/nw/0.6.3`

Add optional filters for catalogue version, stored subject IDs and
coverage notes. Apply them consistently to measure results,
combination axes and CSV exports.

Record catalogue versions and development history. Consolidate
confirmed duplicate facts while retaining predecessor references
and distinct source-backed statements.

## 11. feat(facts): link individual fact segments to canonical JSON

`5c941b9` · 2026-10-18T19:57:21+02:00

Tags: `app/v0.8.0`, `data/by/0.6.2`, `data/nw/0.6.2`

Make subject, operator, value and unit segments address their actual
JSON fields while preserving access to the complete fact.

Add hierarchical class selection and evidence-bound multi-value
filters. Correct affected source interpretations and keep documented
exceptions distinct from unreviewed cases.

## 10. fix(data): reconcile animal filters and classification assignments

`d097a4e` · 2026-10-18T19:57:10+02:00

Tags: `data/by/0.6.1`, `data/nw/0.6.1`

Animal filters and classification selections omit different
source-backed measures. Correct the affected BY and NW assignments
and add missing animal references to the relevant existing facts.

Retain justified differences where an animal is mentioned only in
a prohibition or where the source does not support a narrower class.

## 9. feat(classifications): add JRC-CSP facets and CSV export

`6af4e88` · 2026-10-18T19:57:01+02:00

Tags: `app/v0.7.0`, `data/by/0.6.0`, `data/nw/0.6.0`

Add JRC-CSP alongside CAPRI and JRC, and connect classification
assertions to their supporting facts and rule branches. Match facet
conditions within the same evidence context rather than across
unrelated requirements.

Export the complete filtered measure selection as CSV and extend
classification coverage for the existing BY and NW records.

## 8. feat(filters): share typed conditions across catalogue views

`9f124a2` · 2026-10-18T19:56:52+02:00

Tags: `app/v0.6.0`, `data/by/0.5.2`, `data/nw/0.5.2`

Use the same advanced filters for measures and combinations. Add
controlled labels, typed subject roles and explicit AND/OR grouping
so available conditions retain their meaning in either view.

Preserve distinct animal groups, units and original source wording
when normalizing existing facts.

## 7. perf(sources): reuse PDF and JSON views across source selections

`9af591c` · 2026-10-18T19:56:38+02:00

Tags: `app/v0.5.1`, `data/by/0.5.1`, `data/nw/0.5.1`

Repeated source selections rebuild views and duplicate pending loads.
Reuse rendered pages and JSON trees, share identical requests and
highlight all regions belonging to the selected source.

Replace superseded requirement summaries with source-bound successors
while retaining their history and correcting affected BY and NW data.

## 6. feat(requirements): separate direct, inherited and shared rules

`a6c4848` · 2026-10-18T19:56:26+02:00

Tags: `app/v0.5.0`, `data/by/0.5.0`, `data/nw/0.5.0`

Record explicit requirement applicability instead of inferring it from
combination links or reuse counts. Show each scope in its own detail
panel and open the correct panel when navigating back from a source.

Extend the BY and NW source coverage, including historical Bavarian
editions, and retain edition-specific payment and eligibility limits.

## 5. fix(data): correct source conditions and payment boundaries

`9d7472d` · 2026-10-18T19:56:16+02:00

Tags: `app/v0.4.0`, `data/by/0.4.0`, `data/nw/0.4.0`

Some requirements use incorrect comparisons, reference areas
or conditions from combination-table footnotes.

Correct the affected BY and NW records against their source
passages. Distinguish payment ceilings from regular premiums
in summaries and filters so limits are not treated as payouts.

## 4. feat(sources): connect dashboard details with PDF and JSON

`5ac4407` · 2026-10-18T19:56:08+02:00

Tags: `app/v0.3.0`, `data/by/0.3.0`, `data/nw/0.3.0`

Source navigation needs to identify the specific field behind
a requirement, payment or interpretation.

Add field-level navigation between dashboard details, PDF
highlights and the canonical JSON tree. Reveal collapsed targets
and preserve the source selection when returning to a detail.
Also repair fragmented requirements and incorrect source links.

## 3. feat(requirements): add structured facts and split PDF views

`f0bf50b` · 2026-10-18T19:56:01+02:00

Tags: `app/v0.2.0`, `data/by/0.2.0`, `data/nw/0.2.0`

Some requirement conditions are only available in source text
and cannot be filtered individually.

Represent these conditions as facts and rules with a readable
semantic view. Display the PDF beside the dashboard and refine
source highlights for comparison with the original wording.

## 2. feat(catalogue): add the initial BY and NW measure browser

`a3abb6e` · 2026-10-18T19:55:53+02:00

Tags: `app/v0.1.0`, `data/by/0.1.0`, `data/nw/0.1.0`

Provide a local browser for the supplied Bavarian and
North Rhine-Westphalian programme documents.

Connect requirements, payments and combination rules to their
PDF evidence. Include catalogue generation and a local server.

## 1. docs: add the project README

`52e525e` · 2026-10-18T19:34:35+02:00

Tags: kein direkter Tag
