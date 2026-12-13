from pathlib import Path

# Build a path to streets.txt relative to this Python script
script_folder = Path(__file__).parent
streets_file = script_folder / "streets.txt"

# Dictionary: node ID (string) -> degree (integer)
node_degree = {}

# Read the text file and split it into individual lines
lines = streets_file.read_text().splitlines()

# The first line contains the column headings, so skip it
roads_loaded = 0

for line in lines[1:]:
    if line.strip() == "":
        continue

    elements = line.split(",")

    from_node = elements[1]
    to_node = elements[2]

    roads_loaded += 1

    # Update the degree of the FROM-node
    if from_node in node_degree:
        node_degree[from_node] += 1
    else:
        node_degree[from_node] = 1

    # Update the degree of the TO-node
    if to_node in node_degree:
        node_degree[to_node] += 1
    else:
        node_degree[to_node] = 1

# Display information about the road network
print("Roads loaded:", roads_loaded)
print("Distinct nodes in the road network:", len(node_degree))
print("List of all distinct node IDs:", list(node_degree.keys()))

# Ask the user for node IDs until -1 is entered
node_id = ""

while node_id != "-1":
    node_id = input("Enter a node ID to get its degree (Enter -1 to exit): ")

    if node_id == "-1":
        break

    if node_id in node_degree:
        print("Degree of node", node_id + ":", node_degree[node_id])
    else:
        print("Node", node_id, "not found.")

print("Program finished")
