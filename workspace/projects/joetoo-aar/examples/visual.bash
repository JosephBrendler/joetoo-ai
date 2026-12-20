#!/bin/bash
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# visual.bash - exercise the Joetoo reporting family in a real terminal
# run from the joetoo-aar project root with bash --noprofile --norc
# the two functions below can move together to an ash demonstration
# once the shared header supplies j_aar. Leave the Bash launcher here

# refuse sourcing before defining functions or changing the caller's state
if [[ ${BASH_SOURCE[0]} != "$0" ]]; then
    printf '%s\n' 'Run visual.bash in a fresh Bash process.' >&2
    return 2
fi

# BEGIN portable demonstration
_aar_visual_case() # Check one result before another call replaces it
{
    avc_ret=0
    _avc_rc=0

    # the first two words describe the result we expect. After shift,
    # "$@" starts with the j_aar options, followed by level, label,
    # command and arguments. Quoting keeps a multiword label together
    _avc_expected=$1
    _avc_mask=$2
    shift 2

    # false is deliberate in cases 02 and 06. Capture the original status
    # before printf replaces it. A successful test can include a failed
    # action, provided both the action and its report match the prediction
    j_aar "$@" || _avc_rc=$?
    printf '  rc=%s action=%s mask=%s detail=%s\n' \
        "$_avc_rc" "$aar_action_rc" "$aar_report_ret" "$aar_detail" || avc_ret=1

    # with healthy reporting the aggregate equals the original action
    # status. A failed action alone sets bit 0 and leaves detail clear
    if [ "$_avc_rc" != "$_avc_expected" ] ||
       [ "$aar_action_rc" != "$_avc_expected" ] ||
       [ "$aar_report_ret" != "$_avc_mask" ] || [ "$aar_detail" != 0 ]; then
        printf '  expected rc=%s action=%s mask=%s detail=0\n' \
            "$_avc_expected" "$_avc_expected" "$_avc_mask" >&2
        avc_ret=1
    fi
    unset _avc_rc _avc_expected _avc_mask
    return "$avc_ret"
}
# @usage _aar_visual_case EXPECTED_RC EXPECTED_MASK J_AAR_ARGS...
# @args First two values are trusted test expectations from demonstrate_aar
# @ret 0 for a matching result and successful summary write, 1 otherwise
# @deps j_aar, printf
# @vars Reads aar_action_rc, aar_report_ret and aar_detail. Publishes avc_ret

