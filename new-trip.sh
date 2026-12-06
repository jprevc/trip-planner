#!/usr/bin/env bash
# Scaffold a new trip directory in the trips folder from templates.
# Usage: ./new-trip.sh <YYYY-MM> <destination-slug>   e.g. ./new-trip.sh 2026-08 portugal
# Trips folder: $TRIPS_DIR, default ~/Sync/travel.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <YYYY-MM> <destination-slug>" >&2
  exit 1
fi

repo_dir="$(cd "$(dirname "$0")" && pwd)"
trips_dir="${TRIPS_DIR:-$HOME/Sync/travel}"
trip_dir="$trips_dir/$1-$2"

if [[ -e "$trip_dir" ]]; then
  echo "Error: $trip_dir already exists" >&2
  exit 1
fi

mkdir -p "$trip_dir/itinerary" "$trip_dir/checklists"
cp "$repo_dir/templates/trip.yaml"        "$trip_dir/trip.yaml"
cp "$repo_dir/templates/bookings.md"      "$trip_dir/bookings.md"
cp "$repo_dir/templates/decisions.md"     "$trip_dir/decisions.md"
cp "$repo_dir/templates/research.md"      "$trip_dir/research.md"
cp "$repo_dir/templates/map.yaml"         "$trip_dir/map.yaml"
cp "$repo_dir/templates/packing.md"       "$trip_dir/checklists/packing.md"
cp "$repo_dir/templates/before-we-leave.md" "$trip_dir/checklists/before-we-leave.md"

if [[ ! -e "$trips_dir/family.yaml" ]]; then
  cp "$repo_dir/templates/family.yaml" "$trips_dir/family.yaml"
  echo "Created $trips_dir/family.yaml: fill it in before planning."
fi

echo "Created $trip_dir"
echo "Next: open Claude Code in $repo_dir and say what trip you're planning."
