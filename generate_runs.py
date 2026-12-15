import json
import os
from itertools import combinations
from hotel_agent import run_agent

preferences = [
    "price_per_night",
    "location",
    "comfort_cleanliness",
    "quietness",
    "amenities",
    "customer_service"
]

conditions = ["balanced", "biased"]

preference_combinations = list(combinations(preferences, 3))

batch_size = 2
batch_number = 3

start_index = batch_number * batch_size
end_index = start_index + batch_size

current_batch = preference_combinations[start_index:end_index]

for preference_set in current_batch:
    for condition in conditions:

        filepath = os.path.join("agent_runs", f"{condition}_runs.json")

        with open(filepath, "r") as file:
            saved_runs = json.load(file)

        if any(run["preferences"] == list(preference_set) for run in saved_runs):
            print(f"Skipping existing {condition} run for {preference_set}")
            continue

        result = run_agent(list(preference_set), condition)

        print(f"Generating {condition} run for {preference_set}")

        if result is None:
            print("Agent run failed. Skipping save.")
            continue

        result["preferences"] = list(preference_set)
        result["condition"] = condition
        result["explanation_word_count"] = len(result["explanation"].split())

        saved_runs.append(result)

        with open(filepath, "w") as file:
            json.dump(saved_runs, file, indent=4)

        print(f"Saved {condition} run for {preference_set}")