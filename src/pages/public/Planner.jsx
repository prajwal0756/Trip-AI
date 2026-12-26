import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import {
  FaCalendarAlt,
  FaCheck,
  FaCheckCircle,
  FaClock,
  FaExclamationTriangle,
  FaMagic,
  FaMapMarkerAlt,
  FaPaperPlane,
  FaPlus,
  FaRedo,
  FaRoute,
  FaStar,
  FaThumbsDown,
  FaThumbsUp,
  FaWallet,
  FaWifi,
} from 'react-icons/fa'
import api from '../../api/client'
import { useApp } from '../../context/AppContext'
import { useAuth } from '../../context/AuthContext'

const PLANNER_STORAGE_KEY = 'tripai_planner_state_v1'

const EXAMPLE_PROMPTS = [
  '3 day cultural trip in Kathmandu Valley under NPR 10000 in October',
  'Family wildlife safari in Chitwan under 10000 for 3 days',
  'Peaceful lake trip near Pokhara for 2 days in October under 8000',
  'Snow mountain view in Langtang in April',
  'Village homestay experience in Gandaki for 2 days in November',
  'October trip to Mustang',
]

function loadSavedPlannerState() {
  try {
    const raw = sessionStorage.getItem(PLANNER_STORAGE_KEY)
    if (!raw) return null
    const saved = JSON.parse(raw)
    if (!saved?.query || !saved?.response) return null
    return saved
  } catch (error) {
    console.warn('Unable to read saved planner state:', error)
    return null
  }
}

function savePlannerState({ query, response }) {
  try {
    sessionStorage.setItem(
      PLANNER_STORAGE_KEY,
      JSON.stringify({ query, response })
    )
  } catch (error) {
    console.warn('Unable to save planner state:', error)
  }
}

function resolveImageUrl(imageUrl) {
  if (!imageUrl) return null
  const value = String(imageUrl).trim()
  if (!value) return null
  if (value.startsWith('http://') || value.startsWith('https://')) {
    return value
  }
  if (value.startsWith('/')) {
    return value
  }
  const baseUrl = (
    import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
  ).replace(/\/$/, '')
  return `${baseUrl}/${value}`
}

function formatNumber(value) {
  return Number(value || 0).toLocaleString()
}

function getTripPlanLink(destination, preferences) {
  const params = new URLSearchParams()
  const duration =
    preferences?.duration_days || destination?.average_duration_days
  if (destination?.destination_id) {
    params.set('destination', String(destination.destination_id))
  }
  if (duration) params.set('days', String(duration))
  const search = params.toString()
  return {
    pathname: '/trip-plan',
    search: search ? `?${search}` : '',
  }
}

