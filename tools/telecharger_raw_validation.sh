#!/usr/bin/env bash
# Photos from PIXLS.US Play Raw.
# Usage: bash telecharger_raw_validation.sh [--raw directory]
set -u
if ! command -v curl >/dev/null 2>&1; then
  echo "Install curl with your system package manager." >&2
  exit 1
fi
ROOT=$(cd -- "$(dirname -- "$0")/.." && pwd) || exit 1
DEST=""
case "$#" in
  0) DEST="$ROOT/raw" ;;
  1) [[ "$1" != --* && -n "$1" ]] && DEST="$1" ;;
  2) [[ "$1" == --raw && -n "$2" ]] && DEST="$2" ;;
esac
if [[ -z "${DEST:-}" ]]; then
  echo "Usage: $0 [--raw directory]" >&2
  exit 2
fi
mkdir -p -- "$DEST/portrait" "$DEST/paysage" || exit 1
failed=0
download() {
  local group="$1" name="$2" url="$3" source="$4" bytes
  local target="$DEST/$group/$name"
  local tmp
  if [[ -e "$target" ]]; then
    printf 'Already downloaded: %s\n' "$target"
    return
  fi
  tmp=$(mktemp "$DEST/$group/.download.XXXXXXXX") || { failed=$((failed+1)); return; }
  printf '\nDownloading: %s\n' "$name"
  if curl --http1.1 --fail --location --retry 2 --connect-timeout 20 --max-time 240 --output "$tmp" "$url"; then
    bytes=$(wc -c < "$tmp")

    if [[ "$bytes" -ge 1000000 ]] && ! head -c 512 "$tmp" | LC_ALL=C grep -aiEq '<(!doctype[[:space:]]+html|html|head)([[:space:]>])'; then
      mv -n -- "$tmp" "$target"
      rm -f -- "$tmp"
      return
    fi
  fi
  rm -f -- "$tmp"
  printf 'Failed: %s\nManual download: %s\n' "$name" "$source" >&2
  failed=$((failed+1))
}

# Portraits
download portrait 01_Fenny_ciel_couvert.NEF 'https://discuss.pixls.us/uploads/short-url/bRVoXfAIyhlR8BxZ9FKAckbwU30.NEF' 'https://discuss.pixls.us/t/portrait-at-a-live-statue-fair/61227'
download portrait 02_Hung_Pham_golden_hour.ARW 'https://discuss.pixls.us/uploads/short-url/3FNjEQYshbhxgSk8GmWDy0pwwW5.ARW' 'https://discuss.pixls.us/t/cinematic-portrait-in-golden-hour/54881'
download portrait 03_FWinegrower_jeune_garcon.ARW 'https://discuss.pixls.us/uploads/short-url/YOx4EsB5sc9G0pPIaOMg2klvWB.ARW' 'https://discuss.pixls.us/t/portrait-about-a-boy/31431'
download portrait 04_Jacal_portrait_caractere.cr2 'https://pixls-discuss.s3.amazonaws.com/original/2X/0/008de84a1c44360df89fd4ecad35f22f83cf2a5d.cr2' 'https://discuss.pixls.us/t/playraw-hillbilly-portrait/5518'
download portrait 05_Pat_David_Mairi.ORF 'https://drive.google.com/uc?export=download&id=0B21lPI7Ov4CVSU5RTnRWN1h1NnM' 'https://discuss.pixls.us/t/playraw-mairi-troisieme/967'
# CC BY-SA 4.0 replacement for the unavailable Morgin portrait.
download portrait 06_fwolny_portrait_ete.ARW 'https://discuss.pixls.us/uploads/short-url/d3JuA2OONxBY9ssM104GkbfZzmJ.ARW' 'https://discuss.pixls.us/t/summer-portrait/14077'

# Landscapes
download paysage 01_F22_riviere_et_falaises.ORF 'https://discuss.pixls.us/uploads/short-url/uYne1m5WfJC56DDXpVDi7xbkM78.ORF' 'https://discuss.pixls.us/t/blue-river-green-vegetation-grey-cliffs/59327'
download paysage 02_Tim_Wood_foret_brumeuse.RAF 'https://discuss.pixls.us/uploads/short-url/loRshZTw0LM3iq6HI6eaaCiIZsD.RAF' 'https://discuss.pixls.us/t/taiwan-green-forest-landscape/46991'
download paysage 03_MarcoNex_dolomites_coucher_soleil.ARW 'https://discuss.pixls.us/uploads/short-url/cX5o0zop334fwzlvQ1Rlm6nRRgl.ARW' 'https://discuss.pixls.us/t/sunset-in-the-dolomites-color-grading-challenge/23936'
download paysage 04_ejm_grand_canyon.CR2 'https://discuss.pixls.us/uploads/short-url/yObp3CN0PRCkSNYExeugUJx5tTQ.CR2' 'https://discuss.pixls.us/t/a-rather-grand-canyon/32883'
download paysage 05_untim_automne_norvege.cr2 'https://discuss.pixls.us/uploads/short-url/hHR2zb3DIhJJmRXKyzWmROiJhNq.cr2' 'https://discuss.pixls.us/t/autumn-in-norway/48953'
download paysage 06_nonophuran_pins_neige.NEF 'https://discuss.pixls.us/uploads/short-url/pL50KwqZtQvDk5iZeobKs4MGR9t.NEF' 'https://discuss.pixls.us/t/winter-pine-trees-a-bit-of-snow-a-bit-of-sun-light/55263'

for doc in SOURCES.md SOURCES.fr.md; do
  if [[ ! -e "$DEST/$doc" ]]; then
    cp -- "$ROOT/tools/$doc" "$DEST/$doc" || exit 1
  fi
done
# Only regenerate raw.sha256 after intentionally changing and verifying the twelve reference files.
(cd -- "$DEST" && sha256sum --quiet -c "$ROOT/tools/raw.sha256") || exit 1
printf '\nDirectory: %s\nFailures: %s\n' "$DEST" "$failed"
[[ "$failed" -eq 0 ]]
