document.getElementById('trip-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const destination = document.getElementById('destination').value;
    const duration_days = parseInt(document.getElementById('duration').value);
    const budget = document.getElementById('budget').value;
    const interestsStr = document.getElementById('interests').value;
    const constraints = document.getElementById('constraints').value;

    const interests = interestsStr.split(',').map(i => i.trim()).filter(i => i);

    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('span');
    const spinner = document.getElementById('loading-spinner');
    const resultContainer = document.getElementById('result-container');

    // UI Loading State
    submitBtn.disabled = true;
    btnText.textContent = 'Planning...';
    spinner.classList.remove('hidden');
    resultContainer.classList.add('hidden');

    try {
        const response = await fetch('/api/plan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                destination,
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
        resultContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });

    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        // Reset UI State
        submitBtn.disabled = false;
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
        daysContainer.innerHTML = '<p>Error formatting itinerary data.</p>';
        return;
    }

    data.days.forEach(day => {
        const card = document.createElement('div');
        card.className = 'day-card';

        let activitiesHtml = '';
        if (day.activities && Array.isArray(day.activities)) {
            day.activities.forEach(act => {
                activitiesHtml += `
                    <div class="activity">
                        <div class="activity-time">${act.time || 'Anytime'}</div>
                        <div class="activity-details">
                            <div class="activity-desc">${act.description || ''}</div>
                            ${act.location ? `<div class="activity-loc">
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>
                                ${act.location}
                            </div>` : ''}
                        </div>
                    </div>
                `;
            });
        }

        card.innerHTML = `
            <div class="day-header">
                <div class="day-title">Day ${day.day_number || '?'}</div>
                <div class="day-theme">${day.theme || ''}</div>
            </div>
            <div class="day-activities">
                ${activitiesHtml}
            </div>
        `;
        daysContainer.appendChild(card);
    });
}
