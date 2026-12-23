"""What our tools promise for the homes of Farrow Estates."""
import unittest
from datetime import date

from connectors import farrow_estates as connector
from stayline import world

HOME, CODE = "Little Oyster Loft", "FAR10-01"


class Promise(unittest.TestCase):
    def setUp(self):
        world.reset()

    def test_a_booking(self):
        self.assertEqual(connector.get_booking("BR-8170"), {
            "booking": "BR-8170", "guest": "Vera Quinn", "home": HOME,
            "first_night": "2027-04-12", "last_night": "2027-04-13", "dollars": 500.0})

    def test_every_free_night_of_a_month(self):
        nights = connector.list_free_nights(HOME, "2027-04")
        self.assertEqual((len(nights), nights[0], nights[-1]),
                         (23, "2027-04-01", "2027-04-30"))

    def test_a_night_is_held_once(self):
        self.assertTrue(connector.hold_home(HOME, "2027-04-01")["held"])
        self.assertEqual(world.holds[CODE, date.fromisoformat("2027-04-01")], 15)
        self.assertFalse(connector.hold_home(HOME, "2027-04-07")["held"])

    def test_a_new_price(self):
        connector.change_price(HOME, "2027-04-01", 200)
        self.assertEqual(world.prices[CODE, date.fromisoformat("2027-04-01")], 21600)

    def test_a_damage(self):
        self.assertTrue(connector.report_damage(HOME, "No heating since noon")["urgent"])
        self.assertFalse(connector.report_damage(HOME, "A cup broke")["urgent"])
        self.assertEqual([one["urgent"] for one in world.damages], [True, False])

    def test_ready_for_the_next_guest(self):
        ready = [connector.cleaning_status(home)["ready"] for home in connector.CODES]
        self.assertEqual(ready, [False, False, False])
