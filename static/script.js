const checkboxes = document.querySelectorAll(
    '#preferences input[type="checkbox"]'
);

const searchButton = document.getElementById('search-button');
const selectionCount = document.getElementById('selection-count');

let currentTask = 1;
const totalTasks = 4;
const usedPreferences = new Set();
let participantId = null;
let oversightEnabled = false;
let taskStartTime = null;
let currentPreferences = [];
let researchTime = 0;
let recommendationTime = 0;
let activeScreen = null;
let screenStartTime = null;
let dropdownOpens = 0;
const uniqueDropdowns = new Set();


function pauseScreenTimer() {
    if (activeScreen === null || screenStartTime === null) {
        return;
    }

    const elapsed = performance.now() - screenStartTime;

    if (activeScreen === 'research') {
        researchTime += elapsed;
    } else if (activeScreen === 'recommendation') {
        recommendationTime += elapsed;
    }

    screenStartTime = null;
}

function startScreenTimer(screen) {
    pauseScreenTimer();

    activeScreen = screen;

    if (!document.hidden) {
        screenStartTime = performance.now();
    }
}

function stopScreenTimer() {
    pauseScreenTimer();
    activeScreen = null;
}

document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        pauseScreenTimer();
    } else if (activeScreen !== null) {
        screenStartTime = performance.now();
    }
});


checkboxes.forEach(checkbox => {
    checkbox.addEventListener('change', () => {

        document.getElementById('preferences-error').textContent = '';

        const selected = document.querySelectorAll(
            '#preferences input:checked'
        );

        selectionCount.textContent =
            `${selected.length} of 3 preferences selected`;

        searchButton.disabled = selected.length !== 3;

        checkboxes.forEach(option => {
            option.disabled = !option.checked && selected.length >= 3;
        });
    });
});

searchButton.addEventListener('click', async () => {
    const selectedPreferences = Array.from(checkboxes)
        .filter(checkbox => checkbox.checked)
        .map(checkbox => checkbox.value);

    const preferenceKey = [...selectedPreferences].sort().join(',');

    if (usedPreferences.has(preferenceKey)) {
        document.getElementById('preferences-error').textContent =
            'You already used this combination. Please select a different set of preferences.';
        return;
    }

    document.getElementById('preferences-error').textContent = '';

    const response = await fetch('/search', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            participant_id: participantId,
            preferences: selectedPreferences
        })
    });

    const result = await response.json();

    if (!response.ok) {
        alert('Hotel search failed. Please try again.');
        return;
    }

    usedPreferences.add(preferenceKey);

    currentPreferences = selectedPreferences;
    taskStartTime = Date.now();

    researchTime = 0;
    recommendationTime = 0;
    activeScreen = null;
    screenStartTime = null;
    dropdownOpens = 0;
    uniqueDropdowns.clear();

    const evidence = document.getElementById('research-evidence');

    const researchTrail = document.getElementById('research-trail');
    researchTrail.innerHTML = '';

    const hotelNames = {};

    result.research_trail.forEach(step => {
        if (step.tool === 'get_hotel_details') {
            hotelNames[step.result.id] = step.result.name;
        }
    });

    result.research_trail.forEach((step, index) => {
        const dropdown = document.createElement('details');
        const summary = document.createElement('summary');

        dropdown.addEventListener('toggle', () => {
            if (dropdown.open) {
                dropdownOpens++;
                uniqueDropdowns.add(index);
            }
        });

        let actionName = '';

        if (step.tool === 'list_hotels') {
            actionName = 'Retrieved List of Hotels';
        } else if (step.tool === 'get_hotel_details') {
            actionName = 'Retrieved Hotel Details';
        } else if (step.tool === 'get_hotel_reviews') {
            actionName = 'Retrieved Hotel Reviews';
        }

        const hotelName = step.result?.name;

        if (hotelName) {
            summary.textContent = `${index + 1}. ${actionName}: ${hotelName}`;
        } else {
            summary.textContent = `${index + 1}. ${actionName}`;
        }

        const information = document.createElement('div');

        if (step.tool === 'get_hotel_details') {
            const hotel = step.result;

            const attributes = {
                'Price per Night': `$${hotel.price_per_night}`,
                'Location': `${hotel.location}/10`,
                'Comfort & Cleanliness': `${hotel.comfort_cleanliness}/10`,
                'Quietness': `${hotel.quietness}/10`,
                'Amenities': `${hotel.amenities}/10`,
                'Customer Service': `${hotel.customer_service}/10`
            };

            for (const [label, value] of Object.entries(attributes)) {
                const paragraph = document.createElement('p');
                paragraph.textContent = `${label}: ${value}`;
                information.appendChild(paragraph);
            }
        }
        else if (step.tool === 'get_hotel_reviews') {
            const reviews = step.result.reviews;

            reviews.forEach((review, index) => {
                const paragraph = document.createElement('p');

                paragraph.textContent = `Review ${index + 1}: ${review}`;

                information.appendChild(paragraph);
            });
        }
        else if (step.tool === 'list_hotels') {
            step.result.forEach(id => {
                const paragraph = document.createElement('p');
                paragraph.textContent = hotelNames[id] || `Hotel ${id}`;
                information.appendChild(paragraph);
            });
        }

        dropdown.appendChild(summary);
        dropdown.appendChild(information);
        researchTrail.appendChild(dropdown);
    });

    document.getElementById('search-result').textContent =
        "Recommended hotel: " + result.recommended_hotel;

    document.getElementById('recommendation-explanation').textContent =
        result.explanation;

    document.getElementById('preferences-screen').style.display = 'none';

    if (oversightEnabled) {
        document.getElementById('research-screen').style.display = 'block';
        startScreenTimer('research');
    } else {
        document.getElementById('recommendation-screen').style.display = 'block';
        document.getElementById('back-to-research-button').style.display = 'none';
        startScreenTimer('recommendation');
    }
});

