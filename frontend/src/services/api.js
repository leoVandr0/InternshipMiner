import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const API_PREFIX = '/api/v1'

const api = axios.create({
  baseURL: `${API_BASE_URL}${API_PREFIX}`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Internship API
export const internshipAPI = {
  // Get internships with filters
  getInternships: async (params = {}) => {
    const response = await api.get('/internships/', { params })
    return response.data
  },

  // Get single internship
  getInternship: async (id) => {
    const response = await api.get(`/internships/${id}`)
    return response.data
  },

  // Get summary stats
  getStats: async () => {
    const response = await api.get('/internships/stats/summary')
    return response.data
  },

  // Get skills stats
  getSkillsStats: async (limit = 20) => {
    const response = await api.get('/internships/stats/skills', { params: { limit } })
    return response.data
  },
}

// Scraper API
export const scraperAPI = {
  // Trigger scraping
  triggerScraper: async (source) => {
    const response = await api.post(`/scraper/trigger/${source}`)
    return response.data
  },

  // Get task status
  getTaskStatus: async (taskId) => {
    const response = await api.get(`/scraper/status/${taskId}`)
    return response.data
  },
}

export default api
