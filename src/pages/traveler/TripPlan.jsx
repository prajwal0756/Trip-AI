import { useEffect, useMemo, useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import {
  FaArrowLeft,
  FaCalendarAlt,
  FaCheckCircle,
  FaMapMarkerAlt,
  FaMinus,
  FaPlus,
  FaPrint,
  FaRoute,
  FaSave,
} from 'react-icons/fa'
import api from '../../api/client'
import { useApp } from '../../context/AppContext'

const STORAGE_PREFIX = 'tripai_trip_plan_v1_'
const DEFAULT_DURATION = 3

function clampDuration(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return DEFAULT_DURATION
  return Math.min(10, Math.max(1, Math.round(number)))
}

function getDestinationName(destination) {
  return (
    destination?.destination_name ||
    destination?.name ||
    'this destination'
  )
}

function getDestinationImage(destination) {
  if (destination?.image_url) return destination.image_url
  if (Array.isArray(destination?.images) && destination.images.length > 0) {
    return destination.images[0]?.image_url || null
  }
  return null
}

function parseList(value) {
  if (!value) return []

  if (Array.isArray(value)) {
    return value
      .map((item) => {
        if (typeof item === 'string') return item.trim()
        return String(item?.activities || item?.activity || '').trim()
      })
      .filter(Boolean)
  }

  return String(value)
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

function getFocusActivities(destination, prefs) {
  const destinationActivities = parseList(destination?.activities)

  if (destinationActivities.length > 0) {
    return destinationActivities
  }

  const preferenceActivities = parseList(prefs?.activities)

  if (preferenceActivities.length > 0) {
    return preferenceActivities
  }

  const travelType = String(
    destination?.travel_type || destination?.category || ''
  ).toLowerCase()

  if (travelType.includes('nature')) {
    return ['Nature walk', 'Village walk', 'Viewpoint visit']
  }

  if (travelType.includes('adventure')) {
    return ['Hiking trail', 'Adventure activity', 'Scenic viewpoint']
  }

  if (travelType.includes('culture')) {
    return ['Local culture walk', 'Temple or heritage visit', 'Local food tasting']
  }

  return ['Explore local sights', 'Try local food', 'Relax and enjoy the views']
}

function buildDays({ destination, duration, prefs }) {
  const name = getDestinationName(destination)
  const district =
    destination?.district ||
    prefs?.district ||
    prefs?.location ||
    'the local area'
  const focusList = getFocusActivities(destination, prefs)

  return Array.from({ length: duration }, (_, index) => {
    const dayNumber = index + 1
    const focus = focusList[index % focusList.length]

    let items = [
      `Start the day with ${focus.toLowerCase()}`,
      `Lunch at a local eatery in ${district}`,
      'Sunset walk and free time to explore',
    ]

    if (dayNumber === 1) {
      items = [
        `Arrive in ${name} and check in to your stay`,
        `Easy walk around ${district} and get your bearings`,
        'Try local food and rest for the next day',
      ]
    } else if (dayNumber === duration && duration > 1) {
      items = [
        `${focus} in the morning`,
        'Visit a nearby viewpoint or local market',
        'Pack up, buy souvenirs, and travel onward',
      ]
    }

    return {
      day: dayNumber,
      title:
        dayNumber === 1
          ? `Arrival and first look at ${name}`
          : `Day ${dayNumber}: ${focus}`,
      items,
    }
  })
}

export default function TripPlan() {
  const [searchParams] = useSearchParams()
  const location = useLocation()
  const { pushToast } = useApp()

  const stateDestination = location.state?.destination || null
  const prefs = location.state?.nlp || null
  const query = location.state?.query || searchParams.get('q') || ''

  const destinationId =
    searchParams.get('destination') ||
    location.state?.destinationId ||
    stateDestination?.destination_id ||
    stateDestination?.id ||
    null

  const [destination, setDestination] = useState(stateDestination)
  const [loading, setLoading] = useState(!stateDestination && Boolean(destinationId))
  const [error, setError] = useState('')

  const initialDuration = clampDuration(
    location.state?.days ||
      prefs?.duration_days ||
      searchParams.get('days') ||
      stateDestination?.average_duration_days ||
      DEFAULT_DURATION
  )

  const [duration, setDuration] = useState(initialDuration)
  const [notesByDay, setNotesByDay] = useState({})
  const [draftLoaded, setDraftLoaded] = useState(false)
  const [savedAt, setSavedAt] = useState(null)

  // Load destination details if the page was opened from a link or refreshed.
  useEffect(() => {
    let active = true

    if (!destinationId) {
      if (!stateDestination) {
        setError('Choose a destination first from the Trip AI Assistant.')
      }
      setLoading(false)
      return
    }

    if (
      stateDestination &&
      String(stateDestination.destination_id || stateDestination.id) ===
        String(destinationId)
    ) {
      setDestination(stateDestination)
      setLoading(false)
      return
    }

    api
      .get(`/destinations/${destinationId}`)
      .then(({ data }) => {
        if (active) {
          setDestination(data)
          setError('')
        }
      })
      .catch((err) => {
        if (!active) return
        console.error('Failed to load trip destination:', err)
        setError(
          err.response?.data?.detail ||
            'Unable to load this destination for your trip plan.'
        )
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [destinationId, stateDestination])

  // Restore a saved draft from this browser, if one exists.
  useEffect(() => {
    if (!destination) return

    const key = `${STORAGE_PREFIX}${destinationId || getDestinationName(destination)}`

    try {
      const raw = localStorage.getItem(key)
      if (raw) {
        const draft = JSON.parse(raw)
        if (draft?.duration) setDuration(clampDuration(draft.duration))
        if (draft?.notes && typeof draft.notes === 'object') {
          setNotesByDay(draft.notes)
        }
        if (draft?.savedAt) setSavedAt(draft.savedAt)
      }
    } catch (err) {
      console.warn('Unable to read saved trip draft:', err)
    } finally {
      setDraftLoaded(true)
    }
  }, [destination, destinationId])

  const name = getDestinationName(destination)
  const district = destination?.district || prefs?.district || prefs?.location || ''
  const province = destination?.province || prefs?.province || ''
  const imageUrl = getDestinationImage(destination)
  const rating = Number(destination?.average_rating || destination?.rating || 0)
  const bestSeason = destination?.best_season || ''
  const difficulty = destination?.difficulty_level || ''
  const dailyBudget = Number(destination?.estimated_budget_npr || 0)
  const estimatedBudget = dailyBudget * duration

  const days = useMemo(
    () => (destination ? buildDays({ destination, duration, prefs }) : []),
    [destination, duration, prefs]
  )

  const backToAssistant = {
    pathname: '/ai-assistant',
    search: query ? `?q=${encodeURIComponent(query)}` : '',
  }

  const handleNoteChange = (day, value) => {
    setNotesByDay((previous) => ({
      ...previous,
      [day]: value,
    }))
    setSavedAt(null)
  }

  const changeDuration = (delta) => {
    setDuration((current) => clampDuration(current + delta))
    setSavedAt(null)
  }

  const handleSave = () => {
    const key = `${STORAGE_PREFIX}${destinationId || name}`
    const savedAtValue = new Date().toISOString()

    try {
      localStorage.setItem(
        key,
        JSON.stringify({
          destinationId,
          duration,
          notes: notesByDay,
          savedAt: savedAtValue,
        })
      )
      setSavedAt(savedAtValue)
      pushToast('Trip plan saved on this device')
    } catch (err) {
      console.error('Failed to save trip plan:', err)
      pushToast('Unable to save trip plan in this browser', 'error')
    }
  }

  const handlePrint = () => {
    window.print()
  }

  if (loading) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="h-8 w-48 animate-pulse rounded bg-sand-200" />
        <div className="mt-6 h-44 animate-pulse rounded-3xl bg-sand-200" />
        <div className="mt-6 grid gap-4 sm:grid-cols-3">
          <div className="h-24 animate-pulse rounded-2xl bg-sand-200" />
          <div className="h-24 animate-pulse rounded-2xl bg-sand-200" />
          <div className="h-24 animate-pulse rounded-2xl bg-sand-200" />
        </div>
      </div>
    )
  }

  if (error || !destination) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-20 text-center sm:px-6">
        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-terracotta-500/10">
          <FaMapMarkerAlt size={24} className="text-terracotta-500" />
        </div>
        <h1 className="mt-5 font-display text-2xl font-semibold text-teal-900">
          No destination selected
        </h1>
        <p className="mt-2 text-sm text-ink-500">
          {error || 'Choose a destination from the Trip AI Assistant to create a plan.'}
        </p>
        <Link
          to={backToAssistant}
          state={query ? { restoreAssistant: true } : undefined}
          className="mt-6 inline-flex items-center gap-2 rounded-xl bg-terracotta-500 px-5 py-3 text-sm font-semibold text-white transition hover:bg-terracotta-600"
        >
          <FaArrowLeft size={12} />
          Back to Trip AI Assistant
        </Link>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-sand-50 pb-16 text-ink-900">
      <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8">
        <Link
          to={backToAssistant}
          state={query ? { restoreAssistant: true } : undefined}
          className="inline-flex items-center gap-2 text-sm font-medium text-ink-500 transition hover:text-terracotta-500"
        >
          <FaArrowLeft size={12} />
          Back to Trip AI Assistant
        </Link>

        {/* Hero */}
        <section className="mt-5 overflow-hidden rounded-3xl border border-ink-900/10 bg-white shadow-sm">
          <div className="relative h-48 sm:h-60">
            {imageUrl ? (
              <img
                src={imageUrl}
                alt={name}
                className="h-full w-full object-cover"
                onError={(event) => {
                  event.currentTarget.style.display = 'none'
                }}
              />
            ) : (
              <div className="flex h-full w-full items-center justify-center bg-gradient-to-br from-[#183344] via-[#102432] to-[#0B1117]" />
            )}
            <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/20 to-transparent" />
            <div className="absolute bottom-0 left-0 right-0 p-6 sm:p-8">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-terracotta-300">
                Trip plan draft
              </p>
              <h1 className="mt-2 font-display text-3xl font-semibold text-white sm:text-4xl">
                Create a trip plan for {name}
              </h1>
              <p className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1 text-sm text-white/85">
                <FaMapMarkerAlt size={12} />
                {[district, province].filter(Boolean).join(', ') || 'Nepal'}
                {rating > 0 && <> · {rating.toFixed(1)} rating</>}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 divide-x divide-y border-t border-ink-900/10 sm:grid-cols-4 sm:divide-y-0">
            <div className="p-4 sm:p-5">
              <p className="text-xs text-ink-500">Duration</p>
              <div className="mt-1.5 flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => changeDuration(-1)}
                  disabled={duration <= 1}
                  aria-label="Remove one day"
                  className="flex h-7 w-7 items-center justify-center rounded-lg border border-ink-900/10 text-ink-700 transition hover:bg-sand-100 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <FaMinus size={10} />
                </button>
                <span className="min-w-[54px] text-center font-semibold text-teal-900">
                  {duration} day{duration === 1 ? '' : 's'}
                </span>
                <button
                  type="button"
                  onClick={() => changeDuration(1)}
                  disabled={duration >= 10}
                  aria-label="Add one day"
                  className="flex h-7 w-7 items-center justify-center rounded-lg border border-ink-900/10 text-ink-700 transition hover:bg-sand-100 disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <FaPlus size={10} />
                </button>
              </div>
            </div>

            <div className="p-4 sm:p-5">
              <p className="text-xs text-ink-500">Rough budget</p>
              <p className="mt-2 font-semibold text-teal-900">
                NPR {estimatedBudget.toLocaleString()}
              </p>
              <p className="mt-1 text-[11px] text-ink-500">
                based on destination data × days
              </p>
            </div>

            <div className="p-4 sm:p-5">
              <p className="text-xs text-ink-500">Best season</p>
              <p className="mt-2 font-semibold text-teal-900">
                {bestSeason || 'Check locally'}
              </p>
            </div>

            <div className="p-4 sm:p-5">
              <p className="text-xs text-ink-500">Difficulty</p>
              <p className="mt-2 font-semibold text-teal-900">
                {difficulty || 'Easy to moderate'}
              </p>
            </div>
          </div>
        </section>

        {query && (
          <div className="mt-5 rounded-2xl border border-terracotta-500/20 bg-terracotta-50 p-4">
            <p className="text-xs font-semibold uppercase tracking-wide text-terracotta-600">
              Your Trip AI Assistant request
            </p>
            <p className="mt-1 text-sm leading-6 text-ink-700">“{query}”</p>
          </div>
        )}

        {/* Day-by-day plan */}
        <section className="mt-8">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-terracotta-500">
                Day by day
              </p>
              <h2 className="mt-1 font-display text-2xl font-semibold text-teal-900">
                Your suggested itinerary
              </h2>
              <p className="mt-1 text-sm text-ink-500">
                A simple starting plan. Adjust the number of days and add your own notes below.
              </p>
            </div>
          </div>

          <div className="mt-5 space-y-4">
            {days.map((day) => (
              <article
                key={day.day}
                className="rounded-2xl border border-ink-900/10 bg-white p-5 shadow-sm sm:p-6"
              >
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div className="flex items-start gap-3">
                    <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-teal-900 text-sm font-semibold text-white">
                      {day.day}
                    </span>
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-wide text-terracotta-500">
                        Day {day.day}
                      </p>
                      <h3 className="mt-0.5 font-display text-lg font-semibold text-teal-900">
                        {day.title}
                      </h3>
                    </div>
                  </div>
                </div>

                <ul className="mt-4 space-y-2">
                  {day.items.map((item) => (
                    <li
                      key={item}
                      className="flex items-start gap-2.5 text-sm leading-6 text-ink-700"
                    >
                      <FaCheckCircle
                        size={13}
                        className="mt-1 shrink-0 text-teal-500"
                      />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>

                <div className="mt-4">
                  <label
                    htmlFor={`day-note-${day.day}`}
                    className="mb-1.5 block text-xs font-medium text-ink-500"
                  >
                    Notes for day {day.day}
                  </label>
                  <textarea
                    id={`day-note-${day.day}`}
                    rows={2}
                    value={notesByDay[day.day] || ''}
                    onChange={(event) =>
                      handleNoteChange(day.day, event.target.value)
                    }
                    placeholder="Add timings, homestay details, or reminders..."
                    className="w-full resize-none rounded-xl border border-ink-900/10 bg-sand-50 px-3 py-2.5 text-sm text-ink-900 outline-none transition focus:border-terracotta-500/50 focus:ring-2 focus:ring-terracotta-500/10 placeholder:text-ink-400"
                  />
                </div>
              </article>
            ))}
          </div>
        </section>

        {/* Actions */}
        <section className="mt-8 rounded-2xl border border-ink-900/10 bg-white p-5 shadow-sm print:hidden">
          <div className="flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center">
            <button
              type="button"
              onClick={handleSave}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-terracotta-500 px-5 py-3 text-sm font-semibold text-white transition hover:bg-terracotta-600"
            >
              <FaSave size={13} />
              Save plan draft
            </button>

            <button
              type="button"
              onClick={handlePrint}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-teal-900/20 px-5 py-3 text-sm font-semibold text-teal-900 transition hover:bg-teal-900/5"
            >
              <FaPrint size={13} />
              Print / Save as PDF
            </button>

            <Link
              to={`/destination/${destinationId || destination.destination_id || destination.id}`}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-teal-900/20 px-5 py-3 text-sm font-semibold text-teal-900 transition hover:bg-teal-900/5"
            >
              <FaRoute size={13} />
              Explore destination
            </Link>

            <Link
              to={backToAssistant}
              state={query ? { restoreAssistant: true } : undefined}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-teal-900/20 px-5 py-3 text-sm font-semibold text-teal-900 transition hover:bg-teal-900/5"
            >
              <FaCalendarAlt size={13} />
              Find more destinations
            </Link>
          </div>

          <p className="mt-3 text-xs leading-5 text-ink-500">
            {savedAt
              ? `Draft saved on this device at ${new Date(savedAt).toLocaleString()}.`
              : 'This draft is kept in this browser. Saving trips to your account and My Trips arrives with the saved-trips update.'}
          </p>
        </section>

        {!draftLoaded && (
          <p className="mt-3 text-xs text-ink-500">Loading saved draft…</p>
        )}
      </div>
    </div>
  )
}
