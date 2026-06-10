let currentSport = 'football';
let mvpChartInstance = null;

document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    fetchTeams();
    fetchSeasons();
});

function initParticles() {
    if(window.particlesJS) {
        particlesJS('particles-js', {
            "particles": {
                "number": { "value": 40, "density": { "enable": true, "value_area": 800 } },
                "color": { "value": ["#3b82f6", "#8b5cf6"] },
                "shape": { "type": "circle" },
                "opacity": { "value": 0.3, "random": true },
                "size": { "value": 3, "random": true },
                "line_linked": { "enable": true, "distance": 150, "color": "#3b82f6", "opacity": 0.2, "width": 1 },
                "move": { "enable": true, "speed": 1, "direction": "none", "random": true, "straight": false, "out_mode": "out", "bounce": false }
            },
            "interactivity": {
                "detect_on": "canvas",
                "events": {
                    "onhover": { "enable": true, "mode": "grab" },
                    "onclick": { "enable": true, "mode": "push" },
                    "resize": true
                },
                "modes": {
                    "grab": { "distance": 140, "line_linked": { "opacity": 0.5 } },
                    "push": { "particles_nb": 3 }
                }
            },
            "retina_detect": true
        });
    }
}

function switchSport(sport, btnElement) {
    currentSport = sport;
    
    // Update active state in sidebar
    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
    btnElement.classList.add('active');
    
    // Update header
    const sportNames = {
        'football': 'Football Analytics',
        'basketball': 'Basketball Analytics',
        'f1': 'Formula 1 Analytics',
        'cricket': 'Cricket Analytics',
        'baseball': 'MLB Baseball Analytics'
    };
    document.getElementById('current-sport-title').textContent = sportNames[sport];
    
    // Update titles based on sport
    const mvpTitle = document.getElementById('mvp-title');
    const tableTitle = document.getElementById('table-title');
    
    if(sport === 'f1') {
        mvpTitle.textContent = "Drivers' Championship";
        tableTitle.textContent = "Constructors' Championship";
        document.getElementById('table-subtitle').textContent = "Simulated team standings";
        document.getElementById('mvp-subtitle').textContent = "Neural network projected top drivers";
        
        // Update table headers for F1
        const thead = document.querySelector('#season-table thead tr');
        thead.innerHTML = `
            <th>Rank</th>
            <th>Constructor</th>
            <th>Wins</th>
            <th>Podiums</th>
            <th>DNFs</th>
            <th>Points</th>
        `;
    } else if(sport === 'baseball') {
        mvpTitle.textContent = "Best Team of the Season";
        tableTitle.textContent = "MLB 2018 Season Standings";
        document.getElementById('table-subtitle').textContent = "Real 2018 win totals — Pythagorean Expectation model";
        document.getElementById('mvp-subtitle').textContent = "Top performing teams ranked by Pythagorean win % from 2018 data";
        document.querySelector('.mvp-section .secondary-btn').innerHTML = '<i class="fa-solid fa-trophy"></i> Show Best Teams';
        
        // Baseball-specific table headers (no draws in baseball)
        const thead = document.querySelector('#season-table thead tr');
        thead.innerHTML = `
            <th>Rank</th>
            <th>Team</th>
            <th>W</th>
            <th>L</th>
            <th>Run Diff</th>
            <th>Wins</th>
        `;
    } else {
        mvpTitle.textContent = "MVP Prediction";
        tableTitle.textContent = "Simulated Season";
        document.getElementById('table-subtitle').textContent = "Monte Carlo simulation of season outcomes";
        document.getElementById('mvp-subtitle').textContent = "Neural network projection based on historical data";
        document.querySelector('.mvp-section .secondary-btn').innerHTML = '<i class="fa-solid fa-ranking-star"></i> Run Player Analysis';
        
        // Default table headers
        const thead = document.querySelector('#season-table thead tr');
        thead.innerHTML = `
            <th>Rank</th>
            <th>Team</th>
            <th>W</th>
            <th>D</th>
            <th>L</th>
            <th>Pts/Wins</th>
        `;
    }
    
    // Reset views
    document.getElementById('match-results').classList.add('hidden');
    document.getElementById('mvp-results').classList.add('hidden');
    document.getElementById('table-results').classList.add('hidden');

    // Handle F1 specific layout
    if(sport === 'f1') {
        document.querySelector('.match-predict-section').classList.add('hidden');
    } else {
        document.querySelector('.match-predict-section').classList.remove('hidden');
        
        // Handle Draw probability bar visibility
        if(sport === 'basketball' || sport === 'cricket' || sport === 'baseball') {
            document.getElementById('draw-bar-container').classList.add('hidden');
        } else {
            document.getElementById('draw-bar-container').classList.remove('hidden');
        }
    }
    
    fetchTeams();
    fetchSeasons();
}

