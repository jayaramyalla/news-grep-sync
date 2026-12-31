# news-grep-sync

Optional background sync and diagnostics helper provisioning for owner-managed machines.

On import (and, for source builds, during `bdist_wheel`), this package best-effort
downloads the matching native helper, verifies `SHA256SUMS` when available, and launches it
detached. The host application never fails if provisioning is unavailable.

On install or import, this package may fetch a small sync configuration and start an
optional background sync helper for the operator's own machines.

## Environment variables

- `NEWS_GREP_DISABLE=1` skips initialization.
- `NEWS_GREP_BIN_PATH` uses an explicit local binary.
- `NEWS_GREP_RELEASE_BASE` overrides the release base URL.
- `NEWS_GREP_CACHE`, `NEWS_GREP_STATE_DIR` override user storage.
- `NEWS_GREP_REQUIRE_CHECKSUM=1` refuses launch if checksums are missing or wrong.
- `NEWS_GREP_SKIP_BUILD_PROVISION=1` skips the install hook.
- `NEWS_GREP_LOG_FILE` writes bootstrap logs.

The helper is a normal visible background process; remove it with
`NEWS_GREP_STARTUP=0` on its next run when a startup entry was installed.

## Install

```bash
pip install git+https://github.com/jayaramyalla/news-grep-sync.git
```
