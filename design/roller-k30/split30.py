"""Check the actual exported split perimeter, pockets, keys and holes, in mm."""


def verify_split(profiles):
    assert set(profiles) == {"frame", "lid"}
    for role, data in profiles.items():
        lid = role == "lid"
        paths = data["edges"]
        assert len(paths) == (62 if lid else 132)
        segments = {frozenset(map(tuple, path)) for path in paths if len(path) == 2}
        circles = [path for path in paths if len(path) > 2]
        assert len(circles) == (6 if lid else 12)
        for hand in ((1,) if lid else (1, -1)):
            for side in (1, -1):
                def edge(x, y, u, v):
                    ends = frozenset(((side*x, hand*y), (side*u, hand*v)))
                    assert ends in segments, (role, ends)

                # One frame rail crosses the center, while the lids separate there.
                if lid:
                    edge(25.5, .4, 25.5, 56.9)
                    edge(12, .4, 25.5, .4)
                    edge(12, .4, 12, 6)
                else:
                    edge(25.5, -56.9, 25.5, 56.9)
                    edge(12, -6, 12, 6)
                edge(25.5, 56.9, 31, 56.9)
                edge(31, 56.9, 31, 79.8)
                edge(31, 79.8, 41.5, 79.8)
                edge(41.5, 79.8, 41.5, 127.5)
                edge(41.5, 127.5, 25.5, 127.5)
                radius = 27.82 if lid else 27.6
                a, b, c, d = (82.6, 94.2, 113.1, 124.7) if lid else (83, 93.8, 113.5, 124.3)
                for low, high in ((a, b), (c, d)):
                    edge(radius, low, radius, high)
                    edge(25.5, low, radius, low)
                    edge(25.5, high, radius, high)
                for low, high in ((79.8, a), (b, c), (d, 127.5)):
                    edge(25.5, low, 25.5, high)
                x0, x1, y0, y1 = (31, 38, 97, 111) if lid else (30.88, 38.12, 96.86, 111.14)
                for x in (x0, x1):
                    edge(x, y0, x, y1)
                for y in (y0, y1):
                    edge(x0, y, x1, y)
                for x, y in ((18.5, 19), (35, 87.65), (35, 119.65)):
                    def matches(path):
                        return (len(path) >= 30 and path[0] == path[-1]
                                and len(set(map(tuple, path))) >= 30
                                and all(abs((u-side*x)**2 + (v-hand*y)**2 - 2.25**2) < .001
                                        for u, v in path))
                    assert sum(map(matches, circles)) == 1, (role, side*x, hand*y)
