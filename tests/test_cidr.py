"""Run inside the init image with the Compose bootstrap mounted."""
import unittest
from unittest.mock import Mock, patch

import bootstrap as b


OLD = "192.0.2.1/32"
NEW = "192.0.2.0/24"


class CidrTests(unittest.TestCase):
    def setUp(self):
        self.inputs = dict(host="test", cidr=OLD, license_hash="a", infrastructure={}, tag="v1")
        self.previous = {"fingerprint": b.fingerprint(self.inputs),
                         "values": {b.ROUTER: {b.CIDR: OLD}}}

    def test_existing_volume(self):
        self.assertIsNone(b.plan_change(self.previous, self.inputs))
        self.assertEqual(b.plan_change(self.previous, dict(self.inputs, cidr="192.0.2.15/24")), NEW)
        with self.assertRaises(b.legacy.DeployError):
            b.plan_change(self.previous, dict(self.inputs, cidr="192.0.2.0/33"))

    def test_other_inputs_remain_locked(self):
        for key in ("host", "license_hash", "tag", "infrastructure"):
            with self.subTest(key=key), self.assertRaises(b.legacy.DeployError):
                b.plan_change(self.previous, dict(self.inputs, cidr=NEW, **{key: "changed"}))

    def test_interrupted_change(self):
        self.previous.update(cidr_pending=NEW, cidr_input=NEW,
                             fingerprint=b.fingerprint(dict(self.inputs, cidr=NEW)))
        for target in (NEW, OLD):
            self.assertEqual(b.plan_change(self.previous, dict(self.inputs, cidr=target)), NEW)
        with self.assertRaises(b.legacy.DeployError):
            b.plan_change(self.previous, dict(self.inputs, cidr="198.51.100.0/24"))

    def apply(self, responses, target=NEW):
        setup = b.Setup.__new__(b.Setup)
        setup.settings = dict(self.previous, cidr_input=target, cidr_pending=NEW, env={})
        setup.values = setup.settings["values"]
        setup.request = Mock(side_effect=responses)
        with patch.object(b, "token", return_value="test"), patch.object(b.legacy, "atomic_json") as save:
            try:
                setup.apply_cidr({b.CIDR: "router:cidr"})
            except b.legacy.DeployError:
                save.assert_not_called()
                self.assertIn("cidr_pending", setup.settings)
                self.assertEqual(setup.values[b.ROUTER][b.CIDR], OLD)
                raise
            save.assert_called_once()
            self.assertNotIn("cidr_pending", setup.settings)
            self.assertEqual(setup.values[b.ROUTER][b.CIDR], target)
        return setup.request.call_args_list

    def test_retry_after_successful_put(self):
        self.assertEqual(len(self.apply([(200, {"data": NEW})])), 1)

    def test_rollback_after_put(self):
        calls = self.apply([(200, {"data": NEW}), (200, None), (200, {"data": OLD})], OLD)
        self.assertEqual(calls[1].args[0], "/api/Secrets/router%3Acidr")
        self.assertEqual(calls[1].kwargs["method"], "PUT")
        self.assertEqual(calls[1].kwargs["data"]["data"], OLD)

    def test_conflict_or_failed_readback(self):
        for replies in ([(200, {"data": "198.51.100.0/24"})], [(403, None)],
                        [(200, {"data": OLD}), (500, None)],
                        [(200, {"data": OLD}), (200, None), (200, {"data": OLD})]):
            with self.subTest(replies=replies), self.assertRaises(b.legacy.DeployError):
                self.apply(replies)


if __name__ == "__main__":
    unittest.main()