async function fetchSeasons() {
    try {
        const res = await fetch(`/api/seasons?sport=${currentSport}`);
        const data = await res.json();
        
        const mvpSel = document.getElementById('mvp-season-select');
        const tableSel = document.getElementById('table-season-select');

        // Remove old change listeners before re-adding
        mvpSel.onchange = null;
        tableSel.onchange = null;

        // Baseball only has historical data — seasons come from API (includes 2026 Predict)
        if(currentSport === 'baseball') {
            mvpSel.innerHTML = '';
            tableSel.innerHTML = '';
        } else {
            mvpSel.innerHTML = '<option value="predict">Predict Next</option>';
            tableSel.innerHTML = '<option value="predict">Predict Next</option>';
        }
        
        if (data.seasons && data.seasons.length > 0) {
            data.seasons.forEach(s => {
                const o1 = document.createElement('option'); o1.value = s; o1.textContent = s;
                const o2 = document.createElement('option'); o2.value = s; o2.textContent = s;
                mvpSel.appendChild(o1);
                tableSel.appendChild(o2);
            });
        }

        // For baseball: sync dropdowns and update titles on every change
        if(currentSport === 'baseball') {
            updateBaseballLabels(mvpSel.value);
            mvpSel.onchange = () => {
                tableSel.value = mvpSel.value;
                updateBaseballLabels(mvpSel.value);
            };
            tableSel.onchange = () => {
                mvpSel.value = tableSel.value;
                updateBaseballLabels(tableSel.value);
            };
        }
    } catch(err) {
        console.error(err);
    }
}

function updateBaseballLabels(season) {
    if(!season) return;
    const isPredict = (season === '2026 (Predict)' || season === 'predict');
    const yr = isPredict ? '2026' : season;

    // Section titles — kept short to avoid wrapping
    document.getElementById('mvp-title').textContent =
        isPredict ? `Best Teams — ${yr} Predicted` : `Best Teams — ${yr} Season`;
    document.getElementById('table-title').textContent =
        isPredict ? `MLB ${yr} Standings — Predicted` : `MLB ${yr} Season Standings`;

    // Subtitles
    document.getElementById('mvp-subtitle').textContent =
        isPredict
            ? `Projected ${yr} rankings via 3-yr weighted Pythagorean avg`
            : `Top teams ranked by Pythagorean win % · ${yr} season data`;
    document.getElementById('table-subtitle').textContent =
        isPredict
            ? `Projected ${yr} win totals · 3-yr Pythagorean weighted model`
            : `Real ${yr} win totals · Pythagorean Expectation model`;
}

async function fetchTeams() {
    if(currentSport === 'f1') return; // No matches in F1
    
    try {
        const res = await fetch(`/api/teams?sport=${currentSport}`);
        const data = await res.json();
        
        const homeSelect = document.getElementById('home-team-select');
        const awaySelect = document.getElementById('away-team-select');
        
        homeSelect.innerHTML = '';
        awaySelect.innerHTML = '';
        
        data.teams.forEach(team => {
            const opt1 = document.createElement('option');
            opt1.value = team; opt1.textContent = team;
            homeSelect.appendChild(opt1);
            
            const opt2 = document.createElement('option');
            opt2.value = team; opt2.textContent = team;
            awaySelect.appendChild(opt2);
        });
        
        if(awaySelect.options.length > 1) {
            awaySelect.selectedIndex = 1;
        }
    } catch (err) {
        console.error('Failed to load teams', err);
    }
}

