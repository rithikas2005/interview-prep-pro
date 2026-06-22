// Chart helper variables and initialization
let progressCompletionChart = null;
let strengthsWeaknessesChart = null;

function getThemeColors() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
        text: isDark ? '#9ca3af' : '#475569',
        grid: isDark ? '#1f2937' : '#e2e8f0',
        accent: isDark ? '#6366f1' : '#4f46e5',
        accentLight: isDark ? 'rgba(99, 102, 241, 0.2)' : 'rgba(79, 70, 229, 0.2)',
        success: '#10b981',
        warning: '#f59e0b',
        danger: '#ef4444',
        info: '#06b6d4',
        gray: isDark ? '#374151' : '#cbd5e1'
    };
}

window.initAnalyticsCharts = function(dailyStudyData, weeklyStudyData, taskStats, topicsData, studyHoursPct, completionPct, notesPct, examPct) {
    const colors = getThemeColors();
    
    // Calculate combined Study & Task Completion
    const studyAndCompletion = Math.round(((studyHoursPct || 0) + (completionPct || 0)) / 2);
    const finalNotesPct = notesPct || 0;
    const finalExamPct = examPct || 0;
    
    // 1. Overall Preparation Breakdown (3-portion Pie Chart)
    const ctxProgress = document.getElementById('progressCompletionChart');
    if (ctxProgress) {
        progressCompletionChart = new Chart(ctxProgress, {
            type: 'pie',
            data: {
                labels: ['Study & Task Completion', 'Notes Prepared', 'Exam Performance'],
                datasets: [
                    {
                        data: [studyAndCompletion, finalNotesPct, finalExamPct],
                        backgroundColor: [colors.accent, colors.success, colors.warning],
                        borderWidth: 0
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: colors.text }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const val = context.raw || 0;
                                return `${label}: ${val}%`;
                            }
                        }
                    }
                }
            }
        });
    }

    // 2. Category Strengths & Weaknesses (Pie Chart)
    const ctxStrengths = document.getElementById('strengthsWeaknessesChart');
    if (ctxStrengths) {
        strengthsWeaknessesChart = new Chart(ctxStrengths, {
            type: 'pie',
            data: {
                labels: topicsData.map(t => t.name),
                datasets: [{
                    data: topicsData.map(t => t.readiness),
                    backgroundColor: [colors.accent, colors.info, colors.success, colors.warning],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: colors.text }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const val = context.raw || 0;
                                return `${label}: ${val}%`;
                            }
                        }
                    }
                }
            }
        });
    }
    
    // Listen for theme change events to update colors
    window.addEventListener('themechanged', (e) => {
        const newColors = getThemeColors();
        
        const chartsToUpdate = [progressCompletionChart, strengthsWeaknessesChart];
        
        chartsToUpdate.forEach(chart => {
            if (!chart) return;
            
            // Update legend text
            if (chart.options.plugins && chart.options.plugins.legend && chart.options.plugins.legend.labels) {
                chart.options.plugins.legend.labels.color = newColors.text;
            }
            
            // Update dataset colors
            if (chart === progressCompletionChart) {
                chart.data.datasets[0].backgroundColor = [newColors.accent, newColors.success, newColors.warning];
            } else if (chart === strengthsWeaknessesChart) {
                chart.data.datasets[0].backgroundColor = [newColors.accent, newColors.info, newColors.success, newColors.warning];
            }
            
            chart.update();
        });
    });
};
