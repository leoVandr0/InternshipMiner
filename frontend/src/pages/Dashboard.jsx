import { useState, useEffect } from 'react'
import { internshipAPI, scraperAPI } from '../services/api'
import ListingCard from '../components/ListingCard'
import StatsCharts from '../components/StatsCharts'
import './Dashboard.css'

function Dashboard() {
  const [internships, setInternships] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    source: '',
    location: '',
    skill: '',
    search: '',
  })
  const [pagination, setPagination] = useState({
    skip: 0,
    limit: 20,
    total: 0,
  })
  const [scrapeStatus, setScrapeStatus] = useState('')

  // Load internships
  const loadInternships = async () => {
    try {
      setLoading(true)
      const params = {
        skip: pagination.skip,
        limit: pagination.limit,
        ...filters,
      }

      // Remove empty filters
      Object.keys(params).forEach(key => {
        if (params[key] === '') delete params[key]
      })

      const data = await internshipAPI.getInternships(params)
      setInternships(data.items || [])
      setPagination(prev => ({ ...prev, total: data.total }))
    } catch (error) {
      console.error('Error loading internships:', error)
    } finally {
      setLoading(false)
    }
  }

  // Load stats
  const loadStats = async () => {
    try {
      const data = await internshipAPI.getStats()
      setStats(data)
    } catch (error) {
      console.error('Error loading stats:', error)
    }
  }

  // Load data on mount and when filters/pagination change
  useEffect(() => {
    loadInternships()
  }, [pagination.skip, pagination.limit, filters])

  // Load stats on mount
  useEffect(() => {
    loadStats()
  }, [])

  // Handle filter change
  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }))
    setPagination(prev => ({ ...prev, skip: 0 })) // Reset to first page
  }

  // Handle pagination
  const handleNextPage = () => {
    if (pagination.skip + pagination.limit < pagination.total) {
      setPagination(prev => ({ ...prev, skip: prev.skip + prev.limit }))
    }
  }

  const handlePrevPage = () => {
    if (pagination.skip > 0) {
      setPagination(prev => ({ ...prev, skip: Math.max(0, prev.skip - prev.limit) }))
    }
  }

  // Trigger scraping
  const handleTriggerScrape = async (source) => {
    try {
      setScrapeStatus(`Starting ${source} scraper...`)
      const result = await scraperAPI.triggerScraper(source)
      setScrapeStatus(`${result.message} (Task ID: ${result.task_id})`)

      // Reload after a delay
      setTimeout(() => {
        loadInternships()
        loadStats()
        setScrapeStatus('')
      }, 5000)
    } catch (error) {
      console.error('Error triggering scraper:', error)
      setScrapeStatus('Error triggering scraper')
    }
  }

  return (
    <div className="dashboard">
      {/* Stats Section */}
      {stats && (
        <div className="stats-section">
          <h2>Statistics</h2>
          <div className="stats-summary">
            <div className="stat-card">
              <h3>{stats.total_internships}</h3>
              <p>Total Internships</p>
            </div>
            {stats.by_source.map(item => (
              <div key={item.source} className="stat-card">
                <h3>{item.count}</h3>
                <p>{item.source}</p>
              </div>
            ))}
          </div>
          <StatsCharts stats={stats} />
        </div>
      )}

      {/* Scraper Controls */}
      <div className="scraper-controls">
        <h3>Trigger Scraping</h3>
        <div className="scraper-buttons">
          <button onClick={() => handleTriggerScrape('twitter')}>Twitter</button>
          <button onClick={() => handleTriggerScrape('internshala')}>Internshala</button>
          <button onClick={() => handleTriggerScrape('linkedin')}>LinkedIn</button>
          <button onClick={() => handleTriggerScrape('university')}>Universities</button>
          <button onClick={() => handleTriggerScrape('all')} className="primary">All Sources</button>
        </div>
        {scrapeStatus && <p className="scrape-status">{scrapeStatus}</p>}
      </div>

      {/* Filters */}
      <div className="filters">
        <h2>Filter Internships</h2>
        <div className="filter-grid">
          <input
            type="text"
            placeholder="Search..."
            value={filters.search}
            onChange={(e) => handleFilterChange('search', e.target.value)}
          />
          <select
            value={filters.source}
            onChange={(e) => handleFilterChange('source', e.target.value)}
          >
            <option value="">All Sources</option>
            <option value="twitter">Twitter</option>
            <option value="internshala">Internshala</option>
            <option value="linkedin">LinkedIn</option>
            <option value="university">University</option>
          </select>
          <input
            type="text"
            placeholder="Location..."
            value={filters.location}
            onChange={(e) => handleFilterChange('location', e.target.value)}
          />
          <input
            type="text"
            placeholder="Skill..."
            value={filters.skill}
            onChange={(e) => handleFilterChange('skill', e.target.value)}
          />
        </div>
      </div>

      {/* Internship Listings */}
      <div className="listings-section">
        <h2>
          Internship Listings
          <span className="count">({pagination.total} total)</span>
        </h2>

        {loading ? (
          <div className="loading">Loading...</div>
        ) : internships.length === 0 ? (
          <div className="empty">
            No internships found. Try adjusting your filters or trigger a scraper.
          </div>
        ) : (
          <>
            <div className="listings-grid">
              {internships.map(internship => (
                <ListingCard key={internship.id} internship={internship} />
              ))}
            </div>

            {/* Pagination */}
            <div className="pagination">
              <button
                onClick={handlePrevPage}
                disabled={pagination.skip === 0}
              >
                Previous
              </button>
              <span>
                Showing {pagination.skip + 1}-{Math.min(pagination.skip + pagination.limit, pagination.total)} of {pagination.total}
              </span>
              <button
                onClick={handleNextPage}
                disabled={pagination.skip + pagination.limit >= pagination.total}
              >
                Next
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

export default Dashboard
