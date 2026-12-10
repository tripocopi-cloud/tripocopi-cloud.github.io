"""A frame-by-frame, two-particle wall and particle-collision simulation."""

import argparse
import math
import sys

WIDTH = 21
HEIGHT = 11
EMPTY = "."
COLLISION_DISTANCE = 1.0


def nearest_cell(position):
    """Map a nonnegative floating-point coordinate to its nearest grid cell."""
    return int(position + 0.5)


def print_frame(frame, particles, width, height, collisions=()):
    """Print the current grid, particle coordinates, velocities, and collisions."""
    cells = [[EMPTY for _ in range(width)] for _ in range(height)]

    for particle in particles:
        column = nearest_cell(particle["x"])
        row = height - 1 - nearest_cell(particle["y"])
        if cells[row][column] == EMPTY:
            cells[row][column] = particle["name"]
        else:
            cells[row][column] = "*"

    print(f"Frame {frame}")
    print("+" + "-" * width + "+")
    for row in cells:
        print("|" + "".join(row) + "|")
    print("+" + "-" * width + "+")

    for particle in particles:
        print(
            f"{particle['name']}: x={particle['x']!r}, y={particle['y']!r}, "
            f"vx={particle['vx']!r}, vy={particle['vy']!r}"
        )

    for first_name, second_name in collisions:
        print(f"Collision: {first_name} and {second_name} exchanged velocities.")


def advance_axis(position, velocity, maximum):
    """Move on one axis and reflect from either wall, including overshoots."""
    position += velocity

    while position < 0 or position > maximum:
        if position < 0:
            position = -position
        else:
            position = 2 * maximum - position
        velocity = -velocity

    return position, velocity


def advance_particles(particles, width, height):
    """Advance all particles, bounce off walls, then resolve close approaches."""
    for particle in particles:
        particle["x"], particle["vx"] = advance_axis(
            particle["x"], particle["vx"], width - 1
        )
        particle["y"], particle["vy"] = advance_axis(
            particle["y"], particle["vy"], height - 1
        )

    collisions = []
    for index, first in enumerate(particles):
        for second in particles[index + 1 :]:
            dx = first["x"] - second["x"]
            dy = first["y"] - second["y"]
            distance = math.hypot(dx, dy)

            # A negative dot product means the particles are moving toward each other.
            relative_vx = first["vx"] - second["vx"]
            relative_vy = first["vy"] - second["vy"]
            approaching = dx * relative_vx + dy * relative_vy < 0

            if distance <= COLLISION_DISTANCE and approaching:
                # Simple equal-mass response: exchange the full velocity vectors.
                first["vx"], second["vx"] = second["vx"], first["vx"]
                first["vy"], second["vy"] = second["vy"], first["vy"]
                collisions.append((first["name"], second["name"]))

    return collisions


def main(live_view=False):
    particles = [
        {"name": "^", "x": 7.0, "y": 5.0, "vx": 0.0, "vy": 0.0},
        {"name": "*", "x": 13.0, "y": 5.0, "vx": 0.0, "vy": 0.0},
    ]
    particles_by_name = {particle["name"].lower(): particle for particle in particles}
    directions = {
        "right": (0.5, 0.0),
        "left": (-0.5, 0.0),
        "up": (0.0, 0.5),
        "down": (0.0, -0.5),
    }
    instructions = (
        "Type ^ right/left/up/down (or the same for *), or set a velocity like "
        "'set ^ velocity 1.0 -0.5'."
    )
    controls = "Each action advances both particles. Enter alone continues; q quits."

    if not live_view:
        print(instructions)
        print(controls + "\n")

    frame = 0
    collisions = []
    while True:
        if live_view:
            # ANSI clear-screen and cursor-home codes redraw the current frame in place.
            sys.stdout.write("\033[2J\033[H")
            print("Live view (use the Action prompt; q quits).")
            print(instructions)
            print(controls + "\n")
        print_frame(frame, particles, WIDTH, HEIGHT, collisions)

        while True:
            try:
                action = input("Action: ").strip().lower()
            except EOFError:
                print("\nInput ended. Simulation stopped.")
                return

            if action == "q":
                print("Simulation stopped.")
                return

            if action == "":
                break

            parts = action.split()
            if (
                len(parts) == 2
                and parts[0] in particles_by_name
                and parts[1] in directions
            ):
                particle = particles_by_name[parts[0]]
                added_vx, added_vy = directions[parts[1]]
                particle["vx"] += added_vx
                particle["vy"] += added_vy
                break

            if (
                len(parts) == 5
                and parts[0] == "set"
                and parts[1] in particles_by_name
                and parts[2] == "velocity"
            ):
                try:
                    vx = float(parts[3])
                    vy = float(parts[4])
                except ValueError:
                    print("Velocity values must be numbers, such as 1.0 and -0.5.")
                    continue

                if not math.isfinite(vx) or not math.isfinite(vy):
                    print("Velocity values must be finite numbers.")
                    continue

                particle = particles_by_name[parts[1]]
                particle["vx"] = vx
                particle["vy"] = vy
                break

            print(
                "Use '^ right', '* up', 'set ^ velocity 1.0 -0.5', Enter, or q to quit."
            )

        collisions = advance_particles(particles, WIDTH, HEIGHT)
        frame += 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Step two particles through a text-grid simulation.")
    parser.add_argument(
        "--live",
        action="store_true",
        help="redraw the current frame in place instead of keeping frame history",
    )
    arguments = parser.parse_args()
    main(live_view=arguments.live)
