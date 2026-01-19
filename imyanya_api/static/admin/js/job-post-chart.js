import { ENDPOINTS } from "./init.js";

/**
 * Imyanya Platform - Job Post Statistics Chart
 * Refactored to align with Imyanya branding and Chart.js best practices.
 */

var imyanyaJobPostChart = undefined;

$(function () {
    // Default range: Last 30 days
    var start = moment().subtract(29, 'days');
    var end = moment();

    /**
     * Callback function triggered on date selection
     * @param {moment} start 
     * @param {moment} end 
     */
    function updateImyanyaChart(start, end) {
        // Update UI Label
        $('#job-post-chart-filter span').html(start.format('MMMM D, YYYY') + ' - ' + end.format('MMMM D, YYYY'));
        
        // Clean up previous instance to prevent memory leaks and hover glitches
        if (imyanyaJobPostChart) {
            imyanyaJobPostChart.destroy();
        }

        const ctx = document.getElementById("job-post-chart-bar").getContext("2d");

        // Fetch statistical data from the Imyanya API
        fetch(ENDPOINTS['STATISTICAL_JOB_POST_CHART'], {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': Cookies.get('csrftoken'),
            }, 
            body: JSON.stringify({
                "startDate": start.toISOString(), 
                "endDate": end.toISOString()
            })
        })
        .then(response => response.json())
        .then(data => {
            const dataInput = {
                labels: data?.labels || [], 
                datasets: [
                    {
                        label: data?.title1 || 'Active Posts', 
                        data: data?.data1 || [], 
                        backgroundColor: data?.color1 || '#4e73df', 
                        stack: 'Stack 0',
                    }, 
                    {
                        label: data?.title2 || 'Pending Posts', 
                        data: data?.data2 || [], 
                        backgroundColor: data?.color2 || '#1cc88a', 
                        stack: 'Stack 0',
                    }, 
                    {
                        label: data?.title3 || 'Expired Posts', 
                        data: data?.data3 || [], 
                        backgroundColor: data?.color3 || '#36b9cc', 
                        stack: 'Stack 0',
                    }
                ]
            };

            // Initialize new Chart instance
            imyanyaJobPostChart = new Chart(ctx, {
                type: 'bar', 
                data: dataInput, 
                options: {
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top',
                        },
                        title: {
                            display: false
                        },
                    }, 
                    responsive: true, 
                    interaction: {
                        intersect: false,
                        mode: 'index',
                    }, 
                    scales: {
                        x: {
                            stacked: true,
                        }, 
                        y: {
                            beginAtZero: true,
                            stacked: true
                        }
                    }
                }
            });
        })
        .catch(error => console.error('Imyanya Chart Error:', error));
    }

    // Initialize Daterangepicker
    $('#job-post-chart-filter').daterangepicker({
        startDate: start, 
        endDate: end, 
        ranges: {
            'Today': [moment(), moment()],
            'Yesterday': [moment().subtract(1, 'days'), moment().subtract(1, 'days')],
            'Last 7 Days': [moment().subtract(6, 'days'), moment()],
            'Last 30 Days': [moment().subtract(29, 'days'), moment()],
            'This Month': [moment().startOf('month'), moment().endOf('month')],
            'Last Month': [moment().subtract(1, 'month').startOf('month'), moment().subtract(1, 'month').endOf('month')]
        }
    }, updateImyanyaChart);

    // Initial load
    updateImyanyaChart(start, end);
});