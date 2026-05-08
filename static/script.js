const destinationInput = document.getElementById('destination');
const destinationSuggestions = document.getElementById('destination-suggestions');
const destinationPlaceIdInput = document.getElementById('destination-place-id');
const destinationError = document.getElementById('destination-error');
const destinationHelp = document.getElementById('destination-help');
let destinationLookup = {};
let destinationFetchTimer = null;

function clearDestinationError() {
    destinationError.textContent = '';
    destinationError.classList.add('hidden');
    destinationInput.classList.remove('input-error');
    destinationHelp.textContent = 'Tip: select a suggestion for best accuracy.';
}

function showDestinationError(message) {
    destinationError.textContent = message;
    destinationError.classList.remove('hidden');
    destinationInput.classList.add('input-error');
}

destinationInput.addEventListener('input', () => {
    destinationPlaceIdInput.value = '';
    clearDestinationError();
    const query = destinationInput.value.trim();
    destinationLookup = {};
    destinationSuggestions.innerHTML = '';

    if (query.length < 2) {
        return;
    }

    clearTimeout(destinationFetchTimer);
    destinationFetchTimer = setTimeout(async () => {
        try {
            const response = await fetch(`/api/location/suggest?q=${encodeURIComponent(query)}`);
            if (!response.ok) {
                if (response.status === 503) {
                    destinationHelp.textContent = 'Suggestions unavailable right now. You can still type destination manually.';
                }
                return;
            }
            const data = await response.json();
            destinationSuggestions.innerHTML = '';
            (data.suggestions || []).forEach((item) => {
                destinationLookup[item.label] = item.place_id;
                const option = document.createElement('option');
                option.value = item.label;
                destinationSuggestions.appendChild(option);
            });
        } catch (_) {
            // Keep manual entry fallback when suggestions are unavailable.
        }
    }, 250);
});

destinationInput.addEventListener('change', () => {
    clearDestinationError();
    const selectedPlaceId = destinationLookup[destinationInput.value.trim()];
    destinationPlaceIdInput.value = selectedPlaceId || '';
});

document.getElementById('trip-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const destination = document.getElementById('destination').value;
    const duration_days = parseInt(document.getElementById('duration').value);
    const budget = document.getElementById('budget').value;
    const interestsStr = document.getElementById('interests').value;
    const constraints = document.getElementById('constraints').value;
    const destinationPlaceId = destinationPlaceIdInput.value || null;

    const interests = interestsStr.split(',').map(i => i.trim()).filter(i => i);

    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('span');
    const spinner = document.getElementById('loading-spinner');
    const resultContainer = document.getElementById('result-container');
    const statusRegion = document.getElementById('status-region');
    const errorRegion = document.getElementById('error-region');
    clearDestinationError();

    // UI Loading State
    submitBtn.disabled = true;
    submitBtn.setAttribute('aria-busy', 'true');
    btnText.textContent = 'Planning...';
    spinner.classList.remove('hidden');
    resultContainer.classList.add('hidden');
    errorRegion.textContent = '';
    statusRegion.textContent = 'Generating itinerary. Please wait.';

    try {
        const response = await fetch('/api/plan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                destination,
                destination_place_id: destinationPlaceId,
                duration_days,
                budget,
                interests,
                additional_constraints: constraints
            })
        });

        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.detail || 'Failed to generate plan');
        }

        const data = await response.json();
        renderItinerary(data);
        
        // Show result
        resultContainer.classList.remove('hidden');
        statusRegion.textContent = 'Itinerary loaded.';
        document.getElementById('result-destination').focus();
        resultContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });

    } catch (error) {
        errorRegion.textContent = `Error: ${error.message}`;
        if (error.message.toLowerCase().includes('invalid destination')) {
            showDestinationError(error.message);
        }
    } finally {
        // Reset UI State
        submitBtn.disabled = false;
        submitBtn.setAttribute('aria-busy', 'false');
        btnText.textContent = 'Generate Itinerary';
        spinner.classList.add('hidden');
    }
});

function renderItinerary(data) {
    document.getElementById('result-destination').textContent = data.destination;
    document.getElementById('result-summary').textContent = data.summary;

    const daysContainer = document.getElementById('itinerary-days');
    daysContainer.innerHTML = ''; // Clear previous

    if (!data.days || !Array.isArray(data.days)) {
        const errorText = document.createElement('p');
        errorText.textContent = 'Error formatting itinerary data.';
        daysContainer.appendChild(errorText);
        return;
    }

    data.days.forEach(day => {
        const card = document.createElement('div');
        card.className = 'day-card';
        card.setAttribute('role', 'listitem');

        const dayHeader = document.createElement('div');
        dayHeader.className = 'day-header';
        const dayTitle = document.createElement('div');
        dayTitle.className = 'day-title';
        dayTitle.textContent = `Day ${day.day_number || '?'}`;
        const dayTheme = document.createElement('div');
        dayTheme.className = 'day-theme';
        dayTheme.textContent = day.theme || '';
        dayHeader.append(dayTitle, dayTheme);

        const dayActivities = document.createElement('div');
        dayActivities.className = 'day-activities';

        if (day.activities && Array.isArray(day.activities)) {
            day.activities.forEach(act => {
                const activity = document.createElement('div');
                activity.className = 'activity';
                const timeNode = document.createElement('div');
                timeNode.className = 'activity-time';
                timeNode.textContent = act.time || 'Anytime';
                const details = document.createElement('div');
                details.className = 'activity-details';
                const desc = document.createElement('div');
                desc.className = 'activity-desc';
                desc.textContent = act.description || '';
                details.appendChild(desc);

                if (act.location) {
                    const loc = document.createElement('div');
                    loc.className = 'activity-loc';
                    const mapLink = document.createElement('a');
                    mapLink.href = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(act.location)}`;
                    mapLink.target = '_blank';
                    mapLink.rel = 'noopener noreferrer';
                    mapLink.textContent = act.location;
                    mapLink.setAttribute('aria-label', `Open ${act.location} in Google Maps`);
                    loc.append('Location: ', mapLink);
                    details.appendChild(loc);
                }
                activity.append(timeNode, details);
                dayActivities.appendChild(activity);
            });
        }
        card.append(dayHeader, dayActivities);
        daysContainer.appendChild(card);
    });
}
