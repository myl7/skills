---
name: myl7-changelog
description: Write or review changelog entries for users upgrading between stable releases.
---

# Write a changelog

Use the headings, dates, and change categories from [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/).

## Identify stable release tags

List Git tags by their short names.
Match the entire tag name with Python's `re.fullmatch`.
By default, accept a [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html) version without a prerelease identifier.
Allow an optional lowercase `v` as a Git tag prefix.

```regex
v?(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?
```

Both `0.8.0` and `v1.2.3+build.7` qualify.
A tag such as `v1.2.3-rc.1` is a prerelease, even if it also has build metadata.

If the user supplies a TOML configuration file, use its `stable_tag_regex` in place of the default.
For example, this file selects tags such as `release-2026.12`:

```toml
stable_tag_regex = 'release-[0-9]{4}\.(?:0[1-9]|1[0-2])'
```

Use the configured pattern as written, including any prefix it specifies.
If the supplied file or pattern is invalid, report the error before choosing a baseline.
Without a configuration file, use the default directly.

## Choose the versions to compare

- For the first stable release, leave its version section empty.
- For `Unreleased`, compare the current result with the most recent stable release.
- For a later stable release, compare what shipped with the preceding stable release.

Use release history on the target release line to determine which stable release came before the one under review.
Tag names alone do not establish release order for a custom pattern.
If no tag matches in a project with existing releases, ask how it identifies stable tags before treating a release as the first.

Give version sections only to stable releases.
During a beta or release candidate, keep user-visible changes under `Unreleased`.
When the stable version ships, move those entries into its section once.
A prerelease can have downloadable artifacts while the latest release designation stays reserved for stable releases.

## Edit the whole section

1. Identify what users gain, lose, or need to do differently when they upgrade. Check the API, behavior, performance, distributed packages, and user documentation.
2. Remove entries for work that affects only project development, such as test setup or pre-commit hooks. If a CI change repairs a broken distribution package, describe the package fix.
3. Combine successive edits to the same feature into one entry about the result users receive. Drop changes that were fully reverted before release.
4. Add any missing user-visible changes. Check each remaining entry against the same pair of versions.

For example, suppose the last stable release could export reports only as PDF files.
A beta adds CSV export under a menu item called "Download table".
The stable release calls that item "Export CSV".
Write "Added CSV export for reports" under `Added`.
Users upgrading from the last stable release gain a file format and have never seen the beta menu item.