demonstrate_aar() # Show nine reporting cases without changing caller settings
{
    daav_ret=0
    # run the cases together in a subshell. Settings and published results
    # disappear when it exits, even if the caller uses custom messages
    (
        LOGGING=$FALSE DEBUG=$FALSE QUIET=$FALSE INTERACTIVE=$FALSE
        verbosity=$notice loglevel=$notice UNICODE_DISABLE=$FALSE
        unset aar_ok_msg aar_err_msg
        _daav_errors=0

        # silent actions produce no output of their own. Their result
        # belongs on the announcement line. Count failures without retry
        _aar_visual_case 0 0 --no-diagnose --no-after "$notice" '01 Success' true ||
            _daav_errors=$(( _daav_errors + 1 ))
        _aar_visual_case 1 1 --diagnose --no-after "$notice" '02 Expected failure' false ||
            _daav_errors=$(( _daav_errors + 1 ))

        # printf supplies its own newline. The result gets a separate line
        _aar_visual_case 0 0 --before --after "$notice" '03 Output' \
            printf '%s\n' 'Payload on its own line' ||
            _daav_errors=$(( _daav_errors + 1 ))

        # preserve the leading space in the header's no_msg sentinel.
        # Empty strings would select the default descriptive text instead
        aar_ok_msg="$no_msg" aar_err_msg="$no_msg"
        _aar_visual_case 0 0 --no-after "$notice" '04 Icon only' true ||
            _daav_errors=$(( _daav_errors + 1 ))
        unset aar_ok_msg aar_err_msg

        # request the direct right_status path without the handle_result sentinel
        _aar_visual_case 0 0 --no-after --no-descriptive "$notice" '04b Direct indicator' true ||
            _daav_errors=$(( _daav_errors + 1 ))
        # retrospective announcement follows the action's own output
        _aar_visual_case 0 0 --no-before "$notice" '04c After only' \
            printf '%s\n' 'Payload before retrospective report' ||
            _daav_errors=$(( _daav_errors + 1 ))

        # request ASCII even in a Unicode terminal. Compare the green Ok
        # with the red !! at the same position in the right margin
        UNICODE_DISABLE=$TRUE
        _aar_visual_case 0 0 --no-after "$notice" '05 ASCII success' true ||
            _daav_errors=$(( _daav_errors + 1 ))
        _aar_visual_case 1 1 --no-after "$notice" '06 ASCII failure' false ||
            _daav_errors=$(( _daav_errors + 1 ))

        # debug exceeds notice verbosity. Only our own numeric summary
        # should follow this heading, even though true still runs
        printf '%s\n' '07 Filtered (only the numeric line should follow)' || exit 1
        _aar_visual_case 0 0 --no-after "$debug" 'UNEXPECTED VISIBLE OUTPUT' true ||
            _daav_errors=$(( _daav_errors + 1 ))

        printf 'Unexpected case results = %s. Inspect colors and alignment.\n' \
            "$_daav_errors" || exit 1
        [ "$_daav_errors" -eq 0 ] || exit 1
        unset _daav_errors
    ) || daav_ret=1
    return "$daav_ret"
}
# @usage demonstrate_aar
# @ret 0 when all nine numeric checks pass and summaries print, 1 otherwise
# @deps _aar_visual_case, printf, true, false
# @vars Reads the initialized header settings. Publishes daav_ret
# @rule Check rendering by eye even when the numeric checks pass
# @cont Run with terminal input, output and diagnostics attached
# END portable demonstration

# Bash launcher for the development checkout
# reject stray arguments and pipes. A pipeline changes the terminal
# conditions under test. Use a pseudo-terminal recorder for raw bytes
if (( $# )) || [[ ! -t 0 || ! -t 1 || ! -t 2 ]]; then
    printf '%s\n' 'Run bash examples/visual.bash in a terminal without arguments.' >&2
    exit 2
fi

# verify the local project and the reviewed 1.0.16 dependencies before
# sourcing them. The directory change applies only to the hash check
sha256sum --quiet -c evidence/SHA256SUMS || exit 2
JOETOO_HEADER_DIR=$HOME/joetoo-upstream/dev-util/script_header_joetoo
(
    cd "$JOETOO_HEADER_DIR" || exit 2
    sha256sum -c --quiet - <<'PINS'
ba813059002ea2dc6ee20f8c663a2667e9613a5be964ae5b3b81546b0c6df0df  script_header_joetoo
cbbff39706c10303f1592bd90d0bb51ca268cc2c814fa3cd3be3178af1faf574  script_header_joetoo_compat
28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b  script_header_joetoo_registries
705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15  script_header_joetoo_uiassets
8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600  script_header_joetoo_unicode
PINS
) || exit 2

# initialize the dependencies first so the candidate definitions win
# when both files supply the same function. Keep the stub for lint only
JOETOO_ENVIRONMENT_ALREADY_SOURCED='' LOGGING='' DEBUG='' QUIET='' INTERACTIVE=''
# shellcheck source=../script_header_joetoo.shellcheck_filtered_stub
. "$JOETOO_HEADER_DIR/script_header_joetoo" || exit 2
# shellcheck source=../aar.sh
. ./aar.sh || exit 2

# stty prints rows first and columns second. Give termwidth the current
# physical width even when an inherited COLUMNS value is stale
read -r _ COLUMNS < <(stty size) || exit 2
[[ $COLUMNS =~ ^[1-9][0-9]*$ ]] || exit 2
visual_charset=$(locale charmap) || exit 2
visual_unicode=no
if [[ ${UNICODE_CAPABLE-} ]]; then visual_unicode=yes; fi
printf 'TERM=%s columns=%s locale=%s unicode=%s\n' \
    "${TERM-unknown}" "$COLUMNS" "$visual_charset" "$visual_unicode" || exit 2
demonstrate_aar