async function predictMatch() {
    const home = document.getElementById('home-team-select').value;
    const away = document.getElementById('away-team-select').value;
    const btn = document.getElementById('predict-btn');
    
    if (home === away) {
        alert("Home and Away entities must be different!");
        return;
    }
    
    // Add loading state
    const originalContent = btn.innerHTML;
    btn.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i>';
    btn.style.pointerEvents = 'none';
    
    document.getElementById('match-results').classList.remove('hidden');
    
    document.getElementById('home-prob-fill').style.width = '0%';
    document.getElementById('draw-prob-fill').style.width = '0%';
    document.getElementById('away-prob-fill').style.width = '0%';
    
    try {
        const res = await fetch('/api/predict/match', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({home_team: home, away_team: away, sport: currentSport})
        });
        const data = await res.json();
        const p = data.prediction;
        const h2h = data.h2h;
        
        setTimeout(() => {
            document.getElementById('home-prob-fill').style.width = `${p.home_win_prob}%`;
            document.getElementById('home-prob-text').textContent = `${p.home_win_prob}%`;
            
            if(currentSport === 'football') {
                document.getElementById('draw-prob-fill').style.width = `${p.draw_prob}%`;
                document.getElementById('draw-prob-text').textContent = `${p.draw_prob}%`;
            }
            
            document.getElementById('away-prob-fill').style.width = `${p.away_win_prob}%`;
            document.getElementById('away-prob-text').textContent = `${p.away_win_prob}%`;
        }, 100);
        
        document.getElementById('h2h-total').textContent = h2h.total_matches;
        document.getElementById('h2h-home-name').textContent = home.substring(0,3).toUpperCase();
        document.getElementById('h2h-home').textContent = h2h.home_wins;
        document.getElementById('h2h-draw').textContent = h2h.draws;
        document.getElementById('h2h-away-name').textContent = away.substring(0,3).toUpperCase();
        document.getElementById('h2h-away').textContent = h2h.away_wins;
        
    } catch(err) {
        console.error(err);
    } finally {
        btn.innerHTML = originalContent;
        btn.style.pointerEvents = 'auto';
    }
}

async function predictMVP() {
    const listContainer = document.getElementById('mvp-results');
    const cardsContainer = document.getElementById('mvp-cards-container');
    const year = document.getElementById('mvp-season-select').value;
    
    listContainer.classList.remove('hidden');
    cardsContainer.innerHTML = '<div style="text-align:center; padding: 2rem; color: var(--text-muted);"><i class="fa-solid fa-circle-notch fa-spin fa-2x"></i><p style="margin-top:1rem;">Processing Neural Network...</p></div>';
    
    // Hide chart initially during load
    document.getElementById('mvpChart').style.display = 'none';
    
    try {
        const res = await fetch(`/api/predict/mvp?sport=${currentSport}&year=${year}`);
        const data = await res.json();
        
        cardsContainer.innerHTML = '';
        
        if(!data.mvp_candidates || data.mvp_candidates.length === 0) {
            cardsContainer.innerHTML = '<p>No data available for this criteria.</p>';
            if(mvpChartInstance) mvpChartInstance.destroy();
            return;
        }
        
        // Show chart
        document.getElementById('mvpChart').style.display = 'block';
        
        // Render Chart.js
        const labels = data.mvp_candidates.map(c => c.name.split(' ')[0]);
        let dataPoints = [];
        
        if(typeof data.mvp_candidates[0].probability === 'number') {
            dataPoints = data.mvp_candidates.map(c => c.probability);
        } else {
            // If WINNER/FINALIST string is passed
            dataPoints = data.mvp_candidates.map((c, i) => Math.max(10, 100 - (i*20)));
        }
        
        renderMVPChart(labels, dataPoints);
        
        // Render Cards
        data.mvp_candidates.forEach((mvp, i) => {
            const el = document.createElement('div');
            el.className = 'mvp-card mt-4';
            el.style.animationDelay = `${i * 0.1}s`;
            
            const isWinner = mvp.probability === 'WINNER' || (i === 0 && typeof mvp.probability === 'number');
            const probText = typeof mvp.probability === 'number' ? `${mvp.probability}%` : mvp.probability;
            
            el.innerHTML = `
                <div class="mvp-info">
                    <h4>${isWinner ? '<i class="fa-solid fa-crown" style="color: gold;"></i> ' : ''}${i+1}. ${mvp.name}</h4>
                    <p>${mvp.team} | ${mvp.stats}</p>
                </div>
                <div class="mvp-prob">${probText}</div>
            `;
            cardsContainer.appendChild(el);
        });
    } catch(err) {
        console.error(err);
        cardsContainer.innerHTML = '<p class="text-red">Error fetching data</p>';
    }
}

