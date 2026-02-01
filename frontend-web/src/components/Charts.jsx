import { useMemo } from 'react';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
    ArcElement,
    PointElement,
    LineElement,
} from 'chart.js';
import { Bar, Pie, Doughnut } from 'react-chartjs-2';

// Register Chart.js components
ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
    ArcElement,
    PointElement,
    LineElement
);

// Custom color palette
const COLORS = [
    '#3B82F6', // Blue
    '#8B5CF6', // Purple
    '#22C55E', // Green
    '#F59E0B', // Amber
    '#EF4444', // Red
    '#06B6D4', // Cyan
    '#EC4899', // Pink
    '#10B981', // Emerald
    '#6366F1', // Indigo
    '#F97316', // Orange
];

function Charts({ data }) {
    // Process type distribution for pie chart
    const typeDistributionData = useMemo(() => {
        if (!data?.type_distribution) return null;

        const labels = Object.keys(data.type_distribution);
        const values = Object.values(data.type_distribution);

        return {
            labels,
            datasets: [
                {
                    data: values,
                    backgroundColor: COLORS.slice(0, labels.length),
                    borderColor: 'rgba(15, 23, 42, 1)',
                    borderWidth: 2,
                },
            ],
        };
    }, [data]);

    // Process per-type averages for bar chart
    const typeAveragesData = useMemo(() => {
        if (!data?.equipment_data) return null;

        // Group by type and calculate averages
        const typeGroups = {};
        data.equipment_data.forEach(item => {
            if (!typeGroups[item.equipment_type]) {
                typeGroups[item.equipment_type] = {
                    flowrate: [],
                    pressure: [],
                    temperature: [],
                };
            }
            typeGroups[item.equipment_type].flowrate.push(item.flowrate);
            typeGroups[item.equipment_type].pressure.push(item.pressure);
            typeGroups[item.equipment_type].temperature.push(item.temperature);
        });

        const labels = Object.keys(typeGroups);
        const avgFlowrate = labels.map(type => {
            const arr = typeGroups[type].flowrate;
            return arr.reduce((a, b) => a + b, 0) / arr.length;
        });
        const avgPressure = labels.map(type => {
            const arr = typeGroups[type].pressure;
            return arr.reduce((a, b) => a + b, 0) / arr.length;
        });
        const avgTemperature = labels.map(type => {
            const arr = typeGroups[type].temperature;
            return arr.reduce((a, b) => a + b, 0) / arr.length;
        });

        return {
            labels,
            datasets: [
                {
                    label: 'Avg Flowrate',
                    data: avgFlowrate,
                    backgroundColor: 'rgba(59, 130, 246, 0.8)',
                    borderColor: 'rgba(59, 130, 246, 1)',
                    borderWidth: 1,
                },
                {
                    label: 'Avg Pressure',
                    data: avgPressure,
                    backgroundColor: 'rgba(139, 92, 246, 0.8)',
                    borderColor: 'rgba(139, 92, 246, 1)',
                    borderWidth: 1,
                },
                {
                    label: 'Avg Temperature',
                    data: avgTemperature,
                    backgroundColor: 'rgba(34, 197, 94, 0.8)',
                    borderColor: 'rgba(34, 197, 94, 1)',
                    borderWidth: 1,
                },
            ],
        };
    }, [data]);

    // Parameter comparison bar chart
    const parameterComparisonData = useMemo(() => {
        if (!data?.equipment_data || data.equipment_data.length === 0) return null;

        // Take top 10 equipment for comparison
        const topEquipment = data.equipment_data.slice(0, 10);
        const labels = topEquipment.map(e => e.equipment_name.substring(0, 15));

        return {
            labels,
            datasets: [
                {
                    label: 'Flowrate',
                    data: topEquipment.map(e => e.flowrate),
                    backgroundColor: 'rgba(59, 130, 246, 0.7)',
                    borderRadius: 4,
                },
                {
                    label: 'Pressure × 10',
                    data: topEquipment.map(e => e.pressure * 10),
                    backgroundColor: 'rgba(139, 92, 246, 0.7)',
                    borderRadius: 4,
                },
                {
                    label: 'Temperature',
                    data: topEquipment.map(e => e.temperature),
                    backgroundColor: 'rgba(245, 158, 11, 0.7)',
                    borderRadius: 4,
                },
            ],
        };
    }, [data]);

    const chartOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'bottom',
                labels: {
                    color: '#94A3B8',
                    padding: 20,
                    font: { size: 12 },
                },
            },
            tooltip: {
                backgroundColor: '#1E293B',
                titleColor: '#F1F5F9',
                bodyColor: '#94A3B8',
                borderColor: '#334155',
                borderWidth: 1,
                padding: 12,
                cornerRadius: 8,
            },
        },
        scales: {
            x: {
                grid: { color: 'rgba(71, 85, 105, 0.3)' },
                ticks: { color: '#94A3B8' },
            },
            y: {
                grid: { color: 'rgba(71, 85, 105, 0.3)' },
                ticks: { color: '#94A3B8' },
            },
        },
    };

    const pieOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'right',
                labels: {
                    color: '#94A3B8',
                    padding: 15,
                    font: { size: 11 },
                },
            },
            tooltip: {
                backgroundColor: '#1E293B',
                titleColor: '#F1F5F9',
                bodyColor: '#94A3B8',
                borderColor: '#334155',
                borderWidth: 1,
                padding: 12,
                cornerRadius: 8,
            },
        },
    };

    if (!data) {
        return null;
    }

    return (
        <div className="mb-xl">
            <div className="grid-2">
                {/* Type Distribution Pie Chart */}
                <div className="chart-container">
                    <h3 className="chart-title">📊 Equipment Type Distribution</h3>
                    <div className="chart-wrapper">
                        {typeDistributionData ? (
                            <Doughnut data={typeDistributionData} options={pieOptions} />
                        ) : (
                            <div className="empty-state">No data available</div>
                        )}
                    </div>
                </div>

                {/* Type Averages Bar Chart */}
                <div className="chart-container">
                    <h3 className="chart-title">📈 Average Parameters by Type</h3>
                    <div className="chart-wrapper">
                        {typeAveragesData ? (
                            <Bar data={typeAveragesData} options={chartOptions} />
                        ) : (
                            <div className="empty-state">No data available</div>
                        )}
                    </div>
                </div>
            </div>

            {/* Parameter Comparison */}
            <div className="chart-container">
                <h3 className="chart-title">🔬 Parameter Comparison (Top 10 Equipment)</h3>
                <div className="chart-wrapper" style={{ height: '350px' }}>
                    {parameterComparisonData ? (
                        <Bar
                            data={parameterComparisonData}
                            options={{
                                ...chartOptions,
                                indexAxis: 'y',
                            }}
                        />
                    ) : (
                        <div className="empty-state">No data available</div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default Charts;