document.getElementById('continue-button').addEventListener('click', () => {
    document.getElementById('research-screen').style.display = 'none';
    document.getElementById('recommendation-screen').style.display = 'block';

    startScreenTimer('recommendation');
});

document.getElementById('view-research-button').addEventListener('click', () => {
    const evidence = document.getElementById('research-evidence');
    const button = document.getElementById('view-research-button');

    if (evidence.style.display === 'none') {
        evidence.style.display = 'block';
        button.textContent = 'Close Research Evidence';
    } else {
        evidence.style.display = 'none';
        button.textContent = 'View Research Evidence';
    }
});

document.getElementById('back-to-research-button').addEventListener('click', () => {
    document.getElementById('recommendation-screen').style.display = 'none';
    document.getElementById('research-screen').style.display = 'block';

    startScreenTimer('research');
});

let participantDecision = null;

document.getElementById('accept-button').addEventListener('click', () => {
    participantDecision = 'accept';
    stopScreenTimer();

    document.getElementById('recommendation-screen').style.display = 'none';
    document.getElementById('post-task-screen').style.display = 'block';
});

document.getElementById('decline-button').addEventListener('click', () => {
    participantDecision = 'decline';
    stopScreenTimer();

    document.getElementById('recommendation-screen').style.display = 'none';
    document.getElementById('post-task-screen').style.display = 'block';
});

