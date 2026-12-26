#!/bin/bash
# stubbed tests for step 1.1c; needs no root and runs no real build command
#
# Copies the cb- scripts into a temporary directory, points their paths there, and
# replaces every workflow step and system command with a stub that logs its call.
#
# usage: test_step1.1c.sh CROSSBUILD_TOOLS_DIR HEADER_DIR
set -u
src=$(cd "$1" && pwd) hdr=$(cd "$2" && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/cb-test.XXXXXX") ; trap 'rm -rf -- "$T"' EXIT
pass=0 fail=0
arm64=aarch64-unknown-linux-gnu

ok() { if [ "$2" = "$3" ] ; then pass=$((pass+1)) ; echo "ok    $1"
       else fail=$((fail+1)) ; echo "FAIL  $1: expected [$2], got [$3]" ; fi ; }

mkdir -p "$T"/{sbin,bin,state,stock,www/packages,mnt} "$T/crossdev/cross-$arm64" "$T/usr/$arm64"/{usr/sbin,root,etc}
cp "$hdr"/script_header_joetoo* "$T/sbin/"
for f in "$src"/cb-* ; do [ -f "$f" ] && cp "$f" "$T/sbin/" ; done
mkdir "$T/crossbuild-tools"
cp -r "$src"/local.* "$src"/cb-*.local "$src"/mk*-files "$T/crossbuild-tools/"
cp "$src/cb-layout-device-configs/cb-layout-device_nvme.plain.template.conf" "$T/crossbuild-tools/cb-layout-device.conf"
sed -i 's/^verbosity=.*/verbosity=3/' "$T/crossbuild-tools/cb-layout-device.conf"   # as already installed
echo 'BUILD=test' > "$T/crossbuild-tools/BUILD" ; echo 'BPN=crossbuild-tools' > "$T/crossbuild-tools/BPN"

cat > "$T/stubs" <<X
stub() { echo "RUN \$*" >> "$T/calls" ; [ "\${FAIL_AT:-}" != "\$1" ] ; }
for _c in "\${command_sequence[@]}" cb-mount validate-image ; do
    _w=\${_c%% *} ; case "\$_w" in FEATURES*|*TARGET}*) continue ;; esac
    eval "\$_w() { stub \$_w \"\\\$@\" ; }"
done
validate_prerequisites() { BOARD=\${UPDATEIMAGE%%_*} ; validate_target "\$BOARD" ; }
validate_device() { : ; }
assign_BOARD_and_OUTPUTDEVICE_derived_variables() { : ; }
X
for f in "$T"/sbin/cb-* ; do
    sed -i -e "s#\${TARGET}/usr/sbin#\${TARGET}/@SBIN@#g" -e "s#/usr/sbin/#$T/sbin/#g" -e "s#@SBIN@#usr/sbin#g" \
        -e "s#/etc/\${BPN}#$T/\${BPN}#g" -e "s#/etc/crossbuild-tools#$T/crossbuild-tools#g" \
        -e "s#/usr/\${TARGET}#$T/usr/\${TARGET}#g" -e "s#/usr/\${BOARD}#$T/usr/\${BOARD}#g" \
        -e "s#/root/bin/#$T/state/#g" -e "s#/var/db/repos/crossdev#$T/crossdev#g" -e "s#/mnt/#$T/mnt/#g" \
        -e "s#/home/\${user}/sbc-stockpile#$T/stock#g" -e "s#^webroot=.*#webroot=$T/www#" \
        -e 's/^checkroot$/:/' -e 's/^clear$/:/' "$f"
done
for f in cb-mkenv cb-mkimg cb-mkdev cb-mkupd cb-layout-device ; do
    sed -i "0,/^separator .*(process_cmdline)/s##source $T/stubs ; &#" "$T/sbin/$f"
done
for c in mount umount losetup eselect emerge quickpkg crossdev wget chroot arch-chroot sfdisk cryptsetup \
         wipefs dd chattr blkid lsblk joetoo-sbc-list armv6j-unknown-linux-gnueabihf-emerge ; do
    printf '#!/bin/sh\necho "RUN %s $*" >> "%s"\n' "$c" "$T/calls" > "$T/bin/$c"
