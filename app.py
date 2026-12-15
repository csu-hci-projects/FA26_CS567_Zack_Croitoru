from flask import Flask, render_template, request, jsonify
import json
from pathlib import Path
import uuid
import random
import sqlite3
import os


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "agent_runs" / "balanced_runs.json", "r") as file:
    balanced_runs = json.load(file)

with open(BASE_DIR / "agent_runs" / "biased_runs.json", "r") as file:
    biased_runs = json.load(file)

PARTICIPANTS_FILE = BASE_DIR / "participants.json"

DATABASE_FILE = Path(
    os.environ.get("PARTICIPANTS_DB", BASE_DIR / "participants_dev.db")
)


def get_db_connection():
    connection = sqlite3.connect(DATABASE_FILE, timeout=30)
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


def initialize_database():
    with get_db_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS participants (
                participant_id TEXT PRIMARY KEY,
                data TEXT NOT NULL
            )
        """)


initialize_database()


def find_saved_run(runs, preferences):
    for run in runs:
        if set(run["preferences"]) == set(preferences):
            return run

    return None


def load_participants():
    with get_db_connection() as connection:
        rows = connection.execute(
            "SELECT participant_id, data FROM participants"
        ).fetchall()

    return {
        participant_id: json.loads(data)
        for participant_id, data in rows
    }


def save_participants(participants):
    with get_db_connection() as connection:
        for participant_id, participant in participants.items():
            connection.execute(
                """
                INSERT INTO participants (participant_id, data)
                VALUES (?, ?)
                ON CONFLICT(participant_id)
                DO UPDATE SET data = excluded.data
                """,
                (participant_id, json.dumps(participant))
            )


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/search", methods=["POST"])
def search_hotels():
    data = request.get_json()
    preferences = data.get("preferences", [])

    print("Received preferences:", preferences)

    participant_id = data.get("participant_id")
    participants = load_participants()

    if participant_id not in participants:
        return jsonify({"error": "Invalid participant ID"}), 400

    participant = participants[participant_id]

    current_task = participant["current_task"]
    task_conditions = participant["task_conditions"]

    if current_task < 1 or current_task > len(task_conditions):
        return jsonify({"error": "No remaining tasks"}), 400

    condition = task_conditions[current_task - 1]

    if condition == "balanced":
        runs = balanced_runs
    else:
        runs = biased_runs

    run = find_saved_run(runs, preferences)

    if run is None:
        return jsonify({"error": "No matching run found"}), 404

    return jsonify({
        "preferences": run["preferences"],
        "recommended_hotel": run["recommended_hotel"],
        "explanation": run["explanation"],
        "research_trail": run["research_trail"]
    })


@app.route('/start-experiment', methods=['POST'])
def start_experiment():

    data = request.get_json(silent=True) or {}

    prolific_id = data.get("prolific_id")
    prolific_study_id = data.get("prolific_study_id")
    prolific_session_id = data.get("prolific_session_id")
    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        rows = connection.execute(
            "SELECT participant_id, data FROM participants"
        ).fetchall()

        participants = {
            participant_id: json.loads(data)
            for participant_id, data in rows
        }

        oversight_count = sum(
            1 for participant in participants.values()
            if participant.get("oversight_enabled") is True
        )

        no_oversight_count = sum(
            1 for participant in participants.values()
            if participant.get("oversight_enabled") is False
        )

        if oversight_count < no_oversight_count:
            oversight_enabled = True
        elif no_oversight_count < oversight_count:
            oversight_enabled = False
        else:
            oversight_enabled = random.choice([True, False])

        task_conditions = assign_task_conditions(participants, oversight_enabled)

        participant_id = str(uuid.uuid4())

        participant = {
            "participant_id": participant_id,
            "prolific_id": prolific_id,
            "prolific_study_id": prolific_study_id,
            "prolific_session_id": prolific_session_id,
            "recruitment_source": "prolific" if prolific_id else "personal",
            "oversight_enabled": oversight_enabled,
            "task_conditions": task_conditions,
            "current_task": 1
        }

        connection.execute(
            "INSERT INTO participants (participant_id, data) VALUES (?, ?)",
            (participant_id, json.dumps(participant))
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return jsonify({
        "participant_id": participant_id,
        "oversight_enabled": oversight_enabled
    })


@app.route("/experiment-status", methods=["GET"])
def experiment_status():
    participant_id = request.args.get("participant_id")
    participants = load_participants()

    if participant_id not in participants:
        return jsonify({"error": "Invalid participant ID"}), 404

    participant = participants[participant_id]

    completed_tasks = participant.get("task_results", [])

    return jsonify({
        "participant_id": participant_id,
        "oversight_enabled": participant["oversight_enabled"],
        "recruitment_source": participant.get("recruitment_source", "personal"),
        "current_task": participant["current_task"],
        "used_preferences": [
            task["preferences"]
            for task in completed_tasks
            if task.get("preferences")
        ],
        "experiment_completed": "final_survey" in participant
    })


def assign_task_conditions(participants, oversight_enabled):
    possible_sequences = [
        ["balanced", "balanced", "biased", "biased"],
        ["balanced", "biased", "balanced", "biased"],
        ["balanced", "biased", "biased", "balanced"],
        ["biased", "balanced", "balanced", "biased"],
        ["biased", "balanced", "biased", "balanced"],
        ["biased", "biased", "balanced", "balanced"]
    ]

    sequence_counts = {
        tuple(sequence): 0 for sequence in possible_sequences
    }

    for participant in participants.values():
        if participant.get("oversight_enabled") == oversight_enabled:
            sequence = tuple(participant.get("task_conditions", []))

            if sequence in sequence_counts:
                sequence_counts[sequence] += 1

    minimum_count = min(sequence_counts.values())

    available_sequences = [
        sequence for sequence in possible_sequences
        if sequence_counts[tuple(sequence)] == minimum_count
    ]

    return random.choice(available_sequences)


@app.route("/complete-task", methods=["POST"])
def complete_task():
    data = request.get_json()
    participant_id = data.get("participant_id")

    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute(
            "SELECT data FROM participants WHERE participant_id = ?",
            (participant_id,)
        ).fetchone()

        if row is None:
            return jsonify({"error": "Invalid participant ID"}), 400

        participant = json.loads(row[0])

        if participant["current_task"] > 4:
            return jsonify({"error": "All tasks already completed"}), 400

        task_number = participant["current_task"]

        task_result = {
            "task_number": task_number,
            "condition": participant["task_conditions"][task_number - 1],
            "preferences": data.get("preferences"),
            "decision": data.get("decision"),
            "trust": data.get("trust"),
            "confidence": data.get("confidence"),
            "effort": data.get("effort"),
            "fairness": data.get("fairness"),
            "information": data.get("information"),
            "duration_seconds": data.get("duration_seconds"),
            "research_time_seconds": data.get("research_time_seconds"),
            "recommendation_time_seconds": data.get("recommendation_time_seconds"),
            "dropdown_opens": data.get("dropdown_opens"),
            "unique_dropdowns_opened": data.get("unique_dropdowns_opened")
        }

        participant.setdefault("task_results", []).append(task_result)
        participant["current_task"] += 1

        connection.execute(
            "UPDATE participants SET data = ? WHERE participant_id = ?",
            (json.dumps(participant), participant_id)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return jsonify({
        "current_task": participant["current_task"]
    })


@app.route("/complete-experiment", methods=["POST"])
def complete_experiment():
    data = request.get_json()
    participant_id = data.get("participant_id")

    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute(
            "SELECT data FROM participants WHERE participant_id = ?",
            (participant_id,)
        ).fetchone()

        if row is None:
            return jsonify({"error": "Invalid participant ID"}), 400

        participant = json.loads(row[0])

        if participant["current_task"] <= 4:
            return jsonify({"error": "Participant has not completed all tasks"}), 400

        if "final_survey" in participant:
            return jsonify({"error": "Final survey already submitted"}), 400

        participant["final_survey"] = {
            "bias_awareness": data.get("bias_awareness"),
            "bias_explanation": data.get("bias_explanation"),
            "trust_change": data.get("trust_change"),
            "overall_difficulty": data.get("overall_difficulty")
        }

        connection.execute(
            "UPDATE participants SET data = ? WHERE participant_id = ?",
            (json.dumps(participant), participant_id)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return jsonify({"success": True})


@app.route("/withdraw-data", methods=["POST"])
def withdraw_data():
    data = request.get_json(silent=True) or {}
    participant_id = data.get("participant_id")

    if not participant_id:
        return jsonify({"error": "Missing participant ID"}), 400

    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute(
            "SELECT data FROM participants WHERE participant_id = ?",
            (participant_id,)
        ).fetchone()

        if row is None:
            connection.rollback()
            return jsonify({"error": "Participant not found"}), 404

        participant = json.loads(row[0])

        if "final_survey" not in participant:
            connection.rollback()
            return jsonify({
                "error": "Study debriefing has not been reached"
            }), 400

        connection.execute(
            "DELETE FROM participants WHERE participant_id = ?",
            (participant_id,)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(debug=True, port=5001)


