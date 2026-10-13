# Private AAMLAD reviewer release

**Current release:** [aamlad-2026-review-20261013](https://github.com/avos-rnd/correlation-eigenvalue-calibration/releases/tag/aamlad-2026-review-20261013),
in the private `avos-rnd/correlation-eigenvalue-calibration` repository, source snapshot
`c465c0e402c9f71c2255e8687fc697b8da00e39e`. The release exists and contains the five assets
listed below. For the submission team, use [SUBMISSION_HANDOFF.md](../SUBMISSION_HANDOFF.md). This is an author-review snapshot,
not evidence of conference submission, acceptance or public archival publication. Keep the
repository private and preserve the historical branches and original manuscripts.

## Source snapshot and assets

The release and its package manifest identify the frozen source commit above. Later
handoff-document commits are separate from that scientific snapshot. Do not rewrite this
tag or replace its assets when author metadata changes; prepare a new, identified version.
A package advertised for a later source commit must be refreshed from that commit. The
conference PDF remains anonymous at the owner's request and includes the confirmed
no-competing-interests declaration. It has 13 pages including references.

The assets for this paper are:

| Asset | Purpose |
|---|---|
| `paper1-calibration.pdf` | Current AAMLAD manuscript |
| `paper1-calibration-artifacts.zip` | Source, code, tabular evidence and complete retained records for selected runs |
| `METADATA.txt` | This paper's title, abstract, keywords and source commit |
| `RELEASE_MANIFEST.json` | Exact source snapshot, asset hashes, preparation status and remaining Meteor checks |
| `SHA256SUMS.txt` | Checksums corresponding to the assets actually attached to this release |

The full package includes its own `FILE_MANIFEST.json`, checksums, provenance and byte-only
verification script. Its completeness means retained records for the selected reported runs,
not every generated sample: original C1 window arrays were not retained, and R34 saved selected
upper tails. Keep the disclosure of reviewer-copy sanitization. Do not add the full run arrays
or generated ZIPs to Git history merely to distribute these assets.

The local delivery directory's checksum list covers both papers and additional handoff files.
The combined `aamlad-2026-sources.zip` remains a local handoff file; the individual
release's full artifact ZIP already includes this paper's compilation and scientific sources.
When uploading a subset, derive the release checksum list from the final file bytes for that
subset; every listed asset must be available in the release. Retain the complete outer list
in the local delivery directory. This prevents missing-file errors when checking a single
paper's downloads.

## For maintainers: preparing a later release

These steps concern a future update, not tasks required before uploading the current PDF.
Use a new distinct tag for changed submission files; preserve the existing release.

1. Confirm that `origin/main` is still an ancestor of the reviewed source branch. Refresh
   remote refs before the final write and stop if new remote changes need review.
2. Preserve the untracked `manuscript_journal/main.pdf` and ignored build products. Stage
   only reviewed documentation and metadata; do not switch/reset the current checkout or
   stage all untracked files.
3. Refresh the PDF/source/artifact packages and manifests from the final documentation
   commit. Verify source commit, numerical-byte identity and asset checksums without a new
   scientific rerun. Saved executions remain historical records.
4. Update remote `main` by a fast-forward from the reviewed branch, without force-pushing
   or rewriting history. This can use the source branch as the push source while leaving
   the current local checkout in place.
5. Create a private release at a new distinct reviewed tag, attach the final assets and matching
   checksum list, and verify downloaded file bytes. The release description should lead
   with the current PCA screening manuscript and distinguish the old rejected workshop
   version from it. Do not describe this as a new simulation run.
6. Record the resulting tag, source commit and asset hashes in the project audit. Update
   release navigation only after the release exists. Private repository links are for
   authorized collaborators; send the files directly to external reviewers when needed.

No author list, email, public DOI or accepted-publication metadata should be invented.
The package's confirmed interests declaration and substantive AI disclosure stay intact.