done
printf '#!/bin/sh\necho "/dev/sda1 %s/mnt/gentoo ext4 rw,relatime"\n' "$T" > "$T/bin/findmnt"
chmod +x "$T"/bin/* "$T"/sbin/cb-*
export JOETOO_HEADER_DIR="$T/sbin" PATH="$T/bin:$T/sbin:$PATH" TERM=xterm COLUMNS=100
unset verbosity DEBUG QUIET LOGGING ; cd "$T" || exit 1

run() # run a command; set rc, steps (number of stubbed calls) and noise (unexpected errors)
{
    : > calls ; "$@" > out 2>&1 < /dev/null ; rc=$?
    steps=$(grep -c RUN calls)
    noise=$(grep -ciE 'command not found|no such file|syntax error|Deprecated:|integer expression' out)
}

b=bcm2711-rpi-4-b
run cb-mkenv -b $b -n ;               ok "cb-mkenv runs all steps" "0 30 0" "$rc $steps $noise"
ok "cb-mkenv passes the board name" "RUN cb-umount $b" "$(head -1 calls)"
FAIL_AT=eselect-profile run cb-mkenv -b $b -n ; ok "a failed step stops the sequence" "1 9" "$rc $steps"
run cb-mkenv -b $b -n -r ;            ok "-r retries the failed step" "0 RUN eselect-profile" "$rc $(head -1 calls)"
FAIL_AT=cb-umount run cb-mkenv -b $b -n ; run cb-mkenv -b $b -n -r
ok "-r retries step 0" "0 30" "$rc $steps"
run cb-mkenv -b $b -n20 ;             ok "-20 starts at step 20" "0 10" "$rc $steps"
run cb-mkenv -b $b -nc ;              ok "-c stops after cb-setup" "0 3" "$rc $steps"
run cb-mkenv -b nosuch -n ;           ok "an unknown board is refused" 1 "$rc"
run cb-mkimg -b $b -n ;               ok "cb-mkimg runs all steps" "0 7 0" "$rc $steps $noise"
run cb-mkupd -u bcm2708-rpi-b_x.img -n ; ok "cb-mkupd runs all steps" "0 24 0" "$rc $steps $noise"
ok "cb-mkupd enters the update chroot" 1 "$(grep -c 'RUN cb-chroot-upd bcm2708-rpi-b' calls)"
ok "cb-mkupd has its own status file" yes "$([ -f state/mkcrossbuildupd_status ] && echo yes)"
run cb-mkdev -b $b -o /dev/sdz -n ;   ok "cb-mkdev runs all steps" "0 6 0" "$rc $steps $noise"
run cb-mkdev -b $b ;                  ok "cb-mkdev without -o shows usage" "1 0" "$rc $(grep -c 'RUN cb-' calls)"
run cb-layout-device -b $b -o /dev/sdz -n ; ok "cb-layout-device runs all steps" "0 9 0" "$rc $steps $noise"
ok "an old config file does not hide messages" 1 "$(grep -c 'layout complete' out)"
run cb-dashboard ;                    ok "cb-dashboard runs cleanly" "0 0" "$rc $noise"
ok "cb-dashboard hides empty sections" 0 "$(grep -cE 'other mounts|in show-mounts' out)"
ok "cb-dashboard reports read-write mounts" 1 "$(grep -c 'is mounted.*rw.*with fs_type' out)"
run cb-populate-env $b ;              ok "cb-populate-env succeeds" "0 0" "$rc $noise"
ok "board settings go into the image" "export cb_BOARD=$b" "$(head -1 "usr/$arm64/root/.cb-config")"
ok "the image gets the current header" same "$(cmp -s "$hdr/script_header_joetoo" "usr/$arm64/usr/sbin/script_header_joetoo" && echo same)"
ok "the image gets cb-compat-functions" yes "$([ -x "usr/$arm64/usr/sbin/cb-compat-functions" ] && echo yes)"

echo "$pass passed, $fail failed" ; [ $fail -eq 0 ]
