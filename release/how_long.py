"""How long must two versions run side by side? python release/how_long.py

16 * p * (1 - p) / difference² cases in each group: then four of five real differences
are seen, and one time in twenty we see one that isn't there.
"""
GOOD_NOW = 0.91  # of all cases, as measured on the test set
WEEK = {"season": 1_400, "winter": 375}  # solved cases a week, without a storm


def cases(difference, share=0.5):
    """In the smaller group. A small group needs more cases, not fewer weeks."""
    p = GOOD_NOW + difference / 2
    even = 16 * p * (1 - p) / difference ** 2
    return even / 2 * (1 + share / (1 - share))


def weeks(difference, share, season):
    return cases(difference, share) / (WEEK[season] * share)


def main():
    print(f"{'to see':<12} {'in a group':>10} {'half and half':>20} {'at 5 %':>18}")
    print(f"{'':<12} {'':>10} {'season':>11} {'winter':>8} {'season':>9} {'winter':>8}")
    for points in (1, 2, 4, 8):
        d = points / 100
        found = [weeks(d, share, season) for share in (0.5, 0.05) for season in WEEK]
        print(f"{points} points{'':<4} {cases(d):>10,.0f} {found[0]:>7,.1f} wk "
              f"{found[1]:>5,.0f} wk {found[2]:>6,.0f} wk {found[3]:>5,.0f} wk")


if __name__ == "__main__":
    main()
