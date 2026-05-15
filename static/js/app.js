// Toggle between pages
function showPage(pageId) {
    document.querySelectorAll('.page').forEach(p => p.style.display = 'none');
    document.getElementById(pageId).style.display = 'block';
}

// Global Chart variables to allow for .destroy() when updating
let currentPUChart;
let currentLGAChart;

// PAGE 1: Load PU Chart
async function loadPUs() {
    const res = await fetch('/pus');
    const data = await res.json();
    const select = document.getElementById('puInput');
    select.innerHTML = '<option value="">-- Select Polling Unit --</option>';
    data.forEach(pu => {
        select.innerHTML += `<option value="${pu.polling_unit_name}">${pu.polling_unit_name}</option>`;
    });
}

// PAGE 1: Load PU Chart
async function loadPUChart() {
    // FIX: Match your variable definitions
    const puName = document.getElementById('puInput').value;
    if (!puName) return;

    // Hit your dedicated charting endpoint rather than raw /data/
    const res = await fetch(`/api/pu-results?pu_name=${encodeURIComponent(puName)}`);
    const data = await res.json(); // Returns { labels: [...], scores: [...] }

    const ctx = document.getElementById('puChart').getContext('2d');
    if (currentPUChart) currentPUChart.destroy();

    currentPUChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [{ 
                label: 'Votes Cast', 
                data: data.scores,
                backgroundColor: 'rgba(46, 204, 113, 0.7)',
                borderColor: 'rgba(46, 204, 113, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: { y: { beginAtZero: true } }
        }
    });
}

// PAGE 2: Load LGA Chart (Plots totals for each Polling Unit)
// PAGE 2: Load LGA Chart (Simplified Two-Variable Logic)
// PAGE 2: Load LGA Chart (Simplified to use your two clean variables)
// PAGE 2: Load LGA Chart (Simplified two-variable approach)
async function loadLGAChart() {
    const lgaName = document.getElementById('lgaSelect').value;
    if (!lgaName) return; // Do nothing if placeholder is selected

    try {
        // Fetch the simple two-variable data from your backend
        const res = await fetch(`/api/lga-results?lga_name=${encodeURIComponent(lgaName)}`);
        const data = await res.json(); // Array of {"name": "...", "total_score": ...}

        if (!data || data.length === 0) {
            alert(`No polling unit data found for ${lgaName}`);
            return;
        }

        // Map your two clean variables straight to the chart axes
        const labels = data.labels;
        const totalVotes = data.scores;

        const ctx = document.getElementById('lgaChart').getContext('2d');
        if (currentLGAChart) currentLGAChart.destroy();

        currentLGAChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels, // Polling Unit Names on X-axis
                datasets: [{ 
                    label: 'Total Polling Unit Turnout', 
                    data: totalVotes, // Accumulated scores on Y-axis
                    backgroundColor: 'rgba(52, 152, 219, 0.7)',
                    borderColor: 'rgba(52, 152, 219, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });

    } catch (error) {
        console.error("Error building LGA chart:", error);
    }
}

// Load LGAs for page 2
async function loadLGAs() {
    const res = await fetch('/lga');
    const data = await res.json();
    const select = document.getElementById('lgaSelect');
    select.innerHTML = '<option value="">-- Select LGA --</option>';
    data.forEach(lga => {
        select.innerHTML += `<option value="${lga.lga_name}">${lga.lga_name}</option>`;
    });
}

// Load Wards based on selected LGA
async function loadWards() {
    // const lga = document.getElementById('lgaSelectEntry').value;
    // if (!lga) return;
    const res = await fetch(`/wards`);
    const data = await res.json();
    const select = document.getElementById('wardSelect');
    select.innerHTML = '<option value="">-- Select Ward --</option>';
    data.forEach(ward => {
        select.innerHTML += `<option value="${ward.ward_name}">${ward.ward_name}</option>`;
    });
}
// Load LGAs for entry form
async function loadLGAsEntry() {
    const res = await fetch('/lga');
    const data = await res.json();
    const select = document.getElementById('lgaSelectEntry');
    select.innerHTML = '<option value="">-- Select LGA --</option>';
    data.forEach(lga => {
        select.innerHTML += `<option value="${lga.lga_id}">${lga.lga_name}</option>`;
    });
}



// Load Parties for entry form
async function loadParties() {
    const res = await fetch('/parties');
    const data = await res.json();
    const div = document.getElementById('partyInputs');
    div.innerHTML = '';
    data.forEach(party => {
        div.innerHTML += `<label>${party.party_abbreviation}: <input type="number" id="score_${party.party_abbreviation}" value="0" min="0"></label><br>`;
    });
}

// PAGE 3: Handle Form Submission
document.getElementById('puForm').onsubmit = async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    
    // Collect party scores dynamically
    const partyScores = {};
    document.querySelectorAll('#partyInputs input').forEach(input => {
        const party = input.id.replace('score_', '');
        partyScores[party] = parseInt(input.value) || 0;
    });

    // Construct the JSON structure for the Pydantic model
    const payload = {
        pu_name: formData.get('pu_name'),
        pu_number: formData.get('pu_number'),
        ward_id: parseInt(formData.get('ward_id')),
        lga_id: parseInt(formData.get('lga_id')),
        pu_id: formData.get('pu_number'),  // assuming pu_id is pu_number
        entered_by: "Web_User",
        party_scores: partyScores
    };

    const res = await fetch('/submit-polling-unit', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
    });

    if (res.ok) alert("Results Uploaded Successfully!");
};

// Initialize dropdowns on page load
window.onload = () => {
    loadLGAs();
    loadLGAsEntry();
    loadParties();
    loadPUs();
    loadWards();
};