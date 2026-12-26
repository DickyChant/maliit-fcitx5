# Preparing a release

The release workflow runs when VERSION changes on main or when started manually. It creates an unpublished draft prerelease after the tests pass. Review the draft and assets in GitHub Releases.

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

For a maintainer with a signed-in GitHub CLI, the following creates a draft prerelease. Run from the output directory. Use the commit recorded in the package as the target.

```sh
target=$(dpkg-deb --fsys-tarfile ./*.deb | tar -xOf - ./usr/share/doc/maliit-fcitx5/source | cut -d' ' -f3)
gh release create v0.1.0 --draft --prerelease --target "$target" \
  --repo DickyChant/maliit-fcitx5 --title 'Maliit with Fcitx5 v0.1.0' \
  --notes-file RELEASE.md ./*.deb ./*.tar.gz ./*.zip RELEASE.md SHA256SUMS
```
