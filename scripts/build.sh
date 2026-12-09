#!/bin/sh
set -eu

usage() {
    printf 'Usage: %s [--paper-smoke] [--offline]\n' "$0"
}

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

smoke=false
offline=false
for argument do
    case "$argument" in
        --paper-smoke) smoke=true ;;
        --offline) offline=true ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; fail "Unsupported build option: $argument" ;;
    esac
done

# Keep the selected JDKs and Maven arguments independent of local launcher overrides.
unset MAVEN_ARGS MAVEN_CONFIG MAVEN_OPTS JAVA_TOOL_OPTIONS JDK_JAVA_OPTIONS JDK_JAVAC_OPTIONS _JAVA_OPTIONS
export MAVEN_SKIP_RC=true

select_jdk() {
    major=$1
    selected_home=$2
    override=$3
    if [ -z "$selected_home" ] && [ -x /usr/libexec/java_home ]; then
        selected_home=$(/usr/libexec/java_home -F -v "$major" 2>/dev/null) || selected_home=
    fi
    if [ -z "$selected_home" ] || [ ! -x "$selected_home/bin/java" ] || [ ! -x "$selected_home/bin/javac" ]; then
        fail "Set $override to an installed Oracle JDK $major home."
    fi
    selected_home=$(CDPATH='' cd "$selected_home" && pwd -P)
    properties=$("$selected_home/bin/java" -XshowSettings:properties -version 2>&1) ||
        fail "Could not run Java at $selected_home. Check $override."
    compiler_version=$("$selected_home/bin/javac" -version 2>&1) ||
        fail "Could not run javac at $selected_home. Check $override."
    if ! printf '%s\n' "$properties" | grep -Eq "^[[:space:]]*java\.specification\.version = $major$" ||
       ! printf '%s\n' "$properties" | grep -Eq '^[[:space:]]*java\.vendor = Oracle Corporation$' ||
       ! printf '%s\n' "$compiler_version" | grep -Eq "^javac $major([.+-]|$)"; then
        fail "$selected_home is not an Oracle JDK $major. Check $override."
    fi
    printf 'Oracle JDK %s at %s (%s)\n' "$major" "$selected_home" "$compiler_version" >&2
    printf '%s\n' "$selected_home"
}

ANCIENTGATES_BUILD_JAVA_HOME=$(select_jdk 25 "${ANCIENTGATES_BUILD_JAVA_HOME:-}" ANCIENTGATES_BUILD_JAVA_HOME)
ANCIENTGATES_TEST_JAVA_HOME=$(select_jdk 27 "${ANCIENTGATES_TEST_JAVA_HOME:-}" ANCIENTGATES_TEST_JAVA_HOME)
export ANCIENTGATES_BUILD_JAVA_HOME ANCIENTGATES_TEST_JAVA_HOME
export JAVA_HOME="$ANCIENTGATES_BUILD_JAVA_HOME"
export PATH="$JAVA_HOME/bin:$PATH"

CDPATH='' cd "$(dirname "$0")/.."
export MAVEN_BASEDIR="$PWD"
set -- -V -B -ntp
if "$offline"; then
    set -- "$@" --offline
fi
if "$smoke"; then
    set -- "$@" -Ppaper-smoke
fi
exec mvn "$@" clean verify