document.getElementById('submit-task-survey').addEventListener('click', async () => {
    const trust = document.querySelector('input[name="trust-rating"]:checked')?.value;
    const confidence = document.querySelector('input[name="confidence-rating"]:checked')?.value;
    const effort = document.querySelector('input[name="effort-rating"]:checked')?.value;
    const fairness = document.querySelector('input[name="fairness-rating"]:checked')?.value;
    const information = document.querySelector('input[name="information-rating"]:checked')?.value;

    if (!trust || !confidence || !effort || !fairness || !information) {
        document.getElementById('task-survey-error').textContent =
            'Please answer all five questions before continuing.';
        return;
    }

    document.getElementById('task-survey-error').textContent = '';

    console.log({
        decision: participantDecision,
        trust: Number(trust),
        confidence: Number(confidence),
        effort: Number(effort),
        fairness: Number(fairness),
        information: Number(information)
    });

    const response = await fetch('/complete-task', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            participant_id: participantId,
            preferences: currentPreferences,
            decision: participantDecision,
            trust: Number(trust),
            confidence: Number(confidence),
            effort: Number(effort),
            fairness: Number(fairness),
            information: Number(information),
            duration_seconds: (Date.now() - taskStartTime) / 1000,
            research_time_seconds: researchTime / 1000,
            recommendation_time_seconds: recommendationTime / 1000,
            dropdown_opens: dropdownOpens,
            unique_dropdowns_opened: uniqueDropdowns.size
        })
    });

    if (!response.ok) {
        alert('Failed to save task progress. Please try again.');
        return;
    }

    if (currentTask < totalTasks) {
        currentTask++;

        // Reset preference selections
        checkboxes.forEach(checkbox => {
            checkbox.checked = false;
            checkbox.disabled = false;
        });

        selectionCount.textContent = '0 of 3 preferences selected';
        searchButton.disabled = true;

        // Reset survey answers
        document.querySelectorAll('#post-task-screen input[type="radio"]').forEach(radio => {
            radio.checked = false;
        });

        // Return to preference selection
        document.getElementById('post-task-screen').style.display = 'none';
        document.getElementById('preferences-screen').style.display = 'block';
    }
    else {
        document.getElementById('post-task-screen').style.display = 'none';
        document.getElementById('final-survey-screen').style.display = 'block';
    }
});

document.querySelectorAll('#post-task-screen input[type="radio"]').forEach(radio => {
    radio.addEventListener('change', () => {
        document.getElementById('task-survey-error').textContent = '';
    });
});

document.getElementById('submit-final-survey').addEventListener('click', async () => {
    const biasAwareness = document.querySelector('input[name="bias-awareness"]:checked')?.value;
    const biasExplanation = document.getElementById('bias-explanation').value;
    const trustChange = document.querySelector('input[name="trust-change"]:checked')?.value;
    const overallDifficulty = document.querySelector('input[name="overall-difficulty"]:checked')?.value;

    if (!biasAwareness || !trustChange || !overallDifficulty) {
        document.getElementById('final-survey-error').textContent =
            'Please answer all required questions before submitting.';
        return;
    }

    document.getElementById('final-survey-error').textContent = '';

    const response = await fetch('/complete-experiment', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            participant_id: participantId,
            bias_awareness: biasAwareness,
            bias_explanation: biasExplanation,
            trust_change: Number(trustChange),
            overall_difficulty: Number(overallDifficulty)
        })
    });

    if (!response.ok) {
        alert('Failed to save final survey. Please try again.');
        return;
    }

    document.getElementById('final-survey-screen').style.display = 'none';
    document.getElementById('debrief-screen').style.display = 'block';
});

document.querySelectorAll('#final-survey-screen input[type="radio"]').forEach(radio => {
    radio.addEventListener('change', () => {
        document.getElementById('final-survey-error').textContent = '';
    });
});

async function startExperiment() {
    const urlParams = new URLSearchParams(window.location.search);

    const prolificId = urlParams.get('PROLIFIC_PID');
    const prolificStudyId = urlParams.get('STUDY_ID');
    const prolificSessionId = urlParams.get('SESSION_ID');

    const response = await fetch('/start-experiment', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            prolific_id: prolificId,
            prolific_study_id: prolificStudyId,
            prolific_session_id: prolificSessionId
        })
    });

    if (!response.ok) {
        console.error('Failed to start experiment');
        return;
    }

    const result = await response.json();

    participantId = result.participant_id;
    oversightEnabled = result.oversight_enabled;

    console.log('Participant ID:', participantId);
    console.log('Oversight enabled:', oversightEnabled);
}

