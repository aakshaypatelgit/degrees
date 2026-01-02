import csv
import sys
from util import Node, QueueFrontier

# Data structures
names = {}
people = {}
movies = {}


def load_data(directory):
    """Load data from CSV files into memory."""
    # Load people
    with open(f"{directory}/people.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            people[row["id"]] = {
                "name": row["name"],
                "birth": row["birth"],
                "movies": set()
            }
            names.setdefault(row["name"].lower(), set()).add(row["id"])

    # Load movies
    with open(f"{directory}/movies.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            movies[row["id"]] = {
                "title": row["title"],
                "year": row["year"],
                "stars": set()
            }

    # Load stars
    with open(f"{directory}/stars.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            people[row["person_id"]]["movies"].add(row["movie_id"])
            movies[row["movie_id"]]["stars"].add(row["person_id"])


def person_id_for_name(name):
    """Returns person_id for a person's name."""
    person_ids = list(names.get(name.lower(), set()))
    if len(person_ids) == 0:
        return None
    elif len(person_ids) > 1:
        print(f"Which '{name}'?")
        for pid in person_ids:
            person = people[pid]
            print(f"ID: {pid}, Name: {person['name']}, Birth: {person['birth']}")
        return input("Intended Person ID: ")
    else:
        return person_ids[0]


def neighbors_for_person(person_id):
    """Returns (movie_id, person_id) pairs for people who starred with a given person."""
    neighbors = set()
    for movie_id in people[person_id]["movies"]:
        for star_id in movies[movie_id]["stars"]:
            neighbors.add((movie_id, star_id))
    return neighbors


def shortest_path(source, target):
    """Returns shortest list of (movie_id, person_id) from source to target."""
    start = Node(state=source, parent=None, action=None)
    frontier = QueueFrontier()
    frontier.add(start)

    explored = set()

    while not frontier.empty():
        node = frontier.remove()

        if node.state == target:
            path = []
            while node.parent is not None:
                path.append((node.action, node.state))
                node = node.parent
            path.reverse()
            return path

        explored.add(node.state)

        for movie_id, person_id in neighbors_for_person(node.state):
            if person_id not in explored and not frontier.contains_state(person_id):
                child = Node(
                    state=person_id,
                    parent=node,
                    action=movie_id
                )
                frontier.add(child)

    return None


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python degrees.py [directory]")

    print("Loading data...")
    load_data(sys.argv[1])
    print("Data loaded.")

    source = person_id_for_name(input("Name: "))
    if source is None:
        sys.exit("Person not found.")

    target = person_id_for_name(input("Name: "))
    if target is None:
        sys.exit("Person not found.")

    path = shortest_path(source, target)

    if path is None:
        print("Not connected.")
    else:
        degrees = len(path)
        print(f"{degrees} degrees of separation.")
        person1 = source

        for i, (movie_id, person2) in enumerate(path):
            movie = movies[movie_id]["title"]
            name1 = people[person1]["name"]
            name2 = people[person2]["name"]
            print(f"{i + 1}: {name1} and {name2} starred in {movie}")
            person1 = person2


if __name__ == "__main__":
    main()
