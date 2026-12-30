# fail2ban-nftables-prefix

An action for Fail2ban that bans with nftables and has a limit on everything it keeps.

- An IPv4 address is banned alone.
- An IPv6 address is banned alone too, until more than `threshold` addresses of its /64 are banned: then the
  whole /64 is banned as one entry. An attacker who takes a new address of the same network for each try does not fill the sets.
  It is banned whole until half of `threshold` are left, not until `threshold`: or each ban that ends would undo it.
- An address with a zone (`fe80::1%eth0`) is refused.
- The sets and the state have a maximum size (`max_exact`, `max_prefix`, `max_state`): when one is full, a new ban
  is left out and said so on the error output, and the machine keeps its memory.

The state is a SQLite file in `/run/fail2ban`, made new at each start, and the rules are in one nftables table,
`inet f2b_sshd_prefix`.

## Files

- `nftables-prefix.py`: the program. Install it as `fail2ban-nft-prefix`, run by `fail2ban-python`.
- `nftables-prefix.conf`: the action, for `/etc/fail2ban/action.d/`.

In a jail:

    action = nftables-prefix[port=22, threshold=256, max_exact=65536, max_prefix=4096, max_state=262144]

## Deploying at TekitUp

Every machine runs one commit of this repository. Its number and its hash are in
`nixos-modules/common-host/fail2ban-nftables-prefix.nix` of `tiu-nix-config`. After a push here, put the new
commit and its hash there: the push of `tiu-nix-config` is what deploys.

## Tests

    python3 -B -m unittest

They run the helper with a made-up `nft`.
