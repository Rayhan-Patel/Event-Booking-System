
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import API from '../services/api'
import Navbar from '../components/Navbar'
import './MyBooking.css'

function MyBookings() {
  const navigate = useNavigate()

  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [cancellingId, setCancellingId] = useState(null)
  const [selectedBooking, setSelectedBooking] = useState(null)

  // Fetch logged-in user's bookings
  const fetchBookings = async () => {
    try {
      setLoading(true)

      const response = await API.get('bookings/me/')

      setBookings(response.data.data || [])
      setError('')
    } catch (err) {
      setError(
        err.response?.data?.message ||
        'Unable to load your bookings.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchBookings()
  }, [])

  // Cancel entire booking
  const handleCancel = async (bookingId) => {
    try {
      setCancellingId(bookingId)

      const response = await API.patch(
        `bookings/${bookingId}/cancel/`
      )

      const cancelledBooking = response.data.data

      setBookings((previous) =>
        previous.map((booking) =>
          booking.id === bookingId
            ? { ...booking, ...cancelledBooking }
            : booking
        )
      )

      setSelectedBooking(null)

    } catch (err) {
      alert(
        err.response?.data?.message ||
        'Booking cancellation failed.'
      )
    } finally {
      setCancellingId(null)
    }
  }

  // Format date
  const formatDate = (date) => {
    if (!date) return 'N/A'

    return new Date(date).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
    })
  }

  return (
    <>
      <Navbar />

      <div className="my-bookings-page">

        {/* Page Header */}
        <div className="bookings-header">
          <div>
            <h1>My Bookings</h1>
            <p>Manage and track your event bookings.</p>
          </div>

          <button
            className="explore-btn"
            onClick={() => navigate('/')}
          >
            Explore Events
          </button>
        </div>

        {/* Loading */}
        {loading ? (
          <p className="booking-message">
            Loading your bookings...
          </p>

        ) : error ? (
          <p className="booking-error">{error}</p>

        ) : bookings.length === 0 ? (

          /* Empty Bookings */
          <div className="empty-bookings">
            <h2>No bookings yet</h2>
            <p>Your event bookings will appear here.</p>

            <button onClick={() => navigate('/')}>
              Browse Events
            </button>
          </div>

        ) : (

          /* Booking List */
          <div className="booking-list">

            {bookings.map((booking) => (
              <div className="booking-card" key={booking.id}>

                <div className="booking-card-header">
                  <div>
                    <span className="booking-code">
                      {booking.event_code}
                    </span>

                    <h2>{booking.event_name}</h2>

                    <span className="booking-id">
                      Booking ID: #{booking.id}
                    </span>
                  </div>

                  <span
                    className={`booking-status ${booking.status}`}
                  >
                    {booking.status}
                  </span>
                </div>

                {/* Booking Details */}
                <div className="booking-details">

                  <div>
                    <span>Event Date</span>
                    <strong>
                      {formatDate(booking.event_date)}
                    </strong>
                  </div>

                  <div>
                    <span>Tickets</span>
                    <strong>{booking.tickets}</strong>
                  </div>

                  <div>
                    <span>Total Price</span>
                    <strong>₹{booking.total_price}</strong>
                  </div>

                  <div>
                    <span>Booking Date</span>
                    <strong>
                      {formatDate(booking.booking_date)}
                    </strong>
                  </div>

                </div>

                {/* Cancel Button */}
                {booking.status === 'confirmed' && (
                  <div className="booking-actions">
                    <button
                      className="cancel-booking-btn"
                      disabled={cancellingId === booking.id}
                      onClick={() => setSelectedBooking(booking)}
                    >
                      Cancel Entire Booking
                    </button>
                  </div>
                )}

              </div>
            ))}

          </div>
        )}

        {/* Confirmation Modal */}
        {selectedBooking && (
          <div className="confirm-overlay">
            <div className="confirm-modal">

              <div className="confirm-icon">!</div>

              <h2>Cancel Booking?</h2>

              <p>
                Are you sure you want to cancel your entire booking
                for <strong>{selectedBooking.event_name}</strong>?
              </p>

              <p className="cancel-warning">
                All {selectedBooking.tickets} tickets in this
                booking will be cancelled.
              </p>

              <div className="confirm-actions">

                <button
                  className="keep-booking-btn"
                  disabled={cancellingId !== null}
                  onClick={() => setSelectedBooking(null)}
                >
                  Keep Booking
                </button>

                <button
                  className="confirm-cancel-btn"
                  disabled={cancellingId !== null}
                  onClick={() => handleCancel(selectedBooking.id)}
                >
                  {cancellingId === selectedBooking.id
                    ? 'Cancelling...'
                    : 'Yes, Cancel Booking'}
                </button>

              </div>
            </div>
          </div>
        )}

      </div>
    </>
  )
}

export default MyBookings
