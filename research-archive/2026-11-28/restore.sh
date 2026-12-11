#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
outfile="${1:-p4-dwd-real-results-2026-11-28.zip}"
cat "$here"/parts/p4-dwd-results.zip.part* > "$outfile"
printf '%s  %s\n' '406a90b64f0ff04984c691dd84292dfa15148f407b3955b9eb1e3830fce621d2' "$outfile" | sha256sum --check -
echo "Verified original ZIP: $outfile"
echo "Extract with: unzip -q \"$outfile\" -d outputs"
