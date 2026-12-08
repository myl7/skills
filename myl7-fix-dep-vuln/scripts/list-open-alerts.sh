#!/usr/bin/env bash

if [[ $# -eq 0 ]]; then
    printf 'Usage: %s owner/repo [owner/repo ...]\n' "${0##*/}" >&2
    exit 2
fi

for repo in "$@"; do
    if [[ ! $repo =~ ^[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+$ ]]; then
        printf 'Expected owner/repo, got: %s\n' "$repo" >&2
        exit 2
    fi
done

command -v gh >/dev/null 2>&1 || exit 127

result=0
for repo in "$@"; do
    if alerts=$(gh api --hostname github.com --paginate \
        "repos/$repo/dependabot/alerts?state=open&per_page=100" \
        --jq '.[] | [
            .number, .dependency.package.ecosystem, .dependency.package.name,
            .dependency.manifest_path, .dependency.scope, .dependency.relationship,
            .security_advisory.severity, .security_advisory.ghsa_id,
            .security_vulnerability.vulnerable_version_range,
            .security_vulnerability.first_patched_version.identifier, .html_url
        ] | @tsv'); then
        if [[ -n $alerts ]]; then
            printf '%s\topen\n%s\n' "$repo" "$alerts"
        else
            printf '%s\tclear\n' "$repo"
        fi
    else
        printf '%s\terror\n' "$repo"
        result=1
    fi
done

exit "$result"
