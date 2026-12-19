import random
from wkpk1.test.registration import HW, SW, DUP, Registration, rows


class RandomOracles(Registration):
    """Independent manual metamorphic checks, distinct from raw Pynguin output."""


def pairs():
    rng = random.Random(0)
    for i in range(8):
        identifier = "Case" + str(rng.getrandbits(32))
        data, field = (HW, "serial_number") if i % 2 else (SW, "installation_id")
        yield "canonical_collision", dict(
            data, **{field: " " + identifier.swapcase() + " "}
        ), DUP, dict(data, **{field: identifier})


rows(RandomOracles, "R", pairs())

from wkpk1.test.registration_flows import Flow, answers


class StatefulRandom(Flow):
    def test_r_009_random_inventory(self):
        """US01-R-009 #2 random run • seeded mixed sequence with optional dates and malformed items, model accepted records and reject repeated keys."""
        self.start()
        rng = random.Random(7095)
        expected = []
        rejected = 0
        for i in range(24):
            item = dict(
                rng.choice([HW, SW]),
                title=f"asset-{i}",
                purchase_date=f"2024-02-{rng.randint(1,28):02}",
            )
            hw = item["category"] == "Hardware"
            item["serial_number" if hw else "installation_id"] = f"key-{i}"
            if hw:
                item["warranty_expiry"] = "2028-02-29"
                error = rng.choice([None, None, "manufacturer", "serial_number"])
                if error:
                    del item[error]
                    self.check_registration(item, "ValidationError")
                    self.trace.append(dict(rejected=item, outcome=self.actual))
                    rejected += 1
                    continue
            self.assertIn("Registered ", self.terminal(*answers(item)))
            expected.append(item)
        self.assertGreater(rejected, 0)
        for item in rng.sample(expected, 8):
            self.route(item, conflict=True)
        self.inventory(expected)
