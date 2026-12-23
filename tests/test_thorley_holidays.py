"""What our tools promise for the homes of Thorley Holidays."""
import unittest
from datetime import date

from connectors import thorley_holidays as connector
from stayline import world

HOME, CODE = "Lower Bramble Cabin", "THO26-01"


class Promise(unittest.TestCase):
    def setUp(self):
        world.reset()

    def test_a_booking(self):
        self.assertEqual(connector.get_booking("BR-8282"), {
            "booking": "BR-8282", "guest": "Vera Quinn", "home": HOME,
            "first_night": "2027-04-08", "last_night": "2027-04-10", "dollars": 1287.0})

    def test_every_free_night_of_a_month(self):
        nights = connector.list_free_nights(HOME, "2027-04")
        self.assertEqual((len(nights), nights[0], nights[-1]),
                         (18, "2027-04-01", "2027-04-30"))

    def test_a_night_is_held_once(self):
        self.assertTrue(connector.hold_home(HOME, "2027-04-01")["held"])
        self.assertEqual(world.holds[CODE, date.fromisoformat("2027-04-01")], 15)
        self.assertFalse(connector.hold_home(HOME, "2027-04-03")["held"])

    def test_a_new_price(self):
        connector.change_price(HOME, "2027-04-01", 200)
        self.assertEqual(world.prices[CODE, date.fromisoformat("2027-04-01")], 20000)

    def test_a_damage(self):
        self.assertTrue(connector.report_damage(HOME, "No heating since noon")["urgent"])
        self.assertFalse(connector.report_damage(HOME, "A cup broke")["urgent"])
        self.assertEqual([one["urgent"] for one in world.damages], [True, False])

    def test_ready_for_the_next_guest(self):
        ready = [connector.cleaning_status(home)["ready"] for home in connector.CODES]
        self.assertEqual(ready, [True, False, False])
