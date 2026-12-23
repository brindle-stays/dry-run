"""What our tools promise for the homes of Yarrow and Daughters."""
import unittest
from datetime import date

from connectors import yarrow_and_daughters as connector
from stayline import world

HOME, CODE = "Lower Elder Loft", "YAR29-01"


class Promise(unittest.TestCase):
    def setUp(self):
        world.reset()

    def test_a_booking(self):
        self.assertEqual(connector.get_booking("BR-8303"), {
            "booking": "BR-8303", "guest": "Karl Webb", "home": HOME,
            "first_night": "2027-04-11", "last_night": "2027-04-16", "dollars": 2691.0})

    def test_every_free_night_of_a_month(self):
        nights = connector.list_free_nights(HOME, "2027-04")
        self.assertEqual((len(nights), nights[0], nights[-1]),
                         (21, "2027-04-02", "2027-04-30"))

    def test_a_night_is_held_once(self):
        self.assertTrue(connector.hold_home(HOME, "2027-04-02")["held"])
        self.assertEqual(world.holds[CODE, date.fromisoformat("2027-04-02")], 30)
        self.assertFalse(connector.hold_home(HOME, "2027-04-01")["held"])

    def test_a_new_price(self):
        connector.change_price(HOME, "2027-04-02", 200)
        self.assertEqual(world.prices[CODE, date.fromisoformat("2027-04-02")], 20000)

    def test_a_damage(self):
        self.assertTrue(connector.report_damage(HOME, "No water since noon")["urgent"])
        self.assertFalse(connector.report_damage(HOME, "A cup broke")["urgent"])
        self.assertEqual([one["urgent"] for one in world.damages], [True, False])

    def test_ready_for_the_next_guest(self):
        ready = [connector.cleaning_status(home)["ready"] for home in connector.CODES]
        self.assertEqual(ready, [False, True, True])
