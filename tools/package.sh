# package.sh : make the xdelta patch, apply it to the untouched source and compare with the build
# XDELTA3_EXE = path of xdelta3 (3.x), default: xdelta3 on the PATH
cd "$(dirname "$0")/.." || exit 1
V=$(cat VERSION); S="Real Robot Regiment (Japan).bin"; B="work/output/Real Robot Regiment (English v$V).bin"; P="work/output/Real Robot Regiment (English v$V).xdelta"; T=work/output/patched_check.bin
X="${XDELTA3_EXE:-xdelta3}"
"$X" -e -f -9 -S none -B 268435456 -s "$S" "$B" "$P" && "$X" -d -f -B 268435456 -s "$S" "$P" "$T" && cmp "$T" "$B" && echo "patch verified" || exit 1
rm "$T"; ls -l "$P"; md5sum "$S" "$B" "$P" | tee work/output/checksums.md5; sha1sum "$S" "$B" "$P"
