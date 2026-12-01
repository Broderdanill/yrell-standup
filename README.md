# Yrell Standup 0.8.0 — Dual SDK

Source-only sandbox candidate, based on the verified 0.7.1 source package and the Yrell Kanban 0.8.5 dual SDK build structure. Two independent source trees for SDK 26.2.01 and 26.3.01. Same application and library version 0.8.0; same bundle IDs and native definitions. No server migration. No actual BMC SDK or server is available in the offline test environment.

## Install

Save the full source ZIP and `install-yrell-standup-0.8.0-dual-sdk.sh` in `~/Downloads`, then run the installer. Default destination `/mnt/storage_disk/projects/git/yrell-standup`. It installs source only, backs up overwritten files outside the repo and does not run Git. Existing builds, releases, unknown files, and `.git` are preserved. Root `.gitignore` and `.gitattributes` are installed (previous versions backed up). If the repo has a legacy single-SDK project at the root, those files are left untouched; use only the two new SDK folders. Do not copy old generated builds from one SDK to the other.

## SDK prerequisites

Java 17, Maven (3.9.8 recommended), Node 22.23.2, Yarn 1.22.22. Default SDK path `~/bmc/sdk/com.bmc.arsys.rx.sdk-<version>`. 26.2.01 defaults to `~/.m2/yrell-kanban-26.2.01` (same SDK dependencies as the existing Kanban build), 26.3.01 to `~/.m2/repository`. Override using `YS_MAVEN_REPO`, `YS_SDK_HOME`. If installing SDK 26.2.01 into the isolated Maven repository, run `mvn -Dmaven.repo.local="$HOME/.m2/yrell-kanban-26.2.01" clean install` from its `lib` folder. This is the known Kanban local Node 22 workaround, not a verified Standup build. AspectJ plugin 1.16.1 pinned in both, Jest DOM 6.9.1 pinned in 26.2.01 only. Same-SDK existing Yarn lock can be reused; no bundled lockfile or guaranteed frozen resolution. SDK version must match target server; scripts do not autodetect server version.

## Build and deploy

```bash
(
 cd /mnt/storage_disk/projects/git/yrell-standup/26.2.01 || exit 1
 unset YS_SDK_TARGET YS_SDK_HOME YS_MAVEN_REPO YS_ASPECTJ_PLUGIN_VERSION YS_ASPECTJ_TOOLS_VERSION YS_UPGRADE
 bash doctor.sh && bash test.sh --preflight && bash build.sh --all && bash test.sh
)
```

```bash
(
 cd /mnt/storage_disk/projects/git/yrell-standup/26.3.01 || exit 1
 unset YS_SDK_TARGET YS_SDK_HOME YS_MAVEN_REPO YS_ASPECTJ_PLUGIN_VERSION YS_ASPECTJ_TOOLS_VERSION YS_UPGRADE
 export HELIX_URL=http://ars.sandbox:8008 HELIX_USERNAME=dice
 bash doctor.sh && bash test.sh --preflight && bash deploy.sh --all --upgrade --reactor
)
```

HOTFIX1: `test.sh --preflight` runs only the Python/package/shell checks before building. `test.sh` requires a TypeScript compiler (same-SDK generated library first, PATH fallback). For `--all` or `--library` deploy, full offline tests run after the local build and before confirmation/password; `--app` runs only preflight because a local library build may not exist. Manual packaging does not run this deploy test gate. Run SDK scripts inside the matching SDK folder, not the repository root.

Upgrade is the default build mode (no demo seed data). For a clean first installation, use `YS_UPGRADE=0 bash build.sh --all` or `bash deploy.sh --all --first-deploy --reactor`. Upgrade always performs a fresh reactor build; `--built` not allowed with `--upgrade`. `--manual` validates and publishes packages without network deployment; `--built` uses existing SDK targets, not arbitrary release files. `--first-deploy --built` without `--reactor` invokes direct SDK deploy goal (not verified with either Standup SDK here); prefer reactor. Password is prompted, not stored; library precedes application. Verify server version, export custom definitions and back up database, finish active meetings before upgrade. No automatic server retry. HTTPS required except the known sandbox or explicit `YS_ALLOW_HTTP=1`.

## Release archives

Each target writes to `<SDK>/release/<SDK>/0.8.0/upgrade/` or `first-deploy/`, with `com.yrell.standup.lib-0.8.0.zip`, `com.yrell.standup-0.8.0.zip` and `SHA256SUMS`. The additional mode directory prevents accidental mixing of seed and non-seed packages. ZIPs and checksums are Git-trackable; generated projects, Maven target, diagnostics, credentials and local backups are ignored. No deployable ZIPs are bundled here; generate them locally. Full reactor deployment revalidates and republishes the generated target archives after success. No Git commands are run by project scripts.

## Changes and limits

See `<SDK>/docs/RELEASE-0.8.0.md`. The matching creator check will exclude old demo-identity events where JSON actor differs from Created By, but will not delete data. Export old history first; if required, plan a separate explicit legacy migration. Time and completion projections are corrected for old events too. Client validation remains insufficient for production authorization. No new native definitions, no server command service or database migration. Full history replay, limits, and membership/role enforcement remain future work. Real builds and server acceptance are necessary on both SDKs.

Root installer and SDK-routing regression tests: `python3 test-install.py` from the extracted, unmodified source delivery (manifest verification requires exact shipped files). The installer itself does not run Git.