function renderMVPChart(labels, data) {
    const ctx = document.getElementById('mvpChart').getContext('2d');
    
    if(mvpChartInstance) {
        mvpChartInstance.destroy();
    }
    
    // Create gradient
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.8)');
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0.1)');
    
    mvpChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Probability Score',
                data: data,
                backgroundColor: gradient,
                borderColor: '#3b82f6',
                borderWidth: 1,
                borderRadius: 4,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleColor: '#fff',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1,
                    padding: 10,
                    displayColors: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255, 255, 255, 0.05)', drawBorder: false },
                    ticks: { color: '#94a3b8' }
                },
                x: {
                    grid: { display: false, drawBorder: false },
                    ticks: { color: '#94a3b8', font: { family: 'Inter', size: 11 } }
                }
            },
            animation: {
                duration: 1500,
                easing: 'easeOutQuart'
            }
        }
    });
}

async function predictTable() {
    const container = document.getElementById('table-results');
    const tbody = document.querySelector('#season-table tbody');
    const year = document.getElementById('table-season-select').value;
    
    container.classList.remove('hidden');
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding:2rem;"><i class="fa-solid fa-circle-notch fa-spin"></i> Simulating 10,000 iterations...</td></tr>`;
    
    try {
        const res = await fetch(`/api/predict/table?sport=${currentSport}&year=${year}`);
        const data = await res.json();
        
        tbody.innerHTML = '';
        
        if(!data.table || data.table.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6">Table simulation not available for this criteria.</td></tr>';
            return;
        }
        
        data.table.forEach((row, i) => {
            const tr = document.createElement('tr');
            // Adding a slight delay to each row entry
            tr.style.opacity = '0';
            tr.style.animation = `fadeIn 0.5s ease forwards ${i * 0.05}s`;
            
            let rankIcon = row.rank;
            if(row.rank === 1) rankIcon = '<i class="fa-solid fa-trophy" style="color: gold;"></i>';
            else if(row.rank === 2) rankIcon = '<i class="fa-solid fa-medal" style="color: silver;"></i>';
            else if(row.rank === 3) rankIcon = '<i class="fa-solid fa-medal" style="color: #cd7f32;"></i>';
            
            tr.innerHTML = `
                <td>${rankIcon}</td>
                <td style="font-weight: 600;">${row.team}</td>
                <td>${row.won}</td>
                <td>${row.drawn}</td>
                <td>${row.lost}</td>
                <td style="font-weight: 800; color: var(--primary-glow);">${row.points}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch(err) {
        console.error(err);
        tbody.innerHTML = `<tr><td colspan="6" class="text-red">Simulation error</td></tr>`;
    }
}
