# AISDLC.DEV tap and bucket

Homebrew and Scoop packages for [`aisdlc`](https://github.com/AISDLCDEV/aisdlc-cli), the AISDLC.DEV command line.

macOS and Linux:

```sh
brew install aisdlcdev/tap/aisdlc
```

Windows:

```powershell
scoop bucket add aisdlc https://github.com/AISDLCDEV/homebrew-tap
scoop install aisdlc
```

## How it updates

`Formula/aisdlc.rb` and `bucket/aisdlc.json` are written by `scripts/update.py`; don't edit them by hand. Every six hours
(or when run from the Actions tab), `.github/workflows/update.yml` looks at the latest aisdlc-cli release. When it's
newer, the workflow:

1. downloads the release's archives and checks them against its `SHA256SUMS.txt`;
2. checks each archive's build attestation, which proves aisdlc-cli's own release workflow built it;
3. rewrites both files and commits them.

Report problems with the CLI at [aisdlc-cli](https://github.com/AISDLCDEV/aisdlc-cli/issues), and security problems
privately to support@aisdlc.dev.

Licensed under the [Apache License 2.0](LICENSE). "AISDLC.DEV" is a trademark of LifeVicarious Solutions LLP.
