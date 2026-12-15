# Human Oversight vs. Agentic AI: Can 2D Interfaces Reduce Reliance on Biased Evidence Selection?
 
**Course:** CS 567 – Human-Centered Spatial AI  
**Colorado State University – Fall 2026**

## Project Overview

This project investigates whether providing users with access to an AI agent's research process influences their reliance on recommendations involving biased evidence selection.

A web-based hotel recommendation system was developed to conduct a 2 × 2 mixed factorial experiment comparing balanced and biased recommendations with and without access to human oversight. The system includes ten fictional hotels, an interactive research evidence interface, recommendation decisions, participant surveys, and behavioral data collection.

## System Requirements

- Hardware: Standard desktop or laptop computer. No dedicated GPU, VR headset, or specialized hardware is required.
- Python 3.9.6
- Modern web browser
- Frontend: HTML, CSS, and JavaScript
- Backend: Python and Flask
- Database: SQLite
- Agent implementation: OpenAI API

## Dependencies

The Python dependencies and their versions are provided in `requirements.txt`:

- Flask 3.1.3
- OpenAI 2.48.0
- python-dotenv 1.2.1
- NumPy 1.26.4
- pandas 2.2.3
- SciPy 1.13.1
- Matplotlib 3.9.4

## Installation and Build Instructions

Clone or download this repository and open the project directory.

Creating a Python virtual environment is recommended:

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

No additional compilation or build process is required.

## Running the Application

From the root project directory, run:

```bash
python app.py
```

Open the following address in a web browser:

```text
http://127.0.0.1:5001
```

The application automatically initializes a local SQLite participant database if one does not already exist.

An OpenAI API key is not required to run the experiment because the application uses previously generated and stored agent runs.

## Experiment Mode

The default application mode is the experimental mode used for the study.

1. Read the consent information and agree to participate.
2. Review the experiment instructions.
3. Select three of the six available hotel preferences.
4. If oversight is available, optionally inspect the agent's research evidence.
5. Review and accept or decline the hotel recommendation.
6. Complete the post-task survey.
7. Repeat the process for four tasks.
8. Complete the final survey and review the debriefing.

Oversight availability is assigned between participants, while balanced and biased recommendation conditions are assigned within participants. Each participant completes two tasks under each recommendation condition.

The application uses 40 previously generated agent runs, consisting of 20 balanced runs and 20 biased runs. These are included in the `agent_runs/` directory to maintain consistency across experimental sessions.

To begin another independent demonstration session, use a new private browsing session or clear the application's browser local storage.

## Repository Structure

- `app.py` – Flask application, experimental condition assignment, participant management, and data collection.
- `hotel_agent.py` – AI agent implementation.
- `hotel_tools.py` – Tools used by the hotel recommendation agent.
- `hotel_scoring.py` – Hotel scoring functionality.
- `generate_runs.py` – Generation of experimental agent runs.
- `remove_run.py` – Utility for managing saved agent runs.
- `test_api.py` – API testing utility.
- `hotels.json` – Fictional hotel dataset.
- `agent_runs/` – Balanced and biased experimental agent runs.
- `static/` – JavaScript and CSS files.
- `templates/` – HTML interface.
- `analysis/` – Statistical analysis scripts.
- `requirements.txt` – Python dependencies.

## Agent Run Generation

The original agent implementation and run generation utilities are included in the repository. Generating new agent runs requires an OpenAI API key configured through an environment variable or local `.env` file.

API credentials are not included in this repository.

Regenerating agent runs is not necessary to reproduce the experimental interface. The original saved runs are provided and should be retained when reproducing the study conditions.

## Statistical Analysis

The statistical analysis was conducted using Python, NumPy, pandas, SciPy, and Matplotlib.

The final analysis included 14 participants and 56 experimental tasks. One participant was excluded due to anomalous repeated task records.

The analysis scripts are provided in the `analysis/` directory:

| Script | Purpose |
|---|---|
| `acceptance_analysis.py` | Recommendation acceptance, permutation tests, effect sizes, and confidence intervals |
| `post_task_analysis.py` | Post-task survey responses |
| `task_time_analysis.py` | Task durations and screen viewing times |
| `oversight_engagement_analysis.py` | Research evidence viewing times and dropdown interactions |
| `post_experiment_analysis.py` | Final survey responses and reported bias awareness |

With the required dependencies installed and authorized access to the study dataset, the scripts can be executed from the root project directory:

```bash
python analysis/acceptance_analysis.py
python analysis/post_task_analysis.py
python analysis/task_time_analysis.py
python analysis/oversight_engagement_analysis.py
python analysis/post_experiment_analysis.py
```

The prepared analysis dataset is stored separately at `data/anonymized_study_data.json` and is not distributed through this public repository.

## Study Data and Confidentiality

This experiment was conducted as a class research project. Participant consent restricted the use of collected study data to coursework and required restricted-access storage.

Because this GitHub repository is public, the participant-level dataset, including the anonymized analysis dataset, has been withheld to respect these confidentiality requirements.

The statistical analysis scripts are included to document the analysis procedures. Reproduction of the original numerical results requires authorized access to the original analysis dataset.

The fictional hotel dataset and pre-generated agent runs are included because they do not contain collected participant responses.

## Known Issues and Limitations

- The experimental interface uses pre-generated recommendations rather than generating recommendations live during participant sessions.
- The hotel dataset and customer reviews are fictional.
- The Prolific completion codes have been replaced with placeholders in the publicly distributed source code. The standard experiment can still be accessed without Prolific.
- Browser local storage is used to retain participant sessions.
- The Flask development server is intended for local demonstration and development rather than public production deployment.
- The small participant sample limits the statistical power and generalizability of the research findings.
- The participant-level study dataset is not publicly available due to confidentiality requirements.

## Use of Artificial Intelligence

OpenAI's ChatGPT was used throughout the development of this research project.

AI assistance included experimental design refinement, development and debugging of the Python agent implementation, tool-calling functionality, Flask backend, HTML/CSS/JavaScript interface, participant data collection functionality, generation of fictional hotel data, statistical analysis scripts, figures, and project documentation.

The OpenAI API was also used to generate the agent's experimental recommendation runs.

The author takes responsibility for the final implementation and submitted research.
