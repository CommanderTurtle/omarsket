#!/bin/sh
# Re-initialize omarsket after pulling changes into this checkout.
# Run from the checkout root: bash scripts/updating/after-pull.sh
# Zero frills: this is the canonical update sequence, no tests.

set -eu

cd "$(dirname "$0")/../.."

bash scripts/install/build-plugin.sh
omarchy plugin disable omarsket
trap 'omarchy plugin enable omarsket' EXIT
python3 scripts/updating/cache-layout.py
trap - EXIT
omarchy plugin enable omarsket
