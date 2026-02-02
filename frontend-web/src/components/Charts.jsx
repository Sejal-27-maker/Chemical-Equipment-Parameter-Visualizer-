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
import { Bar, Doughnut } from 'react-chartjs-2';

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

const COLORS = ['#0d9488', '#06b6d4', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6'];

function Charts({ data, compact }) {
    const typeDistributionData = useMemo(() => {
        if (!data?.type_distribution) return null;
        const labels = Object.keys(data.type_distribution);
        const values = Object.values(data.type_distribution);
        return {
            labels,
            datasets: [{
                data: values,
                backgroundColor: COLORS.slice(0, labels.length),
                borderWidth: 0,
            }],
        };
    }, [data]);

    const typeAveragesData = useMemo(() => {
        if (!data?.equipment_data) return null;
        const typeGroups = {};
        data.equipment_data.forEach(item => {
            if (!typeGroups[item.equipment_type]) {
                typeGroups[item.equipment_type] = { flowrate: [], pressure: [], temperature: [] };
            }
            typeGroups[item.equipment_type].flowrate.push(item.flowrate);
            typeGroups[item.equipment_type].pressure.push(item.pressure);
            typeGroups[item.equipment_type].temperature.push(item.temperature);
        });

        const labels = Object.keys(typeGroups);
        return {
            labels,
            datasets: [
                {
                    label: 'Flow',
                    data: labels.map(t => typeGroups[t].flowrate.reduce((a, b) => a + b, 0) / typeGroups[t].flowrate.length),
                    backgroundColor: '#0d9488',
                },
                {
                    label: 'Pressure',
                    data: labels.map(t => typeGroups[t].pressure.reduce((a, b) => a + b, 0) / typeGroups[t].pressure.length),
                    backgroundColor: '#06b6d4',
                },
                {
                    label: 'Temp',
                    data: labels.map(t => typeGroups[t].temperature.reduce((a, b) => a + b, 0) / typeGroups[t].temperature.length),
                    backgroundColor: '#f59e0b',
                },
            ],
        };
    }, [data]);

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: !compact,
                position: 'bottom',
                labels: { color: '#94A3B8', font: { size: 10 } },
            },
        },
        scales: {
            x: {
                grid: { display: false },
                ticks: { color: '#94A3B8', font: { size: 9 } }
            },
            y: {
                grid: { color: 'rgba(71, 85, 105, 0.2)' },
                ticks: { color: '#94A3B8', font: { size: 9 } }
            },
        },
    };

    const pieOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'right',
                labels: { color: '#94A3B8', font: { size: 9 }, boxWidth: 12 },
            },
        },
    };

    if (!data) return null;

    if (compact) {
        return (
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
                <div style={{ fontSize: '0.7rem', fontWeight: 600, marginBottom: '0.25rem', color: 'var(--text-secondary)' }}>
                    Equipment Distribution
                </div>
                <div style={{ flex: 1, minHeight: 0 }}>
                    {typeDistributionData ? (
                        <Doughnut data={typeDistributionData} options={pieOptions} />
                    ) : (
                        <div>No data</div>
                    )}
                </div>
            </div>
        );
    }

    return (
        <div className="mb-xl">
            <div className="grid-2">
                <div className="chart-container">
                    <h3 className="chart-title">📊 Type Distribution</h3>
                    <div className="chart-wrapper">
                        {typeDistributionData ? (
                            <Doughnut data={typeDistributionData} options={pieOptions} />
                        ) : (
                            <div>No data</div>
                        )}
                    </div>
                </div>
                <div className="chart-container">
                    <h3 className="chart-title">📈 Averages by Type</h3>
                    <div className="chart-wrapper">
                        {typeAveragesData ? (
                            <Bar data={typeAveragesData} options={options} />
                        ) : (
                            <div>No data</div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default Charts;
