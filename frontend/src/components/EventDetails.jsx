
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import API, { getImageUrl } from '../services/api'
import Navbar from '../components/Navbar'
import './EventDetails.css'

function EventDetails() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [event, setEvent] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [tickets, setTickets] = useState(1)
  const [bookingLoading, setBookingLoading] = useState(false)
  const [bookingError, setBookingError] = useState('')
  const [showReview, setShowReview] = useState(false)

  // Fetch event details
  useEffect(() => {
    const fetchEvent = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await API.get(`events/${id}`)
        setEvent(response.data.data)
      } catch (err) {
        setError(
          err.response?.data?.message ||
          'Unable to load event details.'
        )
      } finally {
        setLoading(false)
      }
    }

    fetchEvent()
  }, [id])

  // Open booking review modal
  const handleReviewBooking = () => {
    if (
      !event ||
      !Number.isInteger(tickets) ||
      tickets < 1 ||
      tickets > event.available_seats
    ) {
      setBookingError('Please select a valid number of tickets.')
      return
    }

    setBookingError('')
    setShowReview(true)
  }

  // Confirm and create booking
  const handleBooking = async () => {
    if (bookingLoading) return

    try {
      setBookingLoading(true)
      setBookingError('')

      const response = await API.post(`events/${id}/book`, {
        tickets,
      })

      setShowReview(false)

      navigate('/booking-confirmation', {
        state: {
          booking: response.data.data,
        },
      })
    } catch (err) {
      setBookingError(
        err.response?.data?.message ||
        'Booking failed. Please try again.'
      )
    } finally {
      setBookingLoading(false)
    }
  }

  // Loading state
  if (loading) {
    return (
      <>
        <Navbar />
        <p className="event-loading">
          Loading event details...
        </p>
      </>
    )
  }

  // Error state
  if (error || !event) {
    return (
      <>
        <Navbar />
        <div className="event-error">
          <h2>{error || 'Event not found.'}</h2>
          <button onClick={() => navigate('/')}>
            Back to Home
          </button>
        </div>
      </>
    )
  }

  // Format event date
  const formattedDate = event.event_date
    ? new Date(event.event_date).toLocaleDateString('en-IN', {
        weekday: 'long',
        day: 'numeric',
        month: 'long',
        year: 'numeric',
      })
    : 'Date not available'

  // Calculate total price
  const ticketPrice = Number(event.ticket_price)
  const totalPrice = ticketPrice * tickets

  return (
    <>
      <Navbar />

      <div className="event-details-page">
        <div className="event-details-container">

          {/* Event Image */}
          <div className="event-details-image">
                {event.event_image ? (
                    <img
                    src={getImageUrl(event.event_image)}
                    alt={event.name}
                    onError={(e) => {
                        e.currentTarget.style.display = 'none'
                    }}
                    />
                ) : (
                    <div className="details-image-placeholder">
                    🎉
                    </div>
                )}
          </div>
          {/* Event Information */}
          <div className="event-details-content">

            <span className="details-category">
              {event.category}
            </span>

            <h1>{event.name}</h1>

            <div className="details-info">
              <p>📅 {formattedDate}</p>
              <p>📍 {event.venue}</p>
              <p>
                🎟️ {event.available_seats} seats available
              </p>
            </div>

            {/* Booking Section */}
            <div className="details-booking">

              <div className="booking-price-section">
                <span>Ticket Price</span>

                <h2>
                  ₹{ticketPrice.toFixed(2)}
                </h2>

                <div className="ticket-quantity">
                  <label htmlFor="tickets">
                    Number of tickets
                  </label>

                  <input
                    id="tickets"
                    type="number"
                    min="1"
                    max={event.available_seats}
                    step="1"
                    value={tickets}
                    disabled={
                      event.available_seats <= 0 ||
                      bookingLoading
                    }
                    onChange={(e) => {
                      const value = Number(e.target.value)

                      if (
                        Number.isInteger(value) &&
                        value >= 1 &&
                        value <= event.available_seats
                      ) {
                        setTickets(value)
                        setBookingError('')
                      }
                    }}
                  />
                </div>

                <div className="total-price">
                  <span>Total Amount</span>
                  <h3>₹{totalPrice.toFixed(2)}</h3>
                </div>
              </div>

              <button
                className="details-book-btn"
                disabled={
                  event.available_seats <= 0 ||
                  bookingLoading ||
                  tickets < 1 ||
                  tickets > event.available_seats
                }
                onClick={handleReviewBooking}
              >
                {event.available_seats > 0
                  ? 'Book Now'
                  : 'Sold Out'}
              </button>

            </div>

            {/* Booking Error */}
            {bookingError && (
              <p className="booking-error">
                {bookingError}
              </p>
            )}

          </div>
        </div>
      </div>

      {/* Booking Review Modal */}
      {showReview && (
        <div
          className="booking-review-overlay"
          onClick={() => {
            if (!bookingLoading) setShowReview(false)
          }}
        >
          <div
            className="booking-review-modal"
            onClick={(e) => e.stopPropagation()}
          >

            <div className="review-modal-header">
              <div>
                <span className="review-label">
                  FINAL STEP
                </span>
                <h2>Review Your Booking</h2>
              </div>

              <button
                className="review-close-btn"
                type="button"
                disabled={bookingLoading}
                onClick={() => setShowReview(false)}
                aria-label="Close review"
              >
                ×
              </button>
            </div>

            <p className="review-subtitle">
              Please check your booking details before confirming.
            </p>

            <div className="review-event-name">
              {event.name}
            </div>

            <div className="review-details">

              <div className="review-row">
                <span>Event Date</span>
                <strong>{formattedDate}</strong>
              </div>

              <div className="review-row">
                <span>Venue</span>
                <strong>{event.venue}</strong>
              </div>

              <div className="review-row">
                <span>Tickets</span>
                <strong>{tickets}</strong>
              </div>

              <div className="review-row">
                <span>Price per Ticket</span>
                <strong>₹{ticketPrice.toFixed(2)}</strong>
              </div>

              <div className="review-row review-total">
                <span>Total Amount</span>
                <strong>₹{totalPrice.toFixed(2)}</strong>
              </div>

            </div>

            {bookingError && (
              <p className="booking-error">
                {bookingError}
              </p>
            )}

            <p className="review-note">
              By confirming, you agree to book all {tickets} ticket(s)
              for this event.
            </p>

            <div className="review-actions">

              <button
                type="button"
                className="review-back-btn"
                disabled={bookingLoading}
                onClick={() => setShowReview(false)}
              >
                Go Back
              </button>

              <button
                type="button"
                className="review-confirm-btn"
                disabled={bookingLoading}
                onClick={handleBooking}
              >
                {bookingLoading
                  ? 'Confirming...'
                  : 'Confirm Booking'}
              </button>

            </div>

          </div>
        </div>
      )}
    </>
  )
}

export default EventDetails
