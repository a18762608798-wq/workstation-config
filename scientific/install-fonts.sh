#!/usr/bin/env bash
# Copy the requested font families and their original licensing notes into a project.
set -euo pipefail

if (( $# != 2 )); then
    printf 'Usage: bash %s <project-root> <plot|paper|all>\n' "$0" >&2
    exit 2
fi

BUNDLE_ROOT="$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
TIMES_FONT_DIR="${WORKSTATION_TIMES_FONT_DIR:-$BUNDLE_ROOT/computing/assets/fonts/times-new-roman}"
PROJECT_ROOT="$1"
if [[ ! -d "$PROJECT_ROOT" ]]; then
    printf 'Project root does not exist: %s\n' "$PROJECT_ROOT" >&2
    exit 1
fi
PROJECT_ROOT="$(CDPATH='' cd -- "$PROJECT_ROOT" && pwd)"
PLOT_FILES=(
    computing/assets/fonts/times-new-roman/{times.ttf,timesbd.ttf,timesi.ttf,timesbi.ttf,README.md}
    computing/assets/fonts/stix/{STIXGeneral.ttf,STIXGeneralItalic.ttf,STIXGeneralBol.ttf,STIXGeneralBolIta.ttf,STIXNonUniIta.ttf,LICENSE_STIX}
)
PAPER_FILES=(paper/assets/fonts/noto-serif-cjk/{NotoSerifCJKsc-Regular.otf,NotoSerifCJKsc-Bold.otf,LICENSE})
case "$2" in
    plot) FILES=("${PLOT_FILES[@]}") ;;
    paper) FILES=("${PAPER_FILES[@]}") ;;
    all) FILES=("${PLOT_FILES[@]}" "${PAPER_FILES[@]}") ;;
    *) printf 'Unknown font selection: %s (expected plot, paper or all)\n' "$2" >&2; exit 2 ;;
esac

# Drop the source group prefix so both families land under the project's assets/fonts/.
SOURCES=()
for name in "${FILES[@]}"; do
    source_file="$BUNDLE_ROOT/$name"
    if [[ "$name" == computing/assets/fonts/times-new-roman/*.ttf ]]; then
        source_file="$TIMES_FONT_DIR/${name##*/}"
        if [[ ! -f "$source_file" ]]; then
            printf 'Missing Times New Roman font: %s. Set WORKSTATION_TIMES_FONT_DIR to a directory with licensed copies of all four TTF files.\n' "$source_file" >&2
            exit 1
        fi
    fi
    target_file="$PROJECT_ROOT/${name#*/}"
    if [[ ! -f "$source_file" ]]; then
        printf 'Missing skill bundle dependency: %s\n' "$source_file" >&2
        exit 1
    fi
    if [[ -e "$target_file" || -L "$target_file" ]]; then
        if [[ ! -f "$target_file" ]] || ! cmp -s -- "$source_file" "$target_file"; then
            printf 'Font dependency conflict (not overwritten): %s\n' "$target_file" >&2
            exit 1
        fi
    fi
    SOURCES+=("$source_file")
done

copied=0
for index in "${!FILES[@]}"; do
    name="${FILES[$index]}"
    target_file="$PROJECT_ROOT/${name#*/}"
    if [[ ! -e "$target_file" ]]; then
        mkdir -p -- "${target_file%/*}"
        cp -- "${SOURCES[$index]}" "$target_file"
        copied=$((copied + 1))
    fi
done
printf 'Font dependencies ready: %s (%d copied, %d unchanged)\n' \
    "$PROJECT_ROOT/assets/fonts" "$copied" "$((${#FILES[@]} - copied))"
