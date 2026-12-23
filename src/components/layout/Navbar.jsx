import { useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { FaBars, FaTimes, FaUserCircle } from 'react-icons/fa'
import { useAuth } from '../../context/AuthContext'
import Button from '../shared/Button'

const navLinks = [
  { to: '/', label: 'Home' },
  { to: '/destinations', label: 'Destinations' },
  { to: '/ai-assistant', label: 'Trip AI Assistant' },
  { to: '/recommendations', label: 'Explore by Preferences' },
  { to: '/homestays', label: 'Homestays' },
  { to: '/about', label: 'About' },
  { to: '/contact', label: 'Contact' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const { user, logout } = useAuth()
  const { pathname } = useLocation()
  const navigate = useNavigate()
  const isHome = pathname === '/'

  const handleLogout = () => {
    logout()
    setOpen(false)
    navigate('/')
  }

  const dashboardPath = user?.role === 'owner' ? '/owner' : '/dashboard'

  const desktopNavLinkClass = ({ isActive }) => {
    const base = 'text-sm font-medium transition-colors'

    if (isHome) {
      return `${base} ${
        isActive
          ? 'text-terracotta-400 font-semibold drop-shadow-sm'
          : 'text-white drop-shadow-sm hover:text-terracotta-400'
      }`
    }

    return `${base} ${
      isActive
        ? 'text-terracotta-700 font-semibold'
        : 'text-ink-700 hover:text-terracotta-700'
    }`
  }

  const mobileNavLinkClass = ({ isActive }) => {
    const base = 'text-sm font-medium'

    if (isHome) {
      return `${base} ${
        isActive
          ? 'text-terracotta-400 font-semibold'
          : 'text-white hover:text-terracotta-400'
      }`
    }

    return `${base} ${
      isActive
        ? 'text-terracotta-700 font-semibold'
        : 'text-ink-700 hover:text-terracotta-700'
    }`
  }

  const secondaryLinkClass = isHome
    ? 'text-sm font-medium text-white hover:text-terracotta-400'
    : 'text-sm font-medium text-ink-700 hover:text-terracotta-700'

  return (
    <header
      className={
        isHome
          ? 'absolute inset-x-0 top-0 z-40 bg-gradient-to-b from-navy-950/60 via-navy-950/20 to-transparent text-white'
          : 'sticky top-0 z-40 border-b border-ink-900/5 bg-sand-50/90 backdrop-blur-sm transition-colors duration-200'
      }
    >
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <Link
          to="/"
          className={`font-display text-xl font-semibold ${
            isHome ? 'text-white drop-shadow-sm' : 'text-teal-900'
          }`}
        >
          Ghum<span className="text-terracotta-500">Antey</span>
        </Link>

        <nav className="hidden items-center gap-7 lg:flex">
          {navLinks.map((link) => (
            <NavLink key={link.to} to={link.to} className={desktopNavLinkClass}>
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="hidden items-center gap-3 lg:flex">
          {user ? (
            <>
              <Link
                to={dashboardPath}
                className={`flex items-center gap-2 text-sm font-medium ${
                  isHome
                    ? 'text-white drop-shadow-sm hover:text-terracotta-400'
                    : 'text-ink-700 hover:text-terracotta-700'
                }`}
              >
                <FaUserCircle size={18} /> {user.fullName.split(' ')[0]}
              </Link>
              <Button variant="outline" size="sm" onClick={handleLogout}>
                Logout
              </Button>
            </>
          ) : (
            <>
              <Link to="/login" className={secondaryLinkClass}>
                Login
              </Link>
              <Button size="sm" onClick={() => navigate('/register')}>
                Get started
              </Button>
            </>
          )}
        </div>

        <div className="flex items-center gap-2 lg:hidden">
          <button
            type="button"
            aria-label={open ? 'Close menu' : 'Open menu'}
            aria-expanded={open}
            className={isHome ? 'text-white drop-shadow-sm' : 'text-ink-900'}
            onClick={() => setOpen(!open)}
          >
            {open ? <FaTimes size={20} /> : <FaBars size={20} />}
          </button>
        </div>
      </div>

      {open && (
        <div
          className={
            isHome
              ? 'border-t border-white/15 bg-navy-950 px-4 py-4 text-white shadow-xl backdrop-blur-xl lg:hidden'
              : 'border-t border-ink-900/5 bg-sand-50 px-4 py-4 shadow-xl backdrop-blur-xl lg:hidden'
          }
        >
          <nav className="flex flex-col gap-3">
            {navLinks.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                onClick={() => setOpen(false)}
                className={mobileNavLinkClass}
              >
                {link.label}
              </NavLink>
            ))}

            <div
              className={`mt-2 flex flex-col gap-2 border-t pt-3 ${
                isHome ? 'border-white/10' : 'border-ink-900/10'
              }`}
            >
              {user ? (
                <>
                  <Link
                    to={dashboardPath}
                    onClick={() => setOpen(false)}
                    className={secondaryLinkClass}
                  >
                    Dashboard
                  </Link>
                  <Button variant="outline" size="sm" onClick={handleLogout}>
                    Logout
                  </Button>
                </>
              ) : (
                <>
                  <Link
                    to="/login"
                    onClick={() => setOpen(false)}
                    className={secondaryLinkClass}
                  >
                    Login
                  </Link>
                  <Button
                    size="sm"
                    onClick={() => {
                      setOpen(false)
                      navigate('/register')
                    }}
                  >
                    Get started
                  </Button>
                </>
              )}
            </div>
          </nav>
        </div>
      )}
    </header>
  )
}
