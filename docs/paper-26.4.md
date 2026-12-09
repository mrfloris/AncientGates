# AncientGates on Paper 26.4

AncientGates `2.7.2-paper26.4-alpha.2` provides early support for the experimental
Paper 26.4 channel. The production plugin declares `api-version: '26.4'`. The
build pins `io.papermc.paper:paper-api:26.4.build.53-alpha` and verifies the
same Paper server build. [Official Paper build 53 metadata](https://fill.papermc.io/v3/projects/paper/versions/26.4/builds/53)

## Verification on December 9, 2026

| Check | Result |
| --- | --- |
| Clean Maven 3.10.2 build | Oracle JDK 25.0.5.1 compiled production and smoke sources with `--release 25` |
| Packaged plugin | API minimum 26.4, Java 25 bytecode (class-file major 69) |
| Paper 26.4 build 53 (`e19204b`), first start | Oracle JDK 27.0.1.1, 289 assertions, 0 failures, clean shutdown |
| Paper 26.4 build 53 (`e19204b`), restart | Oracle JDK 27.0.1.1, 292 assertions, 0 failures, clean shutdown |

The smoke suite checks gate creation, opening and closing, saved gates after
restart, vehicles and passengers, cancellation, permissions, cooldowns, and item
and container metadata. The published JAR is the tested production artifact.
Maven packages the smoke plugin separately and Paper supplies its API at runtime.
The build's Surefire phase has no standalone tests. The assertions run on Paper.

Production JAR SHA-256

```text
eec615217e6b38f2ac3212f2bc8a07d169ae8e8d99adac991c9290efadf00b3e
```

## Paper API and configuration review

The current Paper setup and descriptor guidance was reviewed alongside the exact
build 53 Javadocs. The gate listeners, passenger teleportation, item byte
serialization, and scheduler calls compiled against this API. Existing supported
API calls passed the runtime suite. [Documentation index](https://docs.papermc.io/llms.txt) · [Project setup](https://docs.papermc.io/paper/dev/project-setup/) · [Plugin descriptor](https://docs.papermc.io/paper/dev/plugin-yml/) · [Roadmap](https://docs.papermc.io/paper/dev/roadmap/) · [Build 53 Javadocs](https://jd.papermc.io/paper/26.4/index.html)

Paper 26.4 moves Bukkit and Spigot settings into Paper YAML. The local smoke
server used its generated Paper settings, including the default duplication and
item sanitizer protections. [Configuration merge](https://github.com/PaperMC/Paper/issues/14304) · [Build 53 configuration source](https://github.com/PaperMC/Paper/blob/e19204b11f08d5f3d88638dba37fe7fa3f7e8b0b/paper-server/src/main/java/io/papermc/paper/configuration/GlobalConfiguration.java)

## Staging

Verify newer alpha builds on a copy of the intended server. Live Java and
Floodgate clients, Vault providers, cross-server proxy and socket delivery, and
interactions with production plugins still require staging. Keep the prior Paper
and AncientGates JARs, worlds, and plugin data together for rollback. The
[previous release](https://github.com/mrfloris/AncientGates/releases/tag/26.2-26.3-vibecoded-test)
remains available for Paper 26.2 and 26.3.
