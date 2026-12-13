
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Navbar.css'

function Navbar() {
  const { user, isAuthenticated, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    try {
      await logout()
      navigate('/login')
    } catch (error) {
      console.error('Logout error:', error)
    }
  }

  return (
    <nav className="navbar">
      <Link to="/" className="logo">
        Event<span>ify.</span>
      </Link>

      <div className="nav-links">
        <Link to="/">Home</Link>
        <a href="/#events">Explore Events</a>
        <a href="/#categories">Categories</a>

        {isAuthenticated && (
          <Link to="/my-bookings">My Bookings</Link>
        )}

        {isAuthenticated && user?.is_staff && (
          <Link to="/admin">Admin Dashboard</Link>
        )}
      </div>

      <div className="nav-actions">
        {isAuthenticated ? (
          <>
            <span className="welcome-user">
              Welcome, {user?.full_name || user?.email || 'User'}
            </span>

            <button
              className="logout-btn"
              onClick={handleLogout}
            >
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="login-btn">
              Login
            </Link>

            <Link to="/register" className="signup-btn">
              Sign Up
            </Link>
          </>
        )}
      </div>
    </nav>
  )
}

export default Navbar
