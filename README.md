<p align="center">
  <a href="https://tekitup.net">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/tekitup-net/website/main/docs/logo-dark.png">
      <img src="https://raw.githubusercontent.com/tekitup-net/website/main/docs/logo-light.png" alt="TekitUp" width="240">
    </picture>
  </a>
</p>

<p align="center">
  <b>fail2ban-nftables-prefix: a Fail2ban action that bans with nftables.</b><br>
  It bans a whole IPv6 /64 when a network insists,<br>
  and it has a limit on everything it keeps.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-standard%20library%20only-3776AB">
  <img alt="nftables" src="https://img.shields.io/badge/firewall-nftables-1F6FEB">
  <img alt="Fail2ban" src="https://img.shields.io/badge/Fail2ban-action-B31B1B">
</p>

<p align="center">
  <a href="#why">Why</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#using-it">Using it</a> ·
  <a href="#tests">Tests</a>
</p>

## Why

In IPv6 an attacker has a whole /64, so they take a new address for each try. An action that bans one
address at a time never catches them, and its list grows until the machine has no memory left.

## How it works

| | |
|---|---|
| **IPv4** | An address is banned alone. |
| **IPv6** | An address is banned alone too, until more than `threshold` addresses of its /64 are banned: then the whole /64 is banned as one entry. |
| **No flapping** | The /64 stays banned whole until half of `threshold` are left, not until `threshold`: or each ban that ends would undo it. |
| **Limits** | The sets and the state have a maximum size (`max_exact`, `max_prefix`, `max_state`). When one is full, a new ban is left out and said so on the error output, and the machine keeps its memory. |
| **Zones** | An address with a zone (`fe80::1%eth0`) is refused. |

The state is a SQLite file in `/run/fail2ban`, made new at each start, and the rules are in one nftables table,
`inet f2b_sshd_prefix`.

## Using it

| File | What it is |
|---|---|
| `nftables-prefix.py` | The program. Install it as `fail2ban-nft-prefix`, run by `fail2ban-python` |
| `nftables-prefix.conf` | The action, for `/etc/fail2ban/action.d/` |

In a jail:

```ini
action = nftables-prefix[port=22, threshold=256, max_exact=65536, max_prefix=4096, max_state=262144]
```

## Tests

```sh
python3 -B -m unittest
```

They run the helper with a made-up `nft`.

## Deploying at TekitUp

Every machine runs one commit of this repository. Its number and its hash are in
`nixos-modules/common-host/fail2ban-nftables-prefix.nix` of
[`tiu-nix-config`](https://github.com/tekitup-net/tiu-nix-config). After a push here, put the new commit and
its hash there: the push of `tiu-nix-config` is what deploys.
