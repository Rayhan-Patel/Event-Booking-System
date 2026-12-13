
import { useNavigate } from 'react-router-dom'
import { getImageUrl } from '../services/api'
import './EventCard.css'

function EventCard({ event }) {
  const navigate = useNavigate()

  const eventDate = new Date(event.event_date)

  const formattedDate = eventDate.toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  })

  return (
    <div className="event-card">
      <div className="event-image">
        {event.event_image ? (
          <img
            src={getImageUrl(event.event_image)}
            alt={event.name}
          />
        ) : (
          <div className="event-image-placeholder">
            <span>🎉</span>
            <p>{event.name}</p>
          </div>
        )}

        <span className="event-category">
          {event.category}
        </span>
      </div>

      <div className="event-info">
        <p className="event-date">{formattedDate}</p>

        <h3>{event.name}</h3>

        <p className="event-location">
          📍 {event.venue}
        </p>

        <div className="event-seats">
          {event.available_seats} seats available
        </div>

        <div className="event-bottom">
          <span className="event-price">
            ₹{Number(event.ticket_price).toFixed(2)}
          </span>

          <button
            className="book-btn"
            onClick={() => navigate(`/events/${event.id}`)}
          >
            View Details →
          </button>
        </div>
      </div>
    </div>
  )
}

export default EventCard
