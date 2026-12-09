#!/usr/bin/env python3
"""Run the opt-in smoke plugin twice on an isolated, localhost-only Paper server."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request


BUILDS = {
    "26.4": {
        53: "1972d2686263cb3419436c0bf3f3a688c7ea870cd415afdee46acc6d52d0af58",
    },
}


def smoke_java(explicit_java):
    java = explicit_java
    if not java:
        home = os.environ.get("ANCIENTGATES_TEST_JAVA_HOME")
        if not home:
            home = subprocess.check_output(
                ["/usr/libexec/java_home", "-F", "-v", "27"], text=True
            ).strip()
        java = Path(home) / "bin" / "java"
    java = Path(java).resolve(strict=True)
    settings = subprocess.check_output(
        [java, "-XshowSettings:properties", "-version"],
        text=True,
        stderr=subprocess.STDOUT,
        env={key: value for key, value in os.environ.items()
             if key not in {"JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "_JAVA_OPTIONS"}},
    )
    if not (re.search(r"^\s*java\.specification\.version = 27$", settings, re.M)
            and re.search(r"^\s*java\.vendor = Oracle Corporation$", settings, re.M)):
        raise ValueError(f"{java} must be Oracle Java 27.")
    version = re.search(r"^\s*java\.version = (.+)$", settings, re.M)[1]
    print(f"Paper test JVM: {java} (Oracle Corporation {version})", flush=True)
    return java


def verify_server_jar(jar, expected):
    with jar.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != expected:
            raise ValueError(f"Paper server checksum mismatch: {jar}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accept-eula", action="store_true", help="Accept https://aka.ms/MinecraftEULA for this test server")
    parser.add_argument("--java", type=Path, help="Override the Oracle Java 27 executable")
    parser.add_argument("--version", choices=BUILDS, default="26.4", help="Paper Minecraft version")
    parser.add_argument("--build", type=int, help="Pinned Paper build (defaults to newest verified build for --version)")
    parser.add_argument("--server-jar", type=Path, help="Use a previously downloaded official JAR (checksum verified)")
    args = parser.parse_args()
    if not args.accept_eula:
        parser.error("Pass --accept-eula only after accepting the Minecraft EULA.")
    builds = BUILDS[args.version]
    if args.build is None:
        args.build = max(builds)
    if args.build not in builds:
        parser.error(f"Unsupported build for Paper {args.version}; choose from {', '.join(map(str, builds))}.")
    try:
        java = smoke_java(args.java)
    except (OSError, ValueError, subprocess.CalledProcessError) as failure:
        parser.error(f"Set ANCIENTGATES_TEST_JAVA_HOME to an installed Oracle JDK 27. {failure}")

    root = Path(__file__).resolve().parents[1]
    jars = [root / "target" / name for name in ("AncientGates.jar", "AncientGates-paper-smoke.jar")]
    if not all(jar.is_file() for jar in jars):
        parser.error("Build both JARs with ./scripts/build.sh --paper-smoke first.")
    server = root / ".scratch" / f"Paper-{args.version}"
    marker = server / ".ancientgates-smoke-server"
    if server.exists() and not marker.is_file():
        parser.error(f"Refusing to use an existing unmarked directory: {server}")
    server.mkdir(parents=True, exist_ok=True)
    marker.touch()
    target = server / "paper.jar"
    expected = builds[args.build]
    try:
        if args.server_jar or not target.exists():
            with tempfile.TemporaryDirectory(dir=server) as temporary:
                download = Path(temporary) / "paper.jar"
                if args.server_jar:
                    shutil.copyfile(args.server_jar, download)
                else:
                    filename = f"paper-{args.version}-{args.build}.jar"
                    url = f"https://fill-data.papermc.io/v1/objects/{expected}/{filename}"
                    request = urllib.request.Request(
                        url, headers={"User-Agent": "AncientGates-Smoke/1.0 (https://github.com/mrfloris/AncientGates)"}
                    )
                    with urllib.request.urlopen(request, timeout=60) as response, download.open("wb") as output:
                        shutil.copyfileobj(response, output)
                verify_server_jar(download, expected)
                download.replace(target)
        else:
            verify_server_jar(target, expected)
    except (OSError, ValueError) as failure:
        parser.error(str(failure))

    plugins = server / "plugins"
    (plugins / "bStats").mkdir(parents=True, exist_ok=True)
    (plugins / "AncientGates").mkdir(exist_ok=True)
    for jar in jars:
        shutil.copyfile(jar, plugins / jar.name)
    (plugins / "bStats" / "config.yml").write_text("enabled: false\n")
    # Exercise existing configurations with the upstream updater still enabled.
    (plugins / "AncientGates" / "conf.json").write_text('{"updateCheck":true,"autoUpdate":true}')
    (server / "eula.txt").write_text("eula=true\n")
    (server / "server.properties").write_text(
        "server-ip=127.0.0.1\nserver-port=25583\nonline-mode=true\n"
        "enable-rcon=false\nenable-query=false\nmax-players=1\n"
        "view-distance=2\nsimulation-distance=2\nspawn-protection=0\n"
        "level-type=minecraft:flat\ngenerate-structures=false\n"
        'generator-settings={"layers":[{"block":"minecraft:bedrock","height":1},'
        '{"block":"minecraft:dirt","height":2},{"block":"minecraft:grass_block","height":1}],'
        '"biome":"minecraft:plains"}\n'
    )
    for phase in ("first", "restart"):
        log = server / f"smoke-{phase}.log"
        command = [java, "-Dterminal.jline=false", "-Dterminal.ansi=false", "-Xms512M", "-Xmx1536M"]
        if phase == "restart":
            command.append("-Dancientgates.smoke.restart=true")
        command += ["-jar", "paper.jar", "--nogui"]
        with log.open("w") as output:
            process = subprocess.Popen(
                command, cwd=server, stdin=subprocess.PIPE, stdout=output, stderr=subprocess.STDOUT, text=True,
                env={key: value for key, value in os.environ.items()
                     if key not in {"JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "_JAVA_OPTIONS"}},
            )
            try:
                deadline = time.monotonic() + 180
                while process.poll() is None:
                    rejected = re.search(r"Unsupported API version [^\s]+", log.read_text())
                    if rejected:
                        raise RuntimeError(rejected[0])
                    try:
                        process.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        if time.monotonic() >= deadline:
                            raise
            except (subprocess.TimeoutExpired, KeyboardInterrupt, RuntimeError) as failure:
                try:
                    process.stdin.write("stop\n")
                    process.stdin.flush()
                    process.wait(timeout=30)
                except (BrokenPipeError, subprocess.TimeoutExpired):
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                reason = str(failure) if isinstance(failure, RuntimeError) else "interrupted or timed out"
                raise SystemExit(f"Smoke test {phase} failed: {reason}. See {log}")
            finally:
                process.stdin.close()
        content = log.read_text()
        result = re.search(r"ANCIENTGATES_SMOKE_RESULT assertions=(\d+) failures=(\d+)", content)
        if process.returncode != 0 or not result or result[2] != "0" or " ERROR]:" in content:
            raise SystemExit(f"Smoke test {phase} failed. See {log}")
        if "[AncientGates] Disabled" not in content:
            raise SystemExit(f"Clean plugin shutdown was not confirmed. See {log}")
        print(f"Paper {args.version} build {args.build}, {phase}: {result[1]} assertions passed; clean shutdown. {log}", flush=True)


if __name__ == "__main__":
    main()