export default function Planner() {
  const { user } = useAuth()
  const { pushToast } = useApp()
  const navigate = useNavigate()
  const location = useLocation()
  const [searchParams, setSearchParams] = useSearchParams()

  const [query, setQuery] = useState('')
  const [response, setResponse] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [lastSubmittedQuery, setLastSubmittedQuery] = useState('')
  const [isOffline, setIsOffline] = useState(
    typeof navigator !== 'undefined' ? !navigator.onLine : false
  )
  const [feedback, setFeedback] = useState(null)
  const [feedbackSaving, setFeedbackSaving] = useState(false)
  const [addingId, setAddingId] = useState(null)
  const [addedIds, setAddedIds] = useState({})

  const textareaRef = useRef(null)
  const initializedRef = useRef(false)

  const submitQuery = async (rawQuery) => {
    const trimmed = String(rawQuery ?? '').trim()

    if (!trimmed) {
      setError('Please describe your trip before searching.')
      setResponse(null)
      textareaRef.current?.focus()
      return
    }

    if (loading) return

    if (!navigator.onLine) {
      setIsOffline(true)
      setQuery(trimmed)
      setLastSubmittedQuery(trimmed)
      setError(
        'You appear to be offline. Check your internet connection, then try again.'
      )
      return
    }

    setQuery(trimmed)
    setLastSubmittedQuery(trimmed)
    setLoading(true)
    setError('')
    setFeedback(null)

    try {
      setSearchParams({ q: trimmed }, { replace: true })
    } catch (error) {
      console.warn('Unable to update planner URL:', error)
    }

    try {
      const result = await api.post('/ai/planner', {
        query: trimmed,
        top_k: 6,
      })
      const data = result.data || null
      setResponse(data)
      savePlannerState({ query: trimmed, response: data })
    } catch (requestError) {
      console.error('Planner request failed:', requestError)
      setResponse(null)

      if (!requestError.response) {
        setError(
          'Unable to reach the planner right now. You may be offline or the server is unavailable. Check your connection and try again.'
        )
      } else {
        const detail = requestError.response?.data?.detail
        const message =
          typeof detail === 'string'
            ? detail
            : Array.isArray(detail)
              ? detail[0]?.msg
              : ''
        setError(
          message ||
            'The planner could not answer right now. Please try again in a moment.'
        )
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (initializedRef.current) return
    initializedRef.current = true

    const initialQuery = (searchParams.get('q') || '').trim()
    const saved = loadSavedPlannerState()
    const restoreRequested = location.state?.restorePlanner === true

    if (
      saved &&
      (restoreRequested || (initialQuery && saved.query === initialQuery))
    ) {
      setQuery(saved.query)
      setResponse(saved.response)
      setLastSubmittedQuery(saved.query)
      return
    }

    if (initialQuery) {
      submitQuery(initialQuery)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    const handleOnline = () => setIsOffline(false)
    const handleOffline = () => setIsOffline(true)
    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)
    return () => {
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
    }
  }, [])

  const handleSubmit = (event) => {
    event.preventDefault()
    submitQuery(query)
  }

  const handlePromptKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      event.currentTarget.form?.requestSubmit()
    }
  }

  const handleExample = (example) => {
    setQuery(example)
    setError('')
    textareaRef.current?.focus()
  }

  const handleRetry = () => {
    submitQuery(query.trim() || lastSubmittedQuery)
  }

  const handleFeedback = async (value) => {
    if (!response?.log_id || feedbackSaving || feedback) return
    setFeedbackSaving(true)
    try {
      await api.post('/ai/planner/feedback', {
        log_id: response.log_id,
        feedback: value,
      })
      setFeedback(value)
      pushToast('Thanks for your feedback.')
    } catch (requestError) {
      console.error('Unable to save planner feedback:', requestError)
      pushToast('Unable to save feedback right now.', 'danger')
    } finally {
      setFeedbackSaving(false)
    }
  }

  const handleAddToTrip = async (destination) => {
    if (!user) {
      pushToast('Log in to save this destination to your trip.')
      navigate('/login', { state: { from: location } })
      return
    }

    const destinationId = destination.destination_id
    if (addingId === destinationId) return

    setAddingId(destinationId)
    try {
      const result = await api.post('/ai/planner/add-to-trip', {
        destination_id: destinationId,
      })
      setAddedIds((current) => ({ ...current, [destinationId]: true }))
      pushToast(result.data?.message || 'Added to your trip.')
    } catch (requestError) {
      if (requestError.response?.status === 401) {
        navigate('/login', { state: { from: location } })
        return
      }
      console.error('Unable to add destination to trip:', requestError)
      pushToast(
        requestError.response?.data?.detail ||
          'Unable to add this destination to your trip.',
        'danger'
      )
    } finally {
      setAddingId(null)
    }
  }

  const results = Array.isArray(response?.results) ? response.results : []
  const preferences = response?.preferences || null
  const hasResults = results.length > 0

  return (
    <div className="min-h-screen bg-[#F7F4EE] pb-16 text-ink-900 transition-colors duration-200 dark:bg-[#0B1117]">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
        {/* Hero */}
        <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#102D3B] via-navy-900 to-navy-950 px-5 py-10 text-white shadow-xl sm:px-10 sm:py-12">
          <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-terracotta-500/20 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-24 left-10 h-64 w-64 rounded-full bg-teal-500/20 blur-3xl" />

          <div className="relative mx-auto max-w-3xl text-center">
            <p className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3.5 py-1.5 text-xs font-medium text-white/90 backdrop-blur-md">
              <FaMagic size={12} className="text-terracotta-400" />
              GhumAntey AI Planner
            </p>
            <h1 className="mt-4 font-display text-3xl font-semibold leading-tight tracking-tight sm:text-5xl">
              Plan your Nepal trip in your own words
            </h1>
            <p className="mx-auto mt-4 max-w-2xl text-sm leading-7 text-sand-100/90 sm:text-base">
              Tell us your budget, trip length, travel style, region, activities,
              or month. No login needed to explore recommendations.
            </p>
          </div>
        </section>

        {/* Search form */}
        <section className="relative z-10 mx-auto -mt-6 max-w-4xl px-1 sm:-mt-8">
          <form
            onSubmit={handleSubmit}
            className="rounded-2xl border border-ink-900/10 bg-white p-3 shadow-xl dark:border-white/10 dark:bg-[#121C27] sm:p-4"
          >
            <label htmlFor="planner-query" className="sr-only">
              Describe your trip
            </label>
            <textarea
              id="planner-query"
              ref={textareaRef}
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              onKeyDown={handlePromptKeyDown}
              disabled={loading}
              rows={4}
              maxLength={500}
              placeholder="Example: 3 day cultural trip in Kathmandu Valley under NPR 10000 in October"
              className="w-full resize-none rounded-xl border border-ink-900/10 bg-sand-50 px-4 py-3 text-base leading-7 text-ink-900 outline-none transition placeholder:text-ink-400 focus:border-terracotta-500/60 focus:ring-2 focus:ring-terracotta-500/10 disabled:opacity-60 dark:border-white/10 dark:bg-[#0B1117] dark:text-white"
            />

            <div className="mt-3 flex flex-col gap-3 border-t border-ink-900/10 pt-3 dark:border-white/10 sm:flex-row sm:items-center sm:justify-between">
              <p className="px-1 text-xs leading-5 text-ink-500 dark:text-[#94A3B8]">
                Press Enter to search · Shift + Enter for a new line ·{' '}
                {query.length}/500
              </p>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                {query && !loading && (
                  <button
                    type="button"
                    onClick={() => {
                      setQuery('')
                      setError('')
                      textareaRef.current?.focus()
                    }}
                    className="rounded-xl border border-ink-900/10 px-4 py-2.5 text-sm font-medium text-ink-700 transition hover:bg-sand-100 dark:border-white/10 dark:text-[#CBD5E1] dark:hover:bg-white/5"
                  >
                    Clear
                  </button>
                )}
                <button
                  type="submit"
                  disabled={!query.trim() || loading}
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-terracotta-500 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-terracotta-600 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {loading ? (
                    <>
                      <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                      Finding destinations...
                    </>
                  ) : (
                    <>
                      <FaPaperPlane size={12} />
                      Find destinations
                    </>
                  )}
                </button>
              </div>
            </div>
          </form>

          {/* Example prompts */}
          <div className="mt-4">
            <p className="text-center text-xs font-medium uppercase tracking-wide text-ink-500 dark:text-[#94A3B8]">
              Try an example — click to fill the box
            </p>
            <div className="mt-3 flex flex-wrap justify-center gap-2">
              {EXAMPLE_PROMPTS.map((example) => (
                <button
                  key={example}
                  type="button"
                  onClick={() => handleExample(example)}
                  disabled={loading}
                  className="rounded-full border border-ink-900/10 bg-white px-3.5 py-2 text-left text-xs font-medium text-ink-600 shadow-sm transition hover:border-terracotta-500/40 hover:bg-terracotta-50 hover:text-teal-900 disabled:cursor-not-allowed disabled:opacity-50 dark:border-white/10 dark:bg-[#121C27] dark:text-[#CBD5E1] dark:hover:border-terracotta-500/40 dark:hover:bg-white/5"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        </section>

        {/* Offline banner */}
        {isOffline && (
          <div
            role="status"
            className="mx-auto mt-6 flex max-w-4xl items-start gap-3 rounded-2xl border border-amber-300/60 bg-amber-50 px-4 py-3 text-sm text-amber-900 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-200"
          >
            <FaWifi size={14} className="mt-1 shrink-0" />
            <p>
              You are offline. New searches need an internet connection. Your
              current results stay visible until you search again.
            </p>
          </div>
        )}

        {/* Loading state */}
        {loading && (
          <section
            aria-busy="true"
            aria-live="polite"
            className="mx-auto mt-8 max-w-4xl"
          >
            <div className="flex items-center justify-center gap-2 text-sm font-medium text-teal-900 dark:text-teal-300">
              <span className="h-4 w-4 animate-spin rounded-full border-2 border-terracotta-500/30 border-t-terracotta-500" />
              Finding destinations that match your trip...
            </div>
            <div className="mt-5 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {[0, 1, 2].map((item) => (
                <div
                  key={item}
                  className="overflow-hidden rounded-2xl border border-ink-900/10 bg-white shadow-sm dark:border-white/10 dark:bg-[#121C27]"
                >
                  <div className="h-40 animate-pulse bg-sand-200 dark:bg-white/10" />
                  <div className="space-y-3 p-5">
                    <div className="h-4 w-2/3 animate-pulse rounded bg-sand-200 dark:bg-white/10" />
                    <div className="h-3 w-1/2 animate-pulse rounded bg-sand-200 dark:bg-white/10" />
                    <div className="h-3 w-full animate-pulse rounded bg-sand-200 dark:bg-white/10" />
                    <div className="h-20 w-full animate-pulse rounded-xl bg-sand-100 dark:bg-white/5" />
                    <div className="h-10 w-full animate-pulse rounded-xl bg-sand-200 dark:bg-white/10" />
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Error state */}
        {!loading && error && (
          <section
            role="alert"
            className="mx-auto mt-8 max-w-3xl rounded-2xl border border-red-200 bg-white p-6 text-center shadow-sm dark:border-red-500/30 dark:bg-[#121C27] sm:p-8"
          >
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-red-50 text-red-600 dark:bg-red-500/10 dark:text-red-400">
              {error.toLowerCase().includes('offline') ||
              error.toLowerCase().includes('reach') ? (
                <FaWifi size={18} />
              ) : (
                <FaExclamationTriangle size={18} />
              )}
            </div>
            <h2 className="mt-4 font-display text-xl font-semibold text-teal-900 dark:text-white">
              {error.toLowerCase().includes('offline') ||
              error.toLowerCase().includes('reach')
                ? 'Connection problem'
                : 'We could not load recommendations'}
            </h2>
            <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-ink-500 dark:text-[#94A3B8]">
              {error}
            </p>
            <div className="mt-5 flex flex-col justify-center gap-2 sm:flex-row">
              <button
                type="button"
                onClick={handleRetry}
                disabled={!lastSubmittedQuery && !query.trim()}
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-terracotta-500 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-terracotta-600 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <FaRedo size={12} />
                Try again
              </button>
              <button
                type="button"
                onClick={() => {
                  setError('')
                  textareaRef.current?.focus()
                }}
                className="inline-flex items-center justify-center rounded-xl border border-teal-900/20 px-5 py-2.5 text-sm font-semibold text-teal-900 transition hover:bg-teal-900/5 dark:border-white/15 dark:text-white dark:hover:bg-white/5"
              >
                Edit my query
              </button>
            </div>
          </section>
        )}

        {/* Responses and results */}
        {!loading && !error && response && (
          <section className="mt-8">
            {/* Response summary */}
            <div className="rounded-2xl border border-ink-900/10 bg-white p-5 shadow-sm dark:border-white/10 dark:bg-[#121C27] sm:p-6">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div className="flex items-start gap-3">
                  <div className="mt-0.5 flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-terracotta-500/10 text-terracotta-500">
                    <FaMagic size={15} />
                  </div>
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wide text-terracotta-500">
                      {response.response_type === 'popular_fallback'
                        ? 'Popular picks'
                        : response.response_type === 'no_matches'
                          ? 'No exact matches'
                          : response.response_type === 'empty_query'
                            ? 'Trip planner'
                            : 'Planner results'}
                    </p>
                    <h2 className="mt-1 font-display text-xl font-semibold text-teal-900 dark:text-white sm:text-2xl">
                      {response.message}
                    </h2>
                    {response.query && (
                      <p className="mt-2 break-words text-sm text-ink-500 dark:text-[#94A3B8]">
                        Query: “{response.query}”
                      </p>
                    )}
                  </div>
                </div>
                {response.model_version && (
                  <span className="w-fit shrink-0 rounded-full border border-ink-900/10 bg-sand-50 px-3 py-1.5 text-[11px] font-medium text-ink-500 dark:border-white/10 dark:bg-white/5 dark:text-[#94A3B8]">
                    {Math.round(Number(response.latency_ms || 0))} ms
                  </span>
                )}
              </div>

              <PreferenceSummary preferences={preferences} />

              {hasResults && (
                <div className="mt-5 flex flex-col gap-3 border-t border-ink-900/10 pt-4 dark:border-white/10 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-sm font-medium text-ink-600 dark:text-[#CBD5E1]">
                    {results.length} destination
                    {results.length === 1 ? '' : 's'} ranked for your request
                  </p>
                  {feedback ? (
                    <p className="inline-flex items-center gap-2 text-sm font-medium text-teal-700 dark:text-teal-300">
                      <FaCheckCircle size={13} />
                      Thanks for your feedback.
                    </p>
                  ) : response.log_id ? (
                    <p className="text-xs text-ink-500 dark:text-[#94A3B8]">
                      Give feedback on any card below to help improve matches.
                    </p>
                  ) : null}
                </div>
              )}
            </div>

            {hasResults && (
              <>
                <div className="mt-6 flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-terracotta-500">
                      Recommended for you
                    </p>
                    <h2 className="mt-1 font-display text-2xl font-semibold text-teal-900 dark:text-white">
                      Places that fit your trip
                    </h2>
                  </div>
                  <p className="text-xs text-ink-500 dark:text-[#94A3B8]">
                    Based on budget, duration, style, season, and activities.
                  </p>
                </div>

                <div className="mt-5 grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3">
                  {results.map((destination) => (
                    <PlannerResultCard
                      key={destination.destination_id}
                      destination={destination}
                      preferences={preferences}
                      query={response.query}
                      isLoggedIn={Boolean(user)}
                      isAdding={addingId === destination.destination_id}
                      isAdded={Boolean(addedIds[destination.destination_id])}
                      onAddToTrip={() => handleAddToTrip(destination)}
                      feedback={feedback}
                      feedbackSaving={feedbackSaving}
                      canGiveFeedback={Boolean(response.log_id)}
                      onFeedback={handleFeedback}
                    />
                  ))}
                </div>
              </>
            )}

            {!hasResults && (
              <div className="mt-5 rounded-2xl border border-dashed border-ink-900/15 bg-white/70 p-5 text-center dark:border-white/15 dark:bg-white/5">
                <p className="text-sm font-medium text-teal-900 dark:text-white">
                  Want different results?
                </p>
                <p className="mx-auto mt-1 max-w-xl text-sm leading-6 text-ink-500 dark:text-[#94A3B8]">
                  Try a larger budget or longer trip, a wider region, or remove
                  one constraint. Click an example above to try a different
                  search.
                </p>
              </div>
            )}
          </section>
        )}

        {/* Initial empty state */}
        {!loading && !error && !response && (
          <section className="mx-auto mt-10 max-w-5xl">
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              {[
                {
                  step: '1',
                  title: 'Describe your trip',
                  text: 'Use plain language — a destination, month, budget, trip length, or activity.',
                },
                {
                  step: '2',
                  title: 'See matched destinations',
                  text: 'Every result shows an image, budget, rating, and the reasons it was chosen.',
                },
                {
                  step: '3',
                  title: 'Save to your trip',
                  text: 'Log in to add a destination to your trip and give quick feedback.',
                },
              ].map((item) => (
                <div
                  key={item.step}
                  className="rounded-2xl border border-ink-900/10 bg-white p-5 shadow-sm dark:border-white/10 dark:bg-[#121C27]"
                >
                  <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-teal-50 text-sm font-semibold text-teal-700 dark:bg-white/10 dark:text-teal-300">
                    {item.step}
                  </span>
                  <h3 className="mt-3 font-display text-base font-semibold text-teal-900 dark:text-white">
                    {item.title}
                  </h3>
                  <p className="mt-1.5 text-sm leading-6 text-ink-500 dark:text-[#94A3B8]">
                    {item.text}
                  </p>
                </div>
              ))}
            </div>

            <PlannerDisclaimer />
          </section>
        )}
      </div>
    </div>
  )
}

function PlannerDisclaimer() {
  return (
    <p className="mx-auto mt-6 max-w-2xl text-center text-xs leading-5 text-ink-500 dark:text-[#94A3B8]">
      Recommendations are generated from the real destination database using the
      local GhumAntey planner. They are a planning starting point, not a
      confirmed booking.
    </p>
  )
}

function PreferenceSummary({ preferences }) {
  if (!preferences) return null

  const pills = []

  if (preferences.region) {
    pills.push({
      key: 'region',
      icon: <FaMapMarkerAlt size={10} />,
      label: preferences.region,
    })
  }
  if (preferences.duration_days) {
    pills.push({
      key: 'duration',
      icon: <FaCalendarAlt size={10} />,
      label: `${preferences.duration_days} day${
        Number(preferences.duration_days) === 1 ? '' : 's'
      }`,
    })
  }
  if (preferences.budget_npr) {
    pills.push({
      key: 'budget',
      icon: <FaWallet size={10} />,
      label: `Up to NPR ${formatNumber(preferences.budget_npr)}`,
    })
  }
  if (preferences.month_name) {
    pills.push({
      key: 'month',
      icon: <FaClock size={10} />,
      label: preferences.month_name,
    })
  }
  ;(preferences.style || []).forEach((style) => {
    pills.push({
      key: `style-${style}`,
      icon: <FaMagic size={10} />,
      label: style,
    })
  })
  ;(preferences.activities || []).forEach((activity) => {
    pills.push({
      key: `activity-${activity}`,
      icon: <FaCheckCircle size={10} />,
      label: activity,
    })
  })

  if (pills.length === 0) return null

  return (
    <div className="mt-4 flex flex-wrap items-center gap-2">
      <span className="text-xs font-medium text-ink-500 dark:text-[#94A3B8]">
        We understood:
      </span>
      {pills.map((pill) => (
        <span
          key={pill.key}
          className="inline-flex items-center gap-1.5 rounded-lg border border-ink-900/10 bg-sand-50 px-2.5 py-1.5 text-xs font-medium capitalize text-teal-900 dark:border-white/10 dark:bg-white/5 dark:text-white"
        >
          {pill.icon}
          {pill.label}
        </span>
      ))}
    </div>
  )
}

function PlannerResultCard({
  destination,
  preferences,
  query,
  isLoggedIn,
  isAdding,
  isAdded,
  onAddToTrip,
  feedback,
  feedbackSaving,
  canGiveFeedback,
  onFeedback,
}) {
  const imageUrl = resolveImageUrl(destination.image_url)
  const rating = Number(destination.average_rating || 0)
  const budget = Number(destination.estimated_budget_npr || 0)
  const reasons = Array.isArray(destination.reasons)
    ? destination.reasons
    : []
  const activities = Array.isArray(destination.activities)
    ? destination.activities
    : []
  const locationText = [destination.district, destination.province]
    .filter(Boolean)
    .join(', ')

  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-2xl border border-ink-900/10 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:border-terracotta-400/40 hover:shadow-lg dark:border-white/10 dark:bg-[#121C27]">
      {/* Image */}
      <div className="relative h-44 overflow-hidden bg-gradient-to-br from-[#183344] via-[#102432] to-[#0B1117] sm:h-48">
        {imageUrl ? (
          <img
            src={imageUrl}
            alt={destination.destination_name}
            loading="lazy"
            onError={(event) => {
              event.currentTarget.onerror = null
              event.currentTarget.style.display = 'none'
            }}
            className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-[1.025]"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center p-6">
            <div className="text-center">
              <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10 text-terracotta-400">
                <FaMapMarkerAlt size={18} />
              </div>
              <p className="mt-3 font-display text-lg font-semibold text-white">
                {destination.destination_name}
              </p>
              <p className="mt-1 text-xs text-slate-300">
                {locationText || 'Nepal'}
              </p>
            </div>
          </div>
        )}

        {imageUrl && (
          <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/70 via-black/10 to-transparent" />
        )}

        {rating > 0 && (
          <span
            title="Imported initial score"
            aria-label={`Initial rating ${rating.toFixed(1)} out of 5`}
            className="absolute right-3 top-3 inline-flex items-center gap-1.5 rounded-full bg-white/95 px-2.5 py-1.5 text-xs font-semibold text-teal-900 shadow-sm backdrop-blur"
          >
            <FaStar size={11} className="text-amber-500" />
            {rating.toFixed(1)}
          </span>
        )}

        {locationText && (
          <div className="absolute bottom-3 left-3 right-3 flex items-center gap-1.5 text-xs font-medium text-white drop-shadow-sm">
            <FaMapMarkerAlt size={11} className="shrink-0 text-terracotta-300" />
            <span className="truncate">{locationText}</span>
          </div>
        )}
      </div>

      {/* Content */}
      <div className="flex flex-1 flex-col p-5">
        <div>
          <div className="flex items-start justify-between gap-3">
            <h3 className="font-display text-lg font-semibold leading-tight text-teal-900 dark:text-white">
              {destination.destination_name}
            </h3>
          </div>

          {destination.description && (
            <p className="mt-2 line-clamp-2 text-sm leading-6 text-ink-500 dark:text-[#94A3B8]">
              {destination.description}
            </p>
          )}
        </div>

        {/* Facts */}
        <div className="mt-4 flex flex-wrap gap-2">
          {budget > 0 && (
            <span className="inline-flex items-center gap-1.5 rounded-lg bg-sand-100 px-2.5 py-1.5 text-xs font-medium text-ink-600 dark:bg-white/5 dark:text-[#CBD5E1]">
              <FaWallet size={10} className="text-teal-600 dark:text-teal-400" />
              NPR {formatNumber(budget)}
            </span>
          )}
          {destination.average_duration_days && (
            <span className="inline-flex items-center gap-1.5 rounded-lg bg-sand-100 px-2.5 py-1.5 text-xs font-medium text-ink-600 dark:bg-white/5 dark:text-[#CBD5E1]">
              <FaCalendarAlt
                size={10}
                className="text-teal-600 dark:text-teal-400"
              />
              {destination.average_duration_days} day
              {Number(destination.average_duration_days) === 1 ? '' : 's'}
            </span>
          )}
          {destination.best_season && (
            <span className="inline-flex items-center gap-1.5 rounded-lg bg-sand-100 px-2.5 py-1.5 text-xs font-medium text-ink-600 dark:bg-white/5 dark:text-[#CBD5E1]">
              <FaClock size={10} className="text-teal-600 dark:text-teal-400" />
              {destination.best_season}
            </span>
          )}
        </div>

        {/* Reasons */}
        {reasons.length > 0 && (
          <div className="mt-4 rounded-xl border border-terracotta-500/20 bg-terracotta-50/70 p-3.5 dark:border-terracotta-500/25 dark:bg-terracotta-500/10">
            <p className="text-[11px] font-semibold uppercase tracking-wide text-terracotta-700 dark:text-terracotta-300">
              Why this match
            </p>
            <ul className="mt-2 space-y-1.5">
              {reasons.slice(0, 4).map((reason) => (
                <li
                  key={reason}
                  className="flex items-start gap-2 text-xs leading-5 text-ink-700 dark:text-[#CBD5E1]"
                >
                  <FaCheck
                    size={9}
                    className="mt-1.5 shrink-0 text-teal-600 dark:text-teal-400"
                  />
                  <span>{reason}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Activities */}
        {activities.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {activities.slice(0, 4).map((activity) => (
              <span
                key={activity}
                className="rounded-md bg-teal-50 px-2 py-1 text-[11px] font-medium text-teal-800 dark:bg-white/5 dark:text-teal-300"
              >
                {activity}
              </span>
            ))}
          </div>
        )}

        {/* Actions */}
        <div className="mt-auto pt-5">
          <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <button
              type="button"
              onClick={onAddToTrip}
              disabled={isAdding || (isLoggedIn && isAdded)}
              aria-label={
                isLoggedIn
                  ? `Add ${destination.destination_name} to your trip`
                  : `Log in to add ${destination.destination_name} to your trip`
              }
              className={`inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition disabled:cursor-not-allowed ${
                isLoggedIn && isAdded
                  ? 'border border-teal-600/20 bg-teal-50 text-teal-800 dark:border-teal-400/25 dark:bg-teal-500/10 dark:text-teal-300'
                  : 'bg-terracotta-500 text-white hover:bg-terracotta-600'
              }`}
            >
              {isAdding ? (
                <>
                  <span className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                  Adding...
                </>
              ) : isLoggedIn && isAdded ? (
                <>
                  <FaCheck size={11} />
                  In your trip
                </>
              ) : (
                <>
                  <FaPlus size={11} />
                  {isLoggedIn ? 'Add to trip' : 'Log in to add'}
                </>
              )}
            </button>

            <Link
              to={`/destination/${destination.destination_id}`}
              className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-teal-900/20 px-4 py-2.5 text-sm font-semibold text-teal-900 transition hover:bg-teal-900/5 dark:border-white/15 dark:text-white dark:hover:bg-white/5"
            >
              View details
            </Link>
          </div>

          <Link
            to={getTripPlanLink(destination, preferences)}
            state={{
              destinationId: destination.destination_id,
              destination,
              nlp: preferences,
              query,
            }}
            className="mt-2 inline-flex w-full items-center justify-center gap-1.5 rounded-xl px-4 py-2 text-xs font-semibold text-teal-700 transition hover:bg-teal-50 dark:text-teal-300 dark:hover:bg-white/5"
          >
            <FaRoute size={11} />
            Open day-by-day draft
          </Link>

          {/* Feedback */}
          {canGiveFeedback && (
            <div className="mt-4 flex flex-col gap-2 border-t border-ink-900/10 pt-3 dark:border-white/10 sm:flex-row sm:items-center sm:justify-between">
              {feedback ? (
                <p className="inline-flex items-center gap-1.5 text-xs font-medium text-teal-700 dark:text-teal-300">
                  <FaCheckCircle size={11} />
                  Feedback saved
                </p>
              ) : (
                <>
                  <span className="text-xs text-ink-500 dark:text-[#94A3B8]">
                    Was this match helpful?
                  </span>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => onFeedback('helpful')}
                      disabled={feedbackSaving}
                      aria-label={`Mark ${destination.destination_name} as helpful`}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-ink-900/10 px-2.5 py-1.5 text-xs font-medium text-teal-800 transition hover:border-teal-600/30 hover:bg-teal-50 disabled:cursor-not-allowed disabled:opacity-50 dark:border-white/10 dark:text-teal-300 dark:hover:bg-white/5"
                    >
                      <FaThumbsUp size={10} />
                      Yes
                    </button>
                    <button
                      type="button"
                      onClick={() => onFeedback('not_helpful')}
                      disabled={feedbackSaving}
                      aria-label={`Mark ${destination.destination_name} as not helpful`}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-ink-900/10 px-2.5 py-1.5 text-xs font-medium text-ink-600 transition hover:border-terracotta-500/30 hover:bg-terracotta-50 disabled:cursor-not-allowed disabled:opacity-50 dark:border-white/10 dark:text-[#CBD5E1] dark:hover:bg-white/5"
                    >
                      <FaThumbsDown size={10} />
                      No
                    </button>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </article>
  )
}
