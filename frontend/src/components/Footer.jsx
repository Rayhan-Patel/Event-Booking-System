
import './Footer.css'

function Footer() {
  return (
    <footer className="footer">
      <div className="footer-content">
        <div>
          <a href="/" className="footer-logo">
            Event<span>ify.</span>
          </a>
          <p>
            Discover experiences, connect with people,
            and create unforgettable memories.
          </p>
        </div>

        <div className="footer-links">
          <h4>Quick Links</h4>
          <a href="/">Home</a>
          <a href="#events">Explore Events</a>
          <a href="#categories">Categories</a>
        </div>

        <div className="footer-links">
          <h4>Account</h4>
          <a href="/login">Login</a>
          <a href="/register">Register</a>
        </div>
      </div>

      <div className="footer-bottom">
        © 2026 Eventify. All rights reserved.
      </div>
    </footer>
  )
}

export default Footer
