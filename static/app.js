document.addEventListener('DOMContentLoaded', () => {
    // Initialize Particles.js
    particlesJS("particles-js", {
        "particles": {
            "number": { "value": 80, "density": { "enable": true, "value_area": 800 } },
            "color": { "value": "#b388ff" },
            "shape": { "type": "circle" },
            "opacity": { "value": 0.5, "random": true },
            "size": { "value": 3, "random": true },
            "line_linked": { "enable": true, "distance": 150, "color": "#7c4dff", "opacity": 0.4, "width": 1 },
            "move": { "enable": true, "speed": 2, "direction": "none", "random": true, "out_mode": "out" }
        },
        "interactivity": {
            "detect_on": "canvas",
            "events": {
                "onhover": { "enable": true, "mode": "grab" },
                "onclick": { "enable": true, "mode": "push" },
                "resize": true
            },
            "modes": {
                "grab": { "distance": 140, "line_linked": { "opacity": 1 } },
                "push": { "particles_nb": 4 }
            }
        },
        "retina_detect": true
    });

    const rankBtn = document.getElementById('rank-btn');
    const btnText = rankBtn.querySelector('.btn-text');
    const loader = document.getElementById('loader');
    const downloadBtn = document.getElementById('download-btn');
    const statusMessage = document.getElementById('status-message');
    const resultsContainer = document.getElementById('results-container');
    const resultsBody = document.getElementById('results-body');

    rankBtn.addEventListener('click', async () => {
        // UI State: Loading
        rankBtn.disabled = true;
        btnText.textContent = 'Ranking Candidates...';
        loader.style.display = 'flex';
        downloadBtn.style.display = 'none';
        statusMessage.classList.add('hidden');
        resultsContainer.classList.add('hidden');
        resultsBody.innerHTML = '';

        try {
            const response = await fetch('/api/rank', {
                method: 'POST'
            });
            
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to rank candidates.');
            }

            // Success
            statusMessage.textContent = data.message;
            statusMessage.className = 'status-message success';
            downloadBtn.style.display = 'flex';
            
            // Populate Table
            data.results.forEach(candidate => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>#${candidate.rank}</strong></td>
                    <td>${candidate.candidate_id}</td>
                    <td>${parseFloat(candidate.score).toFixed(4)}</td>
                    <td>${candidate.reasoning}</td>
                `;
                resultsBody.appendChild(tr);
            });

            resultsContainer.classList.remove('hidden');

        } catch (error) {
            // Error
            statusMessage.textContent = error.message;
            statusMessage.className = 'status-message error';
        } finally {
            // Reset Button State
            rankBtn.disabled = false;
            btnText.textContent = 'Rank Candidates';
            loader.style.display = 'none';
        }
    });
});
