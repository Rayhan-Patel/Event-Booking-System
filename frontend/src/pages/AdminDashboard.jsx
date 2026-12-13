
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import API, { getImageUrl } from '../services/api'
import Navbar from '../components/Navbar'
import './AdminDashboard.css'

function AdminDashboard() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Delete modal
  const [deleteEvent, setDeleteEvent] = useState(null)
  const [deleteLoading, setDeleteLoading] = useState(false)
  const [deleteError, setDeleteError] = useState('')

  // Add seats modal
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [seatsToAdd, setSeatsToAdd] = useState('1')
  const [seatsLoading, setSeatsLoading] = useState(false)
  const [seatsError, setSeatsError] = useState('')

  const fetchEvents = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await API.get('events/')
      setEvents(response.data.data || [])
    } catch (err) {
      setError(
        err.response?.data?.message ||
        'Unable to load events.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchEvents()
  }, [])

  // Dashboard statistics
  const totalEvents = events.length

  const totalSeats = events.reduce(
    (sum, event) => sum + Number(event.total_seats || 0),
    0
  )

  const availableSeats = events.reduce(
    (sum, event) => sum + Number(event.available_seats || 0),
    0
  )

  const bookedSeats = totalSeats - availableSeats

  // Delete event
  const handleDeleteEvent = async () => {
    if (!deleteEvent || deleteLoading) return

    try {
      setDeleteLoading(true)
      setDeleteError('')

      await API.delete(`events/${deleteEvent.id}`)

      setEvents((previousEvents) =>
        previousEvents.filter(
          (event) => event.id !== deleteEvent.id
        )
      )

      setDeleteEvent(null)
    } catch (err) {
      setDeleteError(
        err.response?.data?.message ||
        'Unable to delete event. Bookings may exist.'
      )
    } finally {
      setDeleteLoading(false)
    }
  }

  // Add seats
  const handleAddSeats = async (e) => {
    e.preventDefault()

    if (!selectedEvent || seatsLoading) return

    const seats = Number(seatsToAdd)

    if (!Number.isInteger(seats) || seats < 1) {
      setSeatsError('Enter a valid number of seats.')
      return
    }

    try {
      setSeatsLoading(true)
      setSeatsError('')

      const response = await API.post(
        `events/${selectedEvent.id}/add-seats/`,
        { seats }
      )

      const updatedEvent = response.data.data

      setEvents((previousEvents) =>
        previousEvents.map((event) =>
          event.id === updatedEvent.id
            ? updatedEvent
            : event
        )
      )

      setSelectedEvent(null)
      setSeatsToAdd('1')
    } catch (err) {
      setSeatsError(
        err.response?.data?.message ||
        'Unable to add seats.'
      )
    } finally {
      setSeatsLoading(false)
    }
  }

  const formatDate = (date) => {
    if (!date) return 'N/A'

    return new Date(date).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    })
  }

  return (
    <>
      <Navbar />

      <div className="admin-dashboard">

        {/* Header */}
        <div className="admin-header">
          <div>
            <p className="admin-eyebrow">ADMINISTRATION</p>
            <h1>Admin Dashboard</h1>
            <p>Manage your events and ticket availability.</p>
          </div>

          <Link
            to="/admin/events/new"
            className="create-event-btn"
          >
            + Create Event
          </Link>
        </div>

        {/* Statistics */}
        <div className="admin-stats">

          <div className="stat-card">
            <div className="stat-icon">🎉</div>
            <div>
              <p>Total Events</p>
              <h2>{totalEvents}</h2>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">🎟️</div>
            <div>
              <p>Total Seats</p>
              <h2>{totalSeats}</h2>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">✅</div>
            <div>
              <p>Available Seats</p>
              <h2>{availableSeats}</h2>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">📊</div>
            <div>
              <p>Booked Seats</p>
              <h2>{bookedSeats}</h2>
            </div>
          </div>

        </div>

        {/* Events Section */}
        <div className="admin-events-section">

          <div className="admin-section-header">
            <div>
              <h2>Manage Events</h2>
              <p>View and manage your upcoming events.</p>
            </div>

            <button
              className="refresh-btn"
              onClick={fetchEvents}
              disabled={loading}
            >
              ↻ Refresh
            </button>
          </div>

          {loading ? (
            <div className="admin-message">
              Loading events...
            </div>
          ) : error ? (
            <div className="admin-error">
              {error}
              <button onClick={fetchEvents}>Try Again</button>
            </div>
          ) : events.length === 0 ? (
            <div className="admin-empty">
              <span>🎪</span>
              <h3>No events found</h3>
              <p>Create your first event to get started.</p>

              <Link to="/admin/events/new">
                Create Event
              </Link>
            </div>
          ) : (
            <div className="admin-table-wrapper">
              <table className="admin-events-table">
                <thead>
                  <tr>
                    <th>Event</th>
                    <th>Category</th>
                    <th>Date</th>
                    <th>Ticket Price</th>
                    <th>Seats</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {events.map((event) => (
                    <tr key={event.id}>

                      <td>
                        <div className="admin-event-info">
                          {event.event_image ? (
                            <img
                              src={getImageUrl(event.event_image)}
                              alt={event.name}
                              className="admin-event-image"
                            />
                          ) : (
                            <div className="admin-event-placeholder">
                              🎉
                            </div>
                          )}

                          <div>
                            <strong>{event.name}</strong>
                            <small>{event.event_code}</small>
                            <small>{event.venue}</small>
                          </div>
                        </div>
                      </td>

                      <td>
                        <span className="category-badge">
                          {event.category}
                        </span>
                      </td>

                      <td>{formatDate(event.event_date)}</td>

                      <td>
                        ₹{Number(event.ticket_price).toFixed(2)}
                      </td>

                      <td>
                        <div className="seat-info">
                          <strong>
                            {event.available_seats}
                          </strong>
                          <small>
                            / {event.total_seats} available
                          </small>
                        </div>
                      </td>

                      <td>
                        <div className="admin-actions">

                          <Link
                            to={`/admin/events/${event.id}/edit`}
                            className="edit-btn"
                          >
                            Edit
                          </Link>

                          <button
                            className="add-seats-btn"
                            onClick={() => {
                              setSelectedEvent(event)
                              setSeatsToAdd('1')
                              setSeatsError('')
                            }}
                          >
                            + Seats
                          </button>

                          <button
                            className="delete-btn"
                            onClick={() => {
                              setDeleteEvent(event)
                              setDeleteError('')
                            }}
                          >
                            Delete
                          </button>

                        </div>
                      </td>

                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

        </div>
      </div>

      {/* Delete Confirmation Modal */}
      {deleteEvent && (
        <div className="admin-modal-overlay">
          <div className="admin-modal">

            <div className="modal-icon delete-modal-icon">
              🗑️
            </div>

            <h2>Delete Event?</h2>

            <p>
              Are you sure you want to delete
              <strong> {deleteEvent.name}</strong>?
            </p>

            <p className="modal-warning">
              This action cannot be undone.
            </p>

            {deleteError && (
              <p className="modal-error">{deleteError}</p>
            )}

            <div className="modal-actions">

              <button
                className="modal-cancel-btn"
                onClick={() => setDeleteEvent(null)}
                disabled={deleteLoading}
              >
                Cancel
              </button>

              <button
                className="modal-delete-btn"
                onClick={handleDeleteEvent}
                disabled={deleteLoading}
              >
                {deleteLoading ? 'Deleting...' : 'Yes, Delete'}
              </button>

            </div>
          </div>
        </div>
      )}

      {/* Add Seats Modal */}
      {selectedEvent && (
        <div
          className="admin-modal-overlay"
          onClick={() => {
            if (!seatsLoading) setSelectedEvent(null)
          }}
        >
          <div
            className="admin-modal"
            onClick={(e) => e.stopPropagation()}
          >

            <div className="modal-icon seats-modal-icon">
              🎟️
            </div>

            <h2>Add More Seats</h2>

            <p>
              Event: <strong>{selectedEvent.name}</strong>
            </p>

            <p className="current-seats">
              Current total seats: {selectedEvent.total_seats}
            </p>

            <form onSubmit={handleAddSeats}>

              <label htmlFor="seatsToAdd">
                Number of seats to add
              </label>

              <input
                id="seatsToAdd"
                type="number"
                min="1"
                step="1"
                value={seatsToAdd}
                onChange={(e) => setSeatsToAdd(e.target.value)}
                required
              />

              {seatsError && (
                <p className="modal-error">{seatsError}</p>
              )}

              <div className="modal-actions">

                <button
                  type="button"
                  className="modal-cancel-btn"
                  onClick={() => setSelectedEvent(null)}
                  disabled={seatsLoading}
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  className="modal-confirm-btn"
                  disabled={seatsLoading}
                >
                  {seatsLoading ? 'Adding...' : 'Add Seats'}
                </button>

              </div>

            </form>
          </div>
        </div>
      )}

    </>
  )
}

export default AdminDashboard
