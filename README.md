<p align="center"><a href="https://provorum.com/trust"><img src="assets/banner.png" alt="Provorum public ledger: every pick's hash, copied here each hour and anchored in Bitcoin" width="100%"></a></p>

<p align="center">
  <a href="https://github.com/provorum/ledger/actions/workflows/mirror.yml"><img alt="Hourly copy" src="https://github.com/provorum/ledger/actions/workflows/mirror.yml/badge.svg"></a>
  <a href="https://github.com/provorum/ledger/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/provorum/ledger?label=last%20batch&color=2BD576"></a>
  <a href="https://opentimestamps.org"><img alt="Anchored in Bitcoin" src="https://img.shields.io/badge/anchored%20in-Bitcoin-F7931A"></a>
</p>

<p align="center">
  <a href="https://provorum.com/trust">Trust Center</a> ·
  <a href="https://provorum.com/methodology">Methodology</a> ·
  <a href="https://provorum.com/developers/api#ledger">Ledger API</a>
</p>

[Provorum](https://provorum.com) keeps track records of sports cappers. This repository is a second copy of the hashes behind those records, kept outside our servers. If a pick or a result were changed or removed after it was copied, the hashes here would no longer match the site.

## How it works

```mermaid
flowchart LR
  A["Picks and results<br/>on provorum.com"] --> B["Hourly batch<br/>one Merkle root"]
  B --> C["Bitcoin block<br/>via OpenTimestamps"]
  B --> D["This repository<br/>commit by GitHub Actions"]
```

Every hour [a job](.github/workflows/mirror.yml) on GitHub's servers reads the public ledger and commits what is new. It holds no Provorum password or key: it reads the same public pages you can.

## Check it yourself

You need Python 3.8 or newer and nothing else.

```bash
git clone https://github.com/provorum/ledger.git
cd ledger
python3 mirror.py --check
```

This compares every hash kept here with what provorum.com shows now. A pick or a log entry that was removed or changed is printed as `WRONG`. The hourly job also stops with an error if a batch root or its time ever differs, and the file already kept here stays as it was.

To check the chains, the results and the Bitcoin proofs as well:

```bash
curl -sO https://provorum.com/provorum-audit.py
python3 provorum-audit.py
```

## What is inside

| Path | What it holds |
|---|---|
| `batches/YYYY-MM/NNNNNN.json` | One hourly batch: the hash of every pick and of every entry in the results and corrections log stored since the batch before, and their Merkle root |
| `batches/YYYY-MM/NNNNNN.ots` | The [OpenTimestamps](https://opentimestamps.org) proof of that root, added once its Bitcoin block is known |
| [`mirror.py`](mirror.py) | Copies new batches and compares old ones |

The text of a pick is not here, only its hash. The text is on the pick's own proof page at provorum.com.

## What this does not prove

- **That we could never rewrite this repository.** It belongs to us. A clone or a fork that you keep would show a rewrite, and the Bitcoin block stays the main proof of time.
- **That a capper posted every pick they made.** Records hold what was read in public posts or posted on Provorum.
- **That a price was on offer, or that a grade is right.** The [Trust Center](https://provorum.com/trust) says what is checked and what is not.
- **That future picks will win.** An honest record of the past is not a forecast.

Provorum is owned and run by BetsBeats LLC, which also owns the tracked capper BetsBeats.
