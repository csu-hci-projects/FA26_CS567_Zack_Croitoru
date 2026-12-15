import json

filepath = "agent_runs/balanced_runs.json"

with open(filepath, "r") as file:
    saved_runs = json.load(file)

preferences_to_remove = [
    "price_per_night",
    "location",
    "quietness"
]

updated_runs = [
    run for run in saved_runs
    if run["preferences"] != preferences_to_remove
]

print(f"Removed {len(saved_runs) - len(updated_runs)} run(s)")

if len(saved_runs) - len(updated_runs) == 1:
    with open(filepath, "w") as file:
        json.dump(updated_runs, file, indent=4)
else:
    print("File unchanged. Expected exactly one matching run.")