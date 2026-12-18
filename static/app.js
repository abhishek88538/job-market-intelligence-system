document.addEventListener('DOMContentLoaded', () => {
    // Header & KPI elements
    const modelBadgeText = document.getElementById('model-badge-text');
    const kpiPostings = document.getElementById('kpi-postings');
    const kpiAvgSalary = document.getElementById('kpi-avg-salary');
    const kpiTopSkill = document.getElementById('kpi-top-skill');
    const kpiMaxSalary = document.getElementById('kpi-max-salary');

    // Mode tabs
    const modeTabs = document.querySelectorAll('.mode-tab');
    const tabPanels = document.querySelectorAll('.tab-panel');

    // Salary Predictor elements
    const roleSelect = document.getElementById('role-select');
    const expSelect = document.getElementById('exp-select');
    const locSelect = document.getElementById('loc-select');
    const skillsSelector = document.getElementById('skills-selector');
    const selectedSkillCount = document.getElementById('selected-skill-count');
    const clearSkillsBtn = document.getElementById('clear-skills-btn');
    const predictBtn = document.getElementById('predict-btn');
    const salaryPresets = document.querySelectorAll('.salary-preset');

    const salaryPlaceholder = document.getElementById('salary-placeholder');
    const salaryActiveResult = document.getElementById('salary-active-result');
    const salaryEmojiBadge = document.getElementById('salary-emoji-badge');
    const salaryTierTag = document.getElementById('salary-tier-tag');
    const predictedSalaryVal = document.getElementById('predicted-salary-val');
    const salaryTierDesc = document.getElementById('salary-tier-desc');
    const salaryRangeVal = document.getElementById('salary-range-val');
    const roleAvgVal = document.getElementById('role-avg-val');
    const roleDeltaVal = document.getElementById('role-delta-val');
    const modelR2Val = document.getElementById('model-r2-val');
    const modelR2Bar = document.getElementById('model-r2-bar');
    const expBreakdownList = document.getElementById('exp-breakdown-list');

    // Resume Analyzer elements
    const resumeRoleSelect = document.getElementById('resume-role-select');
    const resumeInput = document.getElementById('resume-input');
    const charCount = document.getElementById('char-count');
    const clearResumeBtn = document.getElementById('clear-resume-btn');
    const analyzeResumeBtn = document.getElementById('analyze-resume-btn');
    const resumePresets = document.querySelectorAll('.resume-preset');

    const resumePlaceholder = document.getElementById('resume-placeholder');
    const resumeActiveResult = document.getElementById('resume-active-result');
    const resumeEmojiBadge = document.getElementById('resume-emoji-badge');
    const resumeTierTag = document.getElementById('resume-tier-tag');
    const resumeScoreHeading = document.getElementById('resume-score-heading');
    const resumeTierDesc = document.getElementById('resume-tier-desc');
    const resumeScoreVal = document.getElementById('resume-score-val');
    const resumeScoreBar = document.getElementById('resume-score-bar');
    const matchedSkillsCloud = document.getElementById('matched-skills-cloud');
    const missingSkillsCloud = document.getElementById('missing-skills-cloud');
    const resumeBreakdownList = document.getElementById('resume-breakdown-list');

    // Market Intelligence elements
    const marketSkillsList = document.getElementById('market-skills-list');
    const marketRolesList = document.getElementById('market-roles-list');
    const marketLocationsList = document.getElementById('market-locations-list');

    // History elements
    const historyTbody = document.getElementById('history-tbody');
    const clearHistoryBtn = document.getElementById('clear-history-btn');

    let selectedSkills = new Set(['python', 'sql']);
    let historyLog = [];

    // Tab switching
    modeTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const targetId = tab.getAttribute('data-tab');
            modeTabs.forEach(t => t.classList.remove('active'));
            tabPanels.forEach(p => p.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(targetId).classList.add('active');
        });
    });

    // Load initial market stats & populate controls
    async function initializeDashboard() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();

            const r2 = stats.metrics && stats.metrics.r2_score !== undefined
                ? stats.metrics.r2_score.toFixed(2)
                : '--';
            const totalPostings = (stats.total_postings || 0).toLocaleString();

            modelBadgeText.innerHTML = `Model R²: <strong>${r2}</strong> &bull; <strong>${totalPostings}</strong> Postings`;
            kpiPostings.textContent = totalPostings;
            kpiAvgSalary.textContent = stats.avg_salary_formatted || '₹0';
            kpiTopSkill.textContent = toTitleCase(stats.top_skill || 'python');
            kpiMaxSalary.textContent = stats.max_salary_formatted || '₹0';

            populateSelect(roleSelect, stats.roles || []);
            populateSelect(resumeRoleSelect, stats.roles || []);
            populateSelect(expSelect, stats.experience_levels || []);
            populateSelect(locSelect, stats.locations || []);

            renderSkillPills(stats.top_skills || []);
            renderMarketIntelligence(stats);
        } catch (err) {
            console.error('Failed to load market stats:', err);
        }
    }

    function populateSelect(selectEl, options) {
        selectEl.innerHTML = '';
        options.forEach(opt => {
            const optionEl = document.createElement('option');
            optionEl.value = opt;
            optionEl.textContent = opt;
            selectEl.appendChild(optionEl);
        });
    }

    function renderSkillPills(topSkills) {
        skillsSelector.innerHTML = '';
        const validDefaults = new Set([...selectedSkills].filter(s => topSkills.includes(s)));
        if (validDefaults.size === 0 && topSkills.length > 0) {
            topSkills.slice(0, 2).forEach(s => validDefaults.add(s));
        }
        selectedSkills = validDefaults;

        topSkills.forEach(skill => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = `skill-pill ${selectedSkills.has(skill) ? 'selected' : ''}`;
            btn.textContent = skill;
            btn.dataset.skill = skill;

            btn.addEventListener('click', () => {
                if (selectedSkills.has(skill)) {
                    selectedSkills.delete(skill);
                    btn.classList.remove('selected');
                } else {
                    selectedSkills.add(skill);
                    btn.classList.add('selected');
                }
                updateSkillCount();
            });

            skillsSelector.appendChild(btn);
        });
        updateSkillCount();
    }

    function updateSkillCount() {
        selectedSkillCount.textContent = String(selectedSkills.size);
    }

    function syncSkillPillsUI() {
        document.querySelectorAll('.skill-pill').forEach(pill => {
            const skill = pill.dataset.skill;
            pill.classList.toggle('selected', selectedSkills.has(skill));
        });
        updateSkillCount();
    }

    clearSkillsBtn.addEventListener('click', () => {
        selectedSkills.clear();
        syncSkillPillsUI();
    });

    // Quick Salary Presets
    salaryPresets.forEach(chip => {
        chip.addEventListener('click', () => {
            const role = chip.getAttribute('data-role');
            const exp = chip.getAttribute('data-exp');
            const loc = chip.getAttribute('data-loc');
            const skillsAttr = chip.getAttribute('data-skills') || '';

            roleSelect.value = role;
            expSelect.value = exp;
            locSelect.value = loc;
            selectedSkills = new Set(skillsAttr.split(',').map(s => s.trim()).filter(Boolean));
            syncSkillPillsUI();
            predictSalary();
        });
    });

    // Predict Salary Handler
    predictBtn.addEventListener('click', predictSalary);

    async function predictSalary() {
        setButtonLoading(predictBtn, true, 'Predicting...', 'Predict Annual Salary');
        try {
            const payload = {
                job_title: roleSelect.value,
                experience_level: expSelect.value,
                location: locSelect.value,
                skills: Array.from(selectedSkills)
            };

            const response = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();
            if (!response.ok || data.error) {
                alert(data.error || 'Failed to predict salary.');
                return;
            }

            renderSalaryResult(data);
            addToHistory({
                type: 'Salary ML',
                badgeColor: data.meta?.color || '#8b5cf6',
                summary: `${data.experience_level} ${data.job_title} (${data.location})`,
                result: data.formatted_salary,
                metric: `${data.delta_vs_role_pct >= 0 ? '+' : ''}${data.delta_vs_role_pct}% vs role avg`
            });
        } catch (err) {
            console.error('Prediction error:', err);
            alert('Could not connect to the backend server.');
        } finally {
            setButtonLoading(predictBtn, false, 'Predicting...', 'Predict Annual Salary');
        }
    }

    function renderSalaryResult(data) {
        salaryPlaceholder.classList.add('hidden');
        salaryActiveResult.classList.remove('hidden');

        const meta = data.meta || {};
        const color = meta.color || '#8b5cf6';

        salaryEmojiBadge.textContent = meta.emoji || '💼';
        salaryEmojiBadge.style.borderColor = color;
        salaryEmojiBadge.style.boxShadow = `0 0 25px ${color}40`;

        salaryTierTag.textContent = meta.label || 'Market Estimate';
        salaryTierTag.style.backgroundColor = `${color}25`;
        salaryTierTag.style.color = color;

        predictedSalaryVal.textContent = `${data.formatted_salary} / yr`;
        predictedSalaryVal.style.color = color;
        salaryTierDesc.textContent = meta.description || 'Estimated annual compensation in INR (₹).';

        salaryRangeVal.textContent = `${data.salary_range_low} – ${data.salary_range_high}`;
        roleAvgVal.textContent = data.role_avg_salary;
        const deltaSign = data.delta_vs_role_pct >= 0 ? '+' : '';
        roleDeltaVal.textContent = `${deltaSign}${data.delta_vs_role_pct}%`;
        roleDeltaVal.style.color = data.delta_vs_role_pct >= 0 ? '#34d399' : '#fbbf24';

        const r2Pct = data.model_r2_pct || 0;
        modelR2Val.textContent = `${r2Pct.toFixed(1)}%`;
        modelR2Bar.style.width = `${Math.min(100, r2Pct)}%`;
        modelR2Bar.style.background = `linear-gradient(90deg, ${color}, #06b6d4)`;

        // Render experience progression breakdown
        expBreakdownList.innerHTML = '';
        (data.experience_breakdown || []).forEach(item => {
            const barColor = item.is_selected ? color : '#6366f1';
            const div = document.createElement('div');
            div.className = 'breakdown-item';
            div.innerHTML = `
                <div class="breakdown-item-header">
                    <span class="breakdown-item-label">
                        <strong>${escapeHtml(item.experience_level)}</strong>
                        ${item.is_selected ? '<span class="badge-tag" style="margin:0;">Selected</span>' : ''}
                    </span>
                    <span style="color: ${barColor}; font-weight: 600;">${escapeHtml(item.formatted_salary)}</span>
                </div>
                <div class="breakdown-bar-track">
                    <div class="breakdown-bar-fill" style="width: ${item.bar_percentage}%; background-color: ${barColor};"></div>
                </div>
            `;
            expBreakdownList.appendChild(div);
        });
    }

    // Resume Analyzer Handlers
    resumeInput.addEventListener('input', () => {
        charCount.textContent = `${resumeInput.value.length} / 3000 characters`;
    });

    clearResumeBtn.addEventListener('click', () => {
        resumeInput.value = '';
        charCount.textContent = '0 / 3000 characters';
        resumeInput.focus();
    });

    resumePresets.forEach(chip => {
        chip.addEventListener('click', () => {
            const role = chip.getAttribute('data-role');
            const text = chip.getAttribute('data-text');
            resumeRoleSelect.value = role;
            resumeInput.value = text;
            charCount.textContent = `${text.length} / 3000 characters`;
            analyzeResume();
        });
    });

    analyzeResumeBtn.addEventListener('click', analyzeResume);

    async function analyzeResume() {
        const text = resumeInput.value.trim();
        if (!text) {
            alert('Please paste resume or skill summary text first!');
            resumeInput.focus();
            return;
        }

        setButtonLoading(analyzeResumeBtn, true, 'Analyzing...', 'Analyze Skill Match');
        try {
            const response = await fetch('/api/analyze-resume', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: text,
                    target_role: resumeRoleSelect.value
                })
            });

            const data = await response.json();
            if (!response.ok || data.error) {
                alert(data.error || 'Failed to analyze resume.');
                return;
            }

            renderResumeResult(data);
            addToHistory({
                type: 'Skill Match',
                badgeColor: data.meta?.color || '#06b6d4',
                summary: `${data.target_role}: ${text}`,
                result: `${data.alignment_score}% Fit`,
                metric: `${data.matched_skills.length} matched / ${data.missing_skills.length} gaps`
            });
        } catch (err) {
            console.error('Resume analysis error:', err);
            alert('Could not connect to the backend server.');
        } finally {
            setButtonLoading(analyzeResumeBtn, false, 'Analyzing...', 'Analyze Skill Match');
        }
    }

    function renderResumeResult(data) {
        resumePlaceholder.classList.add('hidden');
        resumeActiveResult.classList.remove('hidden');

        const meta = data.meta || {};
        const color = meta.color || '#06b6d4';

        resumeEmojiBadge.textContent = meta.emoji || '🎯';
        resumeEmojiBadge.style.borderColor = color;
        resumeEmojiBadge.style.boxShadow = `0 0 25px ${color}40`;

        resumeTierTag.textContent = meta.label || 'Skill Alignment';
        resumeTierTag.style.backgroundColor = `${color}25`;
        resumeTierTag.style.color = color;

        resumeScoreHeading.textContent = `${data.alignment_score.toFixed(1)}% Alignment`;
        resumeScoreHeading.style.color = color;
        resumeTierDesc.textContent = meta.description || '';

        resumeScoreVal.textContent = `${data.alignment_score.toFixed(1)}%`;
        resumeScoreBar.style.width = `${Math.min(100, data.alignment_score)}%`;
        resumeScoreBar.style.background = `linear-gradient(90deg, ${color}, #10b981)`;

        // Render matched / detected skills
        matchedSkillsCloud.innerHTML = '';
        const matchedOrDetected = data.detected_skills.length > 0 ? data.detected_skills : data.matched_skills;
        if (matchedOrDetected.length === 0) {
            matchedSkillsCloud.innerHTML = '<span class="hint">No taxonomy skills detected.</span>';
        } else {
            matchedOrDetected.forEach(skill => {
                const span = document.createElement('span');
                span.className = 'tag-badge matched';
                span.textContent = skill;
                matchedSkillsCloud.appendChild(span);
            });
        }

        // Render missing skills
        missingSkillsCloud.innerHTML = '';
        if (data.missing_skills.length === 0) {
            missingSkillsCloud.innerHTML = '<span class="tag-badge matched">No critical gaps!</span>';
        } else {
            data.missing_skills.forEach(skill => {
                const span = document.createElement('span');
                span.className = 'tag-badge missing';
                span.textContent = skill;
                missingSkillsCloud.appendChild(span);
            });
        }

        // Render benchmark demand bars
        resumeBreakdownList.innerHTML = '';
        (data.benchmark_breakdown || []).forEach(item => {
            const barColor = item.matched ? '#10b981' : '#f59e0b';
            const statusIcon = item.matched ? '✅' : '⚠️';
            const div = document.createElement('div');
            div.className = 'breakdown-item';
            div.innerHTML = `
                <div class="breakdown-item-header">
                    <span class="breakdown-item-label">
                        <span>${statusIcon}</span>
                        <strong>${escapeHtml(item.skill)}</strong>
                        <span class="hint">(${escapeHtml(item.category)})</span>
                    </span>
                    <span style="color: ${barColor}; font-weight: 600;">${item.demand_pct.toFixed(1)}% of postings</span>
                </div>
                <div class="breakdown-bar-track">
                    <div class="breakdown-bar-fill" style="width: ${Math.min(100, item.demand_pct)}%; background-color: ${barColor};"></div>
                </div>
            `;
            resumeBreakdownList.appendChild(div);
        });
    }

    // Render Market & NLP Intelligence Tab
    function renderMarketIntelligence(stats) {
        const skills = stats.top_skill_frequencies || [];
        const maxSkillFreq = skills.length > 0 ? skills[0].frequency : 1;
        marketSkillsList.innerHTML = '';
        skills.forEach(item => {
            const pct = (item.frequency / maxSkillFreq) * 100;
            const div = document.createElement('div');
            div.className = 'breakdown-item';
            div.innerHTML = `
                <div class="breakdown-item-header">
                    <span class="breakdown-item-label">
                        <strong>${escapeHtml(item.skill)}</strong>
                        <span class="hint">${escapeHtml(item.category)}</span>
                    </span>
                    <span style="color: #06b6d4; font-weight: 600;">${item.frequency.toLocaleString()} (${item.percentage}%) &bull; Avg ${escapeHtml(item.formatted_salary)}</span>
                </div>
                <div class="breakdown-bar-track">
                    <div class="breakdown-bar-fill" style="width: ${pct.toFixed(1)}%; background: linear-gradient(90deg, #8b5cf6, #06b6d4);"></div>
                </div>
            `;
            marketSkillsList.appendChild(div);
        });

        const roles = stats.role_avg_salaries || [];
        const maxRoleSal = roles.length > 0 ? roles[0].avg_salary : 1;
        marketRolesList.innerHTML = '';
        roles.forEach(item => {
            const pct = (item.avg_salary / maxRoleSal) * 100;
            const div = document.createElement('div');
            div.className = 'breakdown-item';
            div.innerHTML = `
                <div class="breakdown-item-header">
                    <span class="breakdown-item-label">
                        <strong>${escapeHtml(item.role)}</strong>
                        <span class="hint">(${item.count} postings)</span>
                    </span>
                    <span style="color: #10b981; font-weight: 600;">${escapeHtml(item.formatted_salary)}</span>
                </div>
                <div class="breakdown-bar-track">
                    <div class="breakdown-bar-fill" style="width: ${pct.toFixed(1)}%; background: linear-gradient(90deg, #10b981, #06b6d4);"></div>
                </div>
            `;
            marketRolesList.appendChild(div);
        });

        const locs = stats.location_counts || [];
        const maxLocCount = locs.length > 0 ? locs[0].count : 1;
        marketLocationsList.innerHTML = '';
        locs.forEach(item => {
            const pct = (item.count / maxLocCount) * 100;
            const div = document.createElement('div');
            div.className = 'breakdown-item';
            div.innerHTML = `
                <div class="breakdown-item-header">
                    <span class="breakdown-item-label">
                        <strong>${escapeHtml(item.location)}</strong>
                    </span>
                    <span style="color: #ec4899; font-weight: 600;">${item.count} jobs &bull; Avg ${escapeHtml(item.formatted_salary)}</span>
                </div>
                <div class="breakdown-bar-track">
                    <div class="breakdown-bar-fill" style="width: ${pct.toFixed(1)}%; background: linear-gradient(90deg, #ec4899, #8b5cf6);"></div>
                </div>
            `;
            marketLocationsList.appendChild(div);
        });
    }

    // History Log
    function addToHistory(entry) {
        const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        historyLog.unshift({ ...entry, time: timestamp });
        renderHistoryTable();
    }

    function renderHistoryTable() {
        if (historyLog.length === 0) {
            historyTbody.innerHTML = `
                <tr class="empty-row">
                    <td colspan="5">No predictions yet. Try predicting a salary or analyzing a resume above!</td>
                </tr>
            `;
            return;
        }

        historyTbody.innerHTML = '';
        historyLog.slice(0, 10).forEach(item => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>
                    <span class="badge-pill" style="background: ${item.badgeColor}20; color: ${item.badgeColor}; border: 1px solid ${item.badgeColor}40;">
                        ${escapeHtml(item.type)}
                    </span>
                </td>
                <td class="snippet-cell" title="${escapeHtml(item.summary)}">${escapeHtml(item.summary)}</td>
                <td><strong>${escapeHtml(item.result)}</strong></td>
                <td style="color: var(--text-secondary);">${escapeHtml(item.metric)}</td>
                <td style="color: var(--text-muted);">${escapeHtml(item.time)}</td>
            `;
            historyTbody.appendChild(tr);
        });
    }

    clearHistoryBtn.addEventListener('click', () => {
        historyLog = [];
        renderHistoryTable();
    });

    function setButtonLoading(button, isLoading, loadingText, defaultText) {
        button.disabled = isLoading;
        button.querySelector('.btn-text-content').textContent = isLoading ? loadingText : defaultText;
    }

    function toTitleCase(str) {
        const upperMap = {
            'ai/ml': 'AI / ML',
            'sql': 'SQL',
            'nlp': 'NLP',
            'aws': 'AWS',
            'gcp': 'GCP',
            'ci/cd': 'CI/CD',
            'rag': 'RAG'
        };
        const lower = String(str).toLowerCase().trim();
        if (upperMap[lower]) return upperMap[lower];
        return String(str).replace(/\b\w/g, c => c.toUpperCase());
    }

    function escapeHtml(str) {
        return String(str)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    initializeDashboard();
});

