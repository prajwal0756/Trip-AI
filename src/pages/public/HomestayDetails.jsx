import { useEffect, useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  FaArrowLeft,
  FaBed,
  FaCheckCircle,
  FaHome,
  FaMapMarkerAlt,
  FaUsers,
} from 'react-icons/fa'
import api from '../../api/client'
import { useApp } from '../../context/AppContext'
import StarRating from '../../components/shared/StarRating'

function toList(value) {
  if (Array.isArray(value)) return value.filter(Boolean)
  if (typeof value !== 'string') return []
  return value.split(/[,;|]/).map((item) => item.trim()).filter(Boolean)
}

export default function HomestayDetails() {
  const { id } = useParams()
  const { homestays } = useApp()
  const [homestay, setHomestay] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    const loadHomestay = async () => {
      setLoading(true)
      setError('')

      try {
        const response = await api.get(`/homestays/${encodeURIComponent(id)}`)
        if (active) setHomestay(response.data)
      } catch (requestError) {
        const localHomestay = homestays.find(
          (item) => String(item.homestay_id ?? item.id) === String(id)
        )

        if (active && localHomestay) {
          setHomestay(localHomestay)
        } else if (active) {
          console.error('Failed to load homestay:', requestError)
          setHomestay(null)
          setError(
            requestError.response?.data?.detail ||
              'Unable to load this homestay. Please try again later.'
          )
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    if (id) loadHomestay()

    return () => {
      active = false
    }
  }, [id, homestays])

  const amenities = useMemo(() => toList(homestay?.amenities), [homestay])
  const activities = useMemo(() => toList(homestay?.activities), [homestay])
  const nearbyAttractions = useMemo(
    () => toList(homestay?.nearby_attractions),
    [homestay]
  )

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8" aria-label="Loading homestay details">
        <div className="h-6 w-36 animate-pulse rounded bg-sand-200 dark:bg-white/10" />
        <div className="mt-6 h-[360px] animate-pulse rounded-3xl bg-sand-200 dark:bg-white/10 sm:h-[480px]" />
        <div className="mt-8 h-10 w-2/3 animate-pulse rounded bg-sand-200 dark:bg-white/10" />
        <div className="mt-4 h-24 animate-pulse rounded-2xl bg-sand-200 dark:bg-white/10" />
      </div>
    )
  }

  if (!homestay) {
    return (
      <div className="mx-auto flex min-h-[55vh] max-w-3xl flex-col items-center justify-center px-4 py-16 text-center">
        <FaHome className="text-terracotta-500" size={40} />
        <h1 className="mt-5 font-display text-3xl font-semibold text-[#10263A] dark:text-[#F5F3EE]">
          Homestay not found
        </h1>
        <p className="mt-2 max-w-md text-sm text-ink-500 dark:text-[#AAB5C0]">
          {error || 'We could not find the homestay you are looking for.'}
        </p>
        <Link
          to="/homestays"
          className="mt-6 inline-flex items-center gap-2 rounded-xl bg-terracotta-500 px-5 py-3 text-sm font-medium text-white transition-colors hover:bg-terracotta-600"
        >
          <FaArrowLeft size={12} />
          Browse homestays
        </Link>
      </div>
    )
  }

  const name = homestay.homestay_name || homestay.name || 'Homestay'
  const district = homestay.district || ''
  const province = homestay.province || ''
  const municipality = homestay.municipality || ''
  const address = homestay.address || ''
  const location = [address || municipality || district, province]
    .filter(Boolean)
    .join(', ') || homestay.location || 'Nepal'
  const price = Number(homestay.price_per_night_npr ?? homestay.price ?? 0)
  const rating = Number(homestay.rating ?? homestay.average_rating ?? 0)
  const guests = Number(homestay.max_guests ?? homestay.capacity ?? 0)
  const rooms = Number(homestay.room_count ?? 0)
  const gallery = Array.isArray(homestay.images)
    ? homestay.images
        .map((item) => (typeof item === 'string' ? item : item?.image_url))
        .filter(Boolean)
    : []
  const image =
    homestay.cover_image_url ||
    homestay.image ||
    homestay.image_url ||
    (typeof homestay.images?.[0] === 'string'
      ? homestay.images[0]
      : homestay.images?.[0]?.image_url) ||
    null
  const description =
    homestay.description || 'A welcoming local stay, ready to be discovered.'
  const mealTypes = toList(homestay.meal_types)

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
      <Link
        to="/homestays"
        className="inline-flex items-center gap-2 text-sm font-medium text-ink-500 transition-colors hover:text-terracotta-500 dark:text-[#AAB5C0]"
      >
        <FaArrowLeft size={12} />
        Back to homestays
      </Link>

      <section className="relative mt-5 h-[320px] overflow-hidden rounded-3xl bg-gradient-to-br from-[#12635E] via-[#0D4E4A] to-[#072F2D] sm:h-[460px]">
        {image && (
          <img
            src={image}
            alt={name}
            className="absolute inset-0 h-full w-full object-cover"
          />
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/15 to-transparent" />
        <div className="absolute inset-x-0 bottom-0 p-6 text-white sm:p-10">
          <div className="flex items-center gap-2 text-sm text-white/85">
            <FaMapMarkerAlt className="text-terracotta-300" />
            <span>{location}</span>
          </div>
          <h1 className="mt-3 max-w-4xl font-display text-3xl font-semibold sm:text-5xl">
            {name}
          </h1>
          {homestay.homestay_type && (
            <p className="mt-2 text-sm text-white/80">{homestay.homestay_type}</p>
          )}
        </div>
      </section>

      {gallery.length > 1 && (
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
          {gallery.slice(0, 4).map((photo) => (
            <img
              key={photo}
              src={photo}
              alt={`${name} gallery`}
              loading="lazy"
              className="h-24 w-full rounded-xl object-cover sm:h-28"
            />
          ))}
        </div>
      )}

      <div className="mt-8 grid gap-8 lg:grid-cols-[minmax(0,1fr)_340px]">
        <div className="space-y-8">
          <section className="flex flex-col gap-4 border-b border-navy-900/10 pb-6 dark:border-white/10 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="font-display text-2xl font-semibold text-[#10263A] dark:text-[#F5F3EE]">
                Stay with local hosts
              </h2>
              <p className="mt-1 flex items-center gap-2 text-sm text-ink-500 dark:text-[#AAB5C0]">
                <FaMapMarkerAlt className="text-terracotta-500" />
                {location}
              </p>
            </div>
            {rating > 0 && (
              <StarRating rating={rating} label="imported initial score" />
            )}
          </section>

          <section>
            <h2 className="font-display text-xl font-semibold text-[#10263A] dark:text-[#F5F3EE]">
              About this stay
            </h2>
            <p className="mt-3 whitespace-pre-line text-sm leading-7 text-ink-600 dark:text-[#AAB5C0]">
              {description}
            </p>
          </section>

          <section className="grid gap-3 sm:grid-cols-2">
            {guests > 0 && (
              <div className="flex items-center gap-3 rounded-2xl border border-navy-900/10 bg-white p-4 dark:border-white/10 dark:bg-[#121C27]">
                <FaUsers className="text-terracotta-500" />
                <div>
                  <p className="text-xs text-ink-500 dark:text-[#AAB5C0]">Guest capacity</p>
                  <p className="mt-0.5 text-sm font-medium text-[#10263A] dark:text-[#F5F3EE]">
                    Up to {guests} guest{guests !== 1 ? 's' : ''}
                  </p>
                </div>
              </div>
            )}
            {rooms > 0 && (
              <div className="flex items-center gap-3 rounded-2xl border border-navy-900/10 bg-white p-4 dark:border-white/10 dark:bg-[#121C27]">
                <FaBed className="text-terracotta-500" />
                <div>
                  <p className="text-xs text-ink-500 dark:text-[#AAB5C0]">Rooms</p>
                  <p className="mt-0.5 text-sm font-medium text-[#10263A] dark:text-[#F5F3EE]">
                    {rooms} room{rooms !== 1 ? 's' : ''}
                  </p>
                </div>
              </div>
            )}
            {homestay.meals_available && (
              <div className="flex items-center gap-3 rounded-2xl border border-navy-900/10 bg-white p-4 dark:border-white/10 dark:bg-[#121C27]">
                <FaCheckCircle className="text-terracotta-500" />
                <div>
                  <p className="text-xs text-ink-500 dark:text-[#AAB5C0]">Meals</p>
                  <p className="mt-0.5 text-sm font-medium text-[#10263A] dark:text-[#F5F3EE]">
                    {homestay.meals_available}
                    {mealTypes.length > 0 ? `, ${mealTypes.join(', ')}` : ''}
                  </p>
                </div>
              </div>
            )}
            {homestay.family_friendly && (
              <div className="flex items-center gap-3 rounded-2xl border border-navy-900/10 bg-white p-4 dark:border-white/10 dark:bg-[#121C27]">
                <FaHome className="text-terracotta-500" />
                <div>
                  <p className="text-xs text-ink-500 dark:text-[#AAB5C0]">Family friendly</p>
                  <p className="mt-0.5 text-sm font-medium text-[#10263A] dark:text-[#F5F3EE]">
                    {homestay.family_friendly}
                  </p>
                </div>
              </div>
            )}
          </section>

          {amenities.length > 0 && (
            <section>
              <h2 className="font-display text-xl font-semibold text-[#10263A] dark:text-[#F5F3EE]">
                What this stay offers
              </h2>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {amenities.map((amenity) => (
                  <div
                    key={amenity}
                    className="flex items-center gap-3 text-sm text-ink-600 dark:text-[#AAB5C0]"
                  >
                    <FaCheckCircle className="shrink-0 text-teal-700 dark:text-teal-400" />
                    {amenity}
                  </div>
                ))}
              </div>
            </section>
          )}

          {activities.length > 0 && (
            <section>
              <h2 className="font-display text-xl font-semibold text-[#10263A] dark:text-[#F5F3EE]">
                Things to do
              </h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {activities.map((activity) => (
                  <span
                    key={activity}
                    className="rounded-full bg-sand-200/70 px-3 py-1.5 text-sm text-[#10263A] dark:bg-white/10 dark:text-[#AAB5C0]"
                  >
                    {activity}
                  </span>
                ))}
              </div>
            </section>
          )}

          {nearbyAttractions.length > 0 && (
            <section>
              <h2 className="font-display text-xl font-semibold text-[#10263A] dark:text-[#F5F3EE]">
                Nearby attractions
              </h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {nearbyAttractions.map((attraction) => (
                  <span
                    key={attraction}
                    className="rounded-full border border-navy-900/10 px-3 py-1.5 text-sm text-ink-600 dark:border-white/10 dark:text-[#AAB5C0]"
                  >
                    {attraction}
                  </span>
                ))}
              </div>
            </section>
          )}
        </div>

        <aside className="h-fit rounded-2xl border border-navy-900/10 bg-white p-6 shadow-sm dark:border-white/10 dark:bg-[#121C27] lg:sticky lg:top-6">
          <p className="text-sm text-ink-500 dark:text-[#AAB5C0]">Price per night</p>
          <p className="mt-1 text-2xl font-bold text-[#10263A] dark:text-[#F5F3EE]">
            NPR {price.toLocaleString()}
          </p>
          <div className="mt-5 space-y-3 border-t border-navy-900/10 pt-5 text-sm dark:border-white/10">
            <p className="flex items-start gap-2 text-ink-600 dark:text-[#AAB5C0]">
              <FaMapMarkerAlt className="mt-0.5 shrink-0 text-terracotta-500" />
              {address || municipality || district || homestay.location || 'Nepal'}
            </p>
            {guests > 0 && (
              <p className="flex items-center gap-2 text-ink-600 dark:text-[#AAB5C0]">
                <FaUsers className="shrink-0 text-terracotta-500" />
                Up to {guests} guests
              </p>
            )}
            {homestay.homestay_type && (
              <p className="flex items-center gap-2 text-ink-600 dark:text-[#AAB5C0]">
                <FaHome className="shrink-0 text-terracotta-500" />
                {homestay.homestay_type}
              </p>
            )}
          </div>
          <Link
            to="/homestays"
            className="mt-6 inline-flex w-full items-center justify-center rounded-xl border border-terracotta-500 px-4 py-2.5 text-sm font-medium text-terracotta-600 transition-colors hover:bg-terracotta-500 hover:text-white dark:text-terracotta-400 dark:hover:text-white"
          >
            Explore homestays
          </Link>
        </aside>
      </div>
    </div>
  )
}