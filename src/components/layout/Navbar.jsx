import { useState } from 'react'
// import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'

import { FaBars, FaTimes, FaUserCircle } from 'react-icons/fa'
import { useAuth } from '../../context/AuthContext'

import Button from '../shared/Button'

const navLinks = [
  { to: '/', label: 'Home' },
  { to: '/destinations', label: 'Destinations' },
  { to: '/ai-assistant', label: 'TripAI Assistant ' },
  { to: '/recommendations', label: 'Explore by Preferences' },
  { to: '/homestays', label: 'Homestays' },
  { to: '/about', label: 'About' },
  { to: '/contact', label: 'Contact' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const { user, logout } = useAuth()
  const isHome = useLocation().pathname === '/'

  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  const dashboardPath = user?.role === 'owner' ? '/owner' : '/dashboard'

  return (
    // <header className="sticky top-0 z-40 border-b border-ink-900/5 dark:border-white/10 bg-sand-50/90 dark:bg-navy-950/90 backdrop-blur-sm transition-colors duration-200">
    <header className={isHome
      // ? 'absolute inset-x-0 top-0 z-40 border-b border-white/15 bg-transparent text-white'
      // ? 'absolute inset-x-0 top-0 z-40 border-b border-white/20 bg-navy-950/75 text-white shadow-sm backdrop-blur-md'
      ? 'absolute inset-x-0 top-0 z-40 bg-gradient-to-b from-navy-950/60 via-navy-950/20 to-transparent text-white'
      : 'sticky top-0 z-40 border-b border-ink-900/5 dark:border-white/10 bg-sand-50/90 dark:bg-navy-950/90 backdrop-blur-sm transition-colors duration-200'
    }>
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        {/* <Link to="/" className="font-display text-xl font-semibold text-teal-900 dark:text-white"> */}
        {/* <Link to="/" className={`font-display text-xl font-semibold ${isHome ? 'text-white' : 'text-teal-900 dark:text-white'}`}> */}
        <Link to="/" className={`font-display text-xl font-semibold ${isHome ? 'text-white drop-shadow-sm' : 'text-teal-900 dark:text-white'}`}>
          Ghum<span className="text-terracotta-500">Antey</span>
        </Link>
        <div className="hidden items-center gap-3 lg:flex">
          {/* Dark / Light Mode Toggle Button */}

        </div>

        <nav className="hidden items-center gap-7 lg:flex">
          {navLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                `text-sm font-medium transition-colors ${
                  isActive
                  //   ? 'text-teal-900 dark:text-white font-semibold'
                  //   : 'text-ink-500 hover:text-teal-900 dark:text-slate-300 dark:hover:text-white'
                    // ? 'text-terracotta-400 font-semibold'
                    // : 'text-white hover:text-terracotta-400'
                    ? 'text-terracotta-400 font-semibold drop-shadow-sm'
                      : 'text-white drop-shadow-sm hover:text-terracotta-400'
                }`
              }
            >
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="hidden items-center gap-3 lg:flex">
          {/* Dark / Light Mode Toggle Button */}
          
          {user ? (
            <>
              {/* <Link to={dashboardPath} className="flex items-center gap-2 text-sm font-medium text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white"> */}
              {/* <Link to={dashboardPath} className={`flex items-center gap-2 text-sm font-medium hover:text-white ${isHome ? 'text-white' : 'text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white'}`}> */}
              {/* <Link to={dashboardPath} className={`flex items-center gap-2 text-sm font-medium ${isHome ? 'text-white hover:text-terracotta-400' : 'text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white'}`}> */}
              <Link to={dashboardPath} className={`flex items-center gap-2 text-sm font-medium ${isHome ? 'text-white drop-shadow-sm hover:text-terracotta-400' : 'text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white'}`}>
                <FaUserCircle size={18} /> {user.fullName.split(' ')[0]}
              </Link>
              <Button variant="outline" size="sm" onClick={handleLogout}>
                Logout
              </Button>
            </>
          ) : (
            <>
              {/* <Link to="/login" className="text-sm font-medium text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white"> */}
              {/* <Link to="/login" className={`text-sm font-medium ${isHome ? 'text-white hover:text-white/80' : 'text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white'}`}> */}
              {/* <Link to="/login" className={`text-sm font-medium ${isHome ? 'text-white hover:text-terracotta-400' : 'text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white'}`}> */}
              <Link to="/login" className={`text-sm font-medium ${isHome ? 'text-white drop-shadow-sm hover:text-terracotta-400' : 'text-ink-700 dark:text-slate-200 hover:text-teal-900 dark:hover:text-white'}`}>
                Login
              </Link>
              <Button size="sm" onClick={() => navigate('/register')}>
                Get started
              </Button>
            </>
          )}
        </div>

        <div className="flex items-center gap-2 lg:hidden">
          {/* Mobile Dark Mode Toggle Button */}
         

          <button
            // className="text-ink-900 dark:text-white"
            // className={isHome ? 'text-white' : 'text-ink-900 dark:text-white'}
            className={isHome ? 'text-white drop-shadow-sm' : 'text-ink-900 dark:text-white'}
            onClick={() => setOpen(!open)}
            aria-label={open ? 'Close menu' : 'Open menu'}
          >
            {open ? <FaTimes size={20} /> : <FaBars size={20} />}
          </button>
        </div>
      </div>

      {open && (
        // <div className="border-t border-ink-900/5 dark:border-white/10 bg-sand-50 dark:bg-navy-950 px-4 py-4 lg:hidden">
        <div className={isHome
          // ? 'border-t border-white/10 bg-navy-950/95 px-4 py-4 text-white shadow-xl backdrop-blur-xl lg:hidden'
          ? 'border-t border-white/15 bg-navy-950 px-4 py-4 text-white shadow-xl backdrop-blur-xl lg:hidden'
          : 'border-t border-ink-900/5 dark:border-white/10 bg-sand-50 dark:bg-navy-950 px-4 py-4 lg:hidden'
        }>
          <nav className="flex flex-col gap-3">
            {navLinks.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                onClick={() => setOpen(false)}
                className={({ isActive }) =>
                  `text-sm font-medium ${
                    isActive
                      // ? 'text-teal-900 dark:text-white font-semibold'
                      // : 'text-ink-700 dark:text-slate-300'
                      ? 'text-terracotta-400 font-semibold'
                      : 'text-white hover:text-terracotta-400'
                  }`
                }
              >
                {link.label}
              </NavLink>
            ))}
            {/* <div className="mt-2 flex flex-col gap-2 border-t border-ink-900/5 dark:border-white/10 pt-3"> */}
            <div className={`mt-2 flex flex-col gap-2 border-t pt-3 ${isHome ? 'border-white/10' : 'border-ink-900/5 dark:border-white/10'}`}>
              {user ? (
                <>
                  {/* <Link to={dashboardPath} onClick={() => setOpen(false)} className="text-sm font-medium text-ink-700 dark:text-slate-200"> */}
                  <Link to={dashboardPath} onClick={() => setOpen(false)} className={`text-sm font-medium ${isHome ? 'text-white' : 'text-ink-700 dark:text-slate-200'}`}>
                    Dashboard
                  </Link>
                  <Button variant="outline" size="sm" onClick={handleLogout}>
                    Logout
                  </Button>
                </>
              ) : (
                <>
                  {/* <Link to="/login" onClick={() => setOpen(false)} className="text-sm font-medium text-ink-700 dark:text-slate-200"> */}
                  <Link to="/login" onClick={() => setOpen(false)} className={`text-sm font-medium ${isHome ? 'text-white' : 'text-ink-700 dark:text-slate-200'}`}>
                    Login
                  </Link>
                  <Button size="sm" onClick={() => { setOpen(false); navigate('/register') }}>
                    Get started
                  </Button>
                  <Link to="/ai-assistant">
                    TripAI Assistant
                  </Link>
                </>
              )}
            </div>
          </nav>
        </div>
      )}
    </header>
  )
}