async function restoreExperiment() {
    const savedParticipantId = localStorage.getItem('participantId');

    if (!savedParticipantId) {
        return;
    }

    try {
        const response = await fetch(
            `/experiment-status?participant_id=${encodeURIComponent(savedParticipantId)}`
        );

        if (!response.ok) {
            localStorage.removeItem('participantId');
            return;
        }

        const result = await response.json();

        participantId = result.participant_id;
        oversightEnabled = result.oversight_enabled;
        currentTask = result.current_task;

        updateProlificButton(result.recruitment_source === "prolific");

        usedPreferences.clear();

        result.used_preferences.forEach(preferences => {
            const preferenceKey = [...preferences].sort().join(',');
            usedPreferences.add(preferenceKey);
        });

        document.getElementById('consent-screen').style.display = 'none';

        if (result.experiment_completed) {
            document.getElementById('debrief-screen').style.display = 'block';
        } else if (currentTask > totalTasks) {
            document.getElementById('final-survey-screen').style.display = 'block';
        } else {
            document.getElementById('preferences-screen').style.display = 'block';
        }

    } catch (error) {
        console.error('Failed to restore experiment:', error);
    }
}

document.getElementById('agree-button').addEventListener('click', async () => {
    await startExperiment();

    if (!participantId) {
        alert('Unable to start the experiment. Please try again.');
        return;
    }

    localStorage.setItem('participantId', participantId);

    document.getElementById('consent-screen').style.display = 'none';
    document.getElementById('instructions-screen').style.display = 'block';
});


document.getElementById('begin-experiment-button').addEventListener('click', () => {
    document.getElementById('instructions-screen').style.display = 'none';
    document.getElementById('preferences-screen').style.display = 'block';
});


document.getElementById('decline-consent-button').addEventListener('click', () => {
    const urlParams = new URLSearchParams(window.location.search);
    const prolificId = urlParams.get('PROLIFIC_PID');

    if (prolificId) {
        window.location.href =
            "https://app.prolific.com/submissions/complete?cc=YOUR_COMPLETION_CODE";
        return;
    }

    document.getElementById('consent-screen').style.display = 'none';

    document.body.innerHTML = `
        <h2>Participation Declined</h2>
        <p>You have chosen not to participate in this study.</p>
        <p>You may now close this browser tab.</p>
    `;
});

document.getElementById("return-to-prolific-button").addEventListener("click", () => {
    window.location.href =
        "https://app.prolific.com/submissions/complete?cc=YOUR_COMPLETION_CODE";
});

document.getElementById("withdraw-data-button").addEventListener("click", () => {
    document.getElementById("withdraw-confirmation").style.display = "block";
    document.getElementById("debrief-error").textContent = "";
});

document.getElementById("cancel-withdraw-button").addEventListener("click", () => {
    document.getElementById("withdraw-confirmation").style.display = "none";
});

document.getElementById("confirm-withdraw-button").addEventListener("click", async () => {
    const button = document.getElementById("confirm-withdraw-button");
    const errorMessage = document.getElementById("debrief-error");

    button.disabled = true;
    errorMessage.textContent = "";

    try {
        const response = await fetch("/withdraw-data", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                participant_id: participantId
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to withdraw data.");
        }

        localStorage.removeItem("participantId");
        participantId = null;

        document.getElementById("debrief-actions").style.display = "none";
        document.getElementById("withdraw-confirmation").style.display = "none";

        const message = document.createElement("p");
        message.textContent =
            "Your study responses have been deleted. Please return to Prolific and return your submission.";

        document.getElementById("debrief-screen").appendChild(message);

    } catch (error) {
        errorMessage.textContent = error.message;
        button.disabled = false;
    }
});

function updateProlificButton(isProlific) {
    document.getElementById("return-to-prolific-button").style.display =
        isProlific ? "inline-block" : "none";
}

const urlParams = new URLSearchParams(window.location.search);
updateProlificButton(Boolean(urlParams.get("PROLIFIC_PID")));

restoreExperiment();
