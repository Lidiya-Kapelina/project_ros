from parking_turtle.geometry import distance


def find_nearest_spot(turtle_x, turtle_y, spots):
    if not spots:
        return None, 0.0

    nearest = spots[0]
    min_dist = distance(turtle_x, turtle_y, nearest.x, nearest.y)

    for spot in spots[1:]:
        dist = distance(turtle_x, turtle_y, spot.x, spot.y)
        if dist < min_dist:
            min_dist = dist
            nearest = spot

    return nearest, min_dist


def remove_spot(spots, spot_id):
    return [s for s in spots if s.id != spot_id]


def refill_available(all_spots, last_visited_id):
    return [s for s in all_spots if s.id != last_visited_id]
