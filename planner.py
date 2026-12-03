from places_data import PLACES, WALK_SPEED
from tour_optimizer import best_order, walk


# Qasim Imran (BSAI25054)
def time_text(minutes):
    h = int(minutes // 60) % 24
    m = int(minutes % 60)
    return str(h).zfill(2) + ":" + str(m).zfill(2)


def make_schedule(order, start_time):
    plan = []
    clock = start_time * 60
    for i in range(len(order)):
        place = order[i]
        walk_min = 0
        if i > 0:
            walk_min = round(walk(order[i - 1], place) / WALK_SPEED)
        clock = clock + walk_min
        arrive = clock
        stay = PLACES[place]["visit"]
        clock = clock + stay
        plan.append({"place": place, "walk": walk_min, "arrive": arrive, "leave": clock})
    return plan


def check_constraints(plan, start_time, hours):
    problems = []
    end_limit = (start_time + hours) * 60
    if plan[-1]["leave"] > end_limit:
        problems.append("Tour ends at " + time_text(plan[-1]["leave"]) + ", after your time limit " + time_text(end_limit))
    for stop in plan:
        p = PLACES[stop["place"]]
        if stop["arrive"] < p["open"] * 60 or stop["leave"] > p["close"] * 60:
            problems.append(stop["place"] + ": visit " + time_text(stop["arrive"]) + "-" + time_text(stop["leave"]) +
                            " is outside opening hours " + str(p["open"]) + ":00-" + str(p["close"]) + ":00")
    return problems


def choose_places(places, removed):
    worst = None
    for p in places:
        if worst is None:
            worst = p
        elif PLACES[p]["score"] < PLACES[worst]["score"]:
            worst = p
        elif PLACES[p]["score"] == PLACES[worst]["score"] and PLACES[p]["visit"] > PLACES[worst]["visit"]:
            worst = p
    places.remove(worst)
    removed.append(worst)
    return places


def run_planner(start, wanted, start_time, hours):
    places = []
    for p in wanted:
        if p != start:
            places.append(p)
    removed = []
    while not fits_in_time(start, places, start_time, hours) and len(places) > 0:
        places = choose_places(places, removed)

    for p in removed[::-1]:
        if fits_in_time(start, places + [p], start_time, hours):
            places.append(p)
            removed.remove(p)

    order = best_order(start, [start] + places)
    plan = make_schedule(order, start_time)
    problems = check_constraints(plan, start_time, hours)
    return plan, problems, removed


def fits_in_time(start, places, start_time, hours):
    order = best_order(start, [start] + places)
    plan = make_schedule(order, start_time)
    return plan[-1]["leave"] <= (start_time + hours) * 60
