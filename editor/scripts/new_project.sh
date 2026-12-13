#!/usr/bin/env bash
# Usage: new_project.sh <project_dir>
set -euo pipefail
D="$1"
mkdir -p "$D"/{RAW,REFERENCES,SFX,EXPORT,WORK/frames,WORK/storyboard}
echo "Project folders ready in $D (RAW, REFERENCES, SFX, WORK, EXPORT)"
