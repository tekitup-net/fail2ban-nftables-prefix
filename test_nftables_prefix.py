"""python3 -B -m unittest: the helper with a made-up nft, which only counts what it is asked."""
import importlib.util
import ipaddress
import os
import tempfile
import types
import unittest

spec = importlib.util.spec_from_file_location("helper", os.path.join(os.path.dirname(os.path.abspath(__file__)), "nftables-prefix.py"))
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
BASE = int(ipaddress.ip_address("2001:db8:0:1::"))


class Test(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        helper.STATE = os.path.join(self.folder.name, "state.sqlite3")
        self.calls = []
        self.sets = {"ipv4_exact": set(), "ipv6_exact": set(), "ipv6_prefix": set()}
        helper.run_nft = self.nft
        self.args = types.SimpleNamespace(threshold=256, max_exact=65536, max_prefix=4096, max_state=262144, max_state_pages=16384, ip=None)

    def nft(self, *args, input_text=None, required=False, quiet=False):
        self.calls.append(args)
        if args[:2] == ("add", "element"):
            self.sets[args[4]].add(args[6])
        elif args[:2] == ("delete", "element"):
            self.sets[args[4]].discard(args[6])
        elif args[:1] == ("-f",):
            line = [text for text in input_text.splitlines() if text.startswith("add element")]
            self.sets["ipv6_prefix"] = set(line[0].split("{")[1].split("}")[0].replace(" ", "").split(",")) if line else set()
        return True

    def do(self, command, number):
        """Bans or unbans one address of the prefix; returns how many times nft ran."""
        self.args.ip, before = str(ipaddress.ip_address(BASE + number)), len(self.calls)
        getattr(helper, command)(self.args)
        return len(self.calls) - before

    def sizes(self):
        return len(self.sets["ipv6_exact"]), len(self.sets["ipv6_prefix"])

    def test_a_prefix_is_banned_whole_after_the_threshold_and_stays_so_until_half_of_it(self):
        for number in range(1, 257):
            self.assertEqual(self.do("ban", number), 1)
        self.assertEqual(self.sizes(), (256, 0))
        self.do("ban", 257)
        self.assertEqual(self.sizes(), (0, 1))
        # One ban that ends, one new address: the prefix stays banned whole, and nft is not run at all.
        self.assertEqual([self.do("unban", 1), self.do("ban", 1000), self.do("unban", 2)], [0, 0, 0])
        self.assertEqual(self.sizes(), (0, 1))
        for number in range(3, 130):
            self.assertEqual(self.do("unban", number), 0, number)
        self.do("unban", 130)  # 128 left
        self.assertEqual(self.sizes(), (128, 0))
        self.assertEqual(self.do("ban", 2000), 1)
        self.assertEqual(self.sizes(), (129, 0))

    def test_an_address_with_a_zone_never_reaches_nft(self):
        for command in (helper.ban, helper.unban):
            for text in ("fe80::1%eth0", "2001:db8::1%x } ; flush ruleset ; #"):
                self.args.ip = text
                with self.assertRaises(SystemExit):
                    command(self.args)
        self.assertEqual(self.calls, [])

    def test_ipv4_is_banned_one_address_at_a_time(self):
        self.args.ip = "198.51.100.7"
        helper.ban(self.args)
        self.assertEqual(self.sets["ipv4_exact"], {"198.51.100.7"})
        helper.unban(self.args)
        self.assertEqual(self.sets["ipv4_exact"], set())


if __name__ == "__main__":
    unittest.main()
