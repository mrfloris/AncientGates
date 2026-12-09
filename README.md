Ancient Gates Reloaded
====

## Paper 26.4 early alpha support

This repository updates [ChanceSD/AncientGates](https://github.com/ChanceSD/AncientGates)
for **Paper 26.4 and Java 25**. This unofficial community prerelease,
`2.7.2-paper26.4-alpha.2`, targets the experimental Paper **26.4 build 53 alpha**.
It compiles against `26.4.build.53-alpha` and declares `api-version: '26.4'`.
Verify newer alpha builds on a staging copy before upgrading.

Download **`ancientgates-26.4-alpha.2.jar`** from the
[Paper 26.4 prerelease](https://github.com/mrfloris/AncientGates/releases/tag/26.4-alpha.2).
Report compatibility issues with the exact Paper build in
[this repository](https://github.com/mrfloris/AncientGates/issues).

For Paper 26.2 or 26.3, use the
[previous test release](https://github.com/mrfloris/AncientGates/releases/tag/26.2-26.3-vibecoded-test).

### Build and install

Install Oracle JDK 25, Oracle JDK 27, and Maven 3.9 or later. Run the clean build
from the project root.

```sh
./scripts/build.sh
```

The build discovers both installed JDKs dynamically on macOS and validates their
vendor and major version. Maven and compilation use Oracle JDK 25 with
`--release 25`. Forked tests use Oracle JDK 27. Set
`ANCIENTGATES_BUILD_JAVA_HOME` and `ANCIENTGATES_TEST_JAVA_HOME` to choose
specific installed JDK homes or to build on another platform.

Use **`target/AncientGates.jar`** or the release download. Stop the staging server,
back up its worlds and `plugins/AncientGates` directory, and replace the previous
plugin JAR. Keep one AncientGates JAR in `plugins/` and check for a queued copy in
`plugins/update` before restarting. The plugin uses the existing `conf.json`,
`gates.json`, commands, and permission nodes.

Upstream automatic downloads and update checks are disabled in this build,
including when an existing configuration still has them enabled. Install future
compatibility updates manually.

**Upgrade every participating server before using cross-server item transfers.**
New item payloads preserve components and plugin metadata and require this build
at the receiver. The receiver can still read the old item format; older plugin
versions cannot read the new format.
Participating servers must also use the same Minecraft version for item and
entity transfers.

### Verification

The opt-in integration suite uses a real Paper server to test portal materials and
orientations, item/container metadata, vehicles and passengers, cancellation,
permissions and cooldowns, cross-world travel, and persisted gates after restart.

```sh
./scripts/build.sh --paper-smoke
python3 scripts/paper-smoke.py --accept-eula --version 26.4 --build 53
```

Pass `--accept-eula` only if you accept the [Minecraft EULA](https://aka.ms/MinecraftEULA).
The script validates Oracle JDK 27 and checks the official server JAR's SHA-256.
It runs Paper twice on `127.0.0.1:25583` and saves the server data and logs to
`.scratch/Paper-26.4/`.

**Never install `AncientGates-paper-smoke.jar` on a real server.** It creates test
gates and entities and shuts the server down. It is separate from the production JAR.
The normal Maven build compiles the harness; the script executes its assertions.

See the [Paper 26.4 compatibility notes](docs/paper-26.4.md) for the exact build
and staging checks.

## Upstream project

The upstream Git history, author credits, and [GPLv3 license](LICENSE) are retained.
The compiled plugin is distributed as a GitHub release asset; build outputs,
disposable servers, worlds, logs, and local credentials are excluded from Git.

- Bukkit Page: https://dev.bukkit.org/projects/ancient-gates/
- Spigot Page: https://www.spigotmc.org/resources/ancient-gates.6583/
- Dev Builds: https://ci.codemc.io/job/ChanceSD/job/AncientGates/

Developers
------
The coordinates below describe the upstream release, not this compatibility build.
 * Maven Repo:
```xml
<repository>
    <id>CodeMC</id>
    <url>https://repo.codemc.org/repository/maven-public/</url>
</repository>
```
 * Artifact Information:
```xml
<dependency>
    <groupId>org.mcteam.ancientgates</groupId>
    <artifactId>ancientgates</artifactId>
    <version>2.7.1</version>
    <scope>provided</scope>
</dependency>
 ```

**Bstats**

[![bStats](https://bstats.org/signatures/bukkit/AncientGates.svg "bStats")](https://bstats.org/plugin/bukkit/AncientGates/ "bStats")
