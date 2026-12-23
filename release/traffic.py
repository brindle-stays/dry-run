"""How many guests write in each hour of a night in the season: 500 messages in all."""
import dice

HOURS = (120, 105, 80, 60, 40, 30, 25, 20, 20)  # from 22:00 to 07:00
NIGHT = len(HOURS) * 3600


def pause(now):
    """Seconds until the next message, at random around the usual for this hour."""
    hour = min(int(now // 3600), len(HOURS) - 1)
    return dice.between(0, 2 * 3600 / HOURS[hour])


def clock_time(seconds):
    minutes = 22 * 60 + int(seconds) // 60
    return f"{minutes // 60 % 24:02}:{minutes % 60:02}"
