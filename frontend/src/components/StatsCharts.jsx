import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import './StatsCharts.css'

const COLORS = ['#646cff', '#00a5ec', '#1da1f2', '#6b4c9a', '#f39c12', '#e74c3c']

function StatsCharts({ stats }) {
  if (!stats) return null

  const sourceData = stats.by_source || []
  const locationData = (stats.by_location || []).slice(0, 8) // Top 8 locations
  const companyData = (stats.by_company || []).slice(0, 8) // Top 8 companies

  return (
    <div className="stats-charts">
      {/* Source Distribution */}
      {sourceData.length > 0 && (
        <div className="chart-container">
          <h3>By Source</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={sourceData}
                dataKey="count"
                nameKey="source"
                cx="50%"
                cy="50%"
                outerRadius={80}
                label
              >
                {sourceData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Location Distribution */}
      {locationData.length > 0 && (
        <div className="chart-container">
          <h3>Top Locations</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={locationData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#444" />
              <XAxis dataKey="location" stroke="#aaa" />
              <YAxis stroke="#aaa" />
              <Tooltip
                contentStyle={{ background: '#2a2a2a', border: '1px solid #444' }}
              />
              <Bar dataKey="count" fill="#646cff" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Company Distribution */}
      {companyData.length > 0 && (
        <div className="chart-container">
          <h3>Top Companies</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={companyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#444" />
              <XAxis dataKey="company" stroke="#aaa" angle={-45} textAnchor="end" height={100} />
              <YAxis stroke="#aaa" />
              <Tooltip
                contentStyle={{ background: '#2a2a2a', border: '1px solid #444' }}
              />
              <Bar dataKey="count" fill="#00a5ec" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

export default StatsCharts
