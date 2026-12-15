#!/usr/bin/env bash
set -euo pipefail

SITE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUTPUT="${1:?Usage: package-pages.sh <output-directory>}"
OUTPUT="$(realpath -m "$OUTPUT")"

if [[ "$OUTPUT" == "$SITE_ROOT" ]]; then
  echo "Refusing to use the site root as the artifact directory." >&2
  exit 1
fi

case "$OUTPUT" in
  "$SITE_ROOT"/*)
    if [[ "$(dirname "$OUTPUT")" != "$SITE_ROOT" ]]; then
      echo "The artifact directory must not be nested inside site content." >&2
      exit 1
    fi
    ;;
esac

for required_file in index.html favicon.svg CNAME; do
  if [[ ! -f "$SITE_ROOT/$required_file" ]]; then
    echo "Required file is missing: $required_file" >&2
    exit 1
  fi
done

for required_directory in assets css js; do
  if [[ ! -d "$SITE_ROOT/$required_directory" ]]; then
    echo "Required directory is missing: $required_directory/" >&2
    exit 1
  fi
done

if [[ "$(<"$SITE_ROOT/CNAME")" != "adrj-dev.astrobit.me" ]]; then
  echo "CNAME must contain exactly: adrj-dev.astrobit.me" >&2
  exit 1
fi

if [[ -e "$OUTPUT" ]]; then
  echo "Refusing to overwrite existing artifact directory: $OUTPUT" >&2
  exit 1
fi

OUTPUT_PARENT="$(dirname "$OUTPUT")"
mkdir -p "$OUTPUT_PARENT"
STAGING="$(mktemp -d "$OUTPUT_PARENT/.pages-stage.XXXXXX")"
trap 'rm -rf "$STAGING"' EXIT

cp "$SITE_ROOT/index.html" "$SITE_ROOT/favicon.svg" "$SITE_ROOT/CNAME" "$STAGING/"
cp -R "$SITE_ROOT/assets" "$SITE_ROOT/css" "$SITE_ROOT/js" "$STAGING/"
mv "$STAGING" "$OUTPUT"
trap - EXIT
