# Preparing a release

## GitHub Actions

1. Update `VERSION`, `CHANGELOG.md` and the versioned installation examples and download links. Push to `main`, leaving `packaging/PUBLISH` at the previous version.
2. The [preview workflow](../.github/workflows/release.yml) tests and packages Debian 13 amd64 and arm64 in separate jobs. It creates or refreshes the draft on GitHub Releases. A manual run on `main` also prepares a draft.
3. Review the draft, packages, source archives and checksums. To publish, copy `VERSION` to `packaging/PUBLISH` and push that change to `main`. This rebuilds from the publishing commit, checks the uploaded assets and publishes a GitHub prerelease tagged `v<VERSION>`.

The workflow runs on pushes changing either version file. Matching versions request publication on that push. It refuses to replace a published release. Use a new version for changes to an existing release.

## Local checks

For local builds, build on the target Debian 13 architecture with the development packages in the [source installation guide](../docs/guide.md#from-source) plus `dpkg-dev`, `git` and `gzip`. Update VERSION, CHANGELOG.md and versioned install examples in one commit before packaging. From the repository root, build the exact committed tree.

```sh
./packaging/release HEAD
./packaging/test-package out/releases/v0.1.0
cd out/releases/v0.1.0
sha256sum -c SHA256SUMS
dpkg-deb --info ./*.deb
dpkg-deb --contents ./*.deb
```

Test the package on the target distribution. Check the per-user install, upgrade and uninstall commands in a temporary home. Check the archive contents, candidate selection and the keyboard restart tests.
