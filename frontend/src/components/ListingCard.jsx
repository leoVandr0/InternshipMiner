import './ListingCard.css'

function ListingCard({ internship }) {
  const formatDate = (dateString) => {
    if (!dateString) return 'Date unknown'
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    })
  }

  return (
    <div className="listing-card">
      <div className="card-header">
        <h3>{internship.title || 'Internship Opportunity'}</h3>
        <span className={`source-badge ${internship.source}`}>
          {internship.source}
        </span>
      </div>

      <div className="card-meta">
        {internship.company && (
          <div className="meta-item">
            <strong>Company:</strong> {internship.company}
          </div>
        )}
        {internship.location && (
          <div className="meta-item">
            <strong>Location:</strong> {internship.location}
          </div>
        )}
        <div className="meta-item">
          <strong>Posted:</strong> {formatDate(internship.posted_at)}
        </div>
      </div>

      <div className="card-text">
        {internship.text.length > 300
          ? `${internship.text.substring(0, 300)}...`
          : internship.text
        }
      </div>

      {internship.skills && internship.skills.length > 0 && (
        <div className="card-skills">
          <strong>Skills:</strong>
          <div className="skills-list">
            {internship.skills.slice(0, 10).map((skill, idx) => (
              <span key={idx} className="skill-tag">{skill}</span>
            ))}
            {internship.skills.length > 10 && (
              <span className="skill-tag more">+{internship.skills.length - 10} more</span>
            )}
          </div>
        </div>
      )}

      {internship.url && (
        <div className="card-footer">
          <a
            href={internship.url}
            target="_blank"
            rel="noopener noreferrer"
            className="view-link"
          >
            View Original →
          </a>
        </div>
      )}
    </div>
  )
}

export default ListingCard
