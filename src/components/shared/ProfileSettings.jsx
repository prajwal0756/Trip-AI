import { useEffect, useState } from 'react'
import Button from './Button'
import { useAuth } from '../../context/AuthContext'
import { useApp } from '../../context/AppContext'

function getInitials(name) {
  return (name || '?')
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join('')
}

export default function ProfileSettings({ description }) {
  const { user, updateProfile } = useAuth()
  const { pushToast } = useApp()

  const [form, setForm] = useState({
    fullName: user.fullName || '',
    phoneNumber: user.phoneNumber || '',
    avatar: user.avatar || '',
  })
  const [avatarError, setAvatarError] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setForm({
      fullName: user.fullName || '',
      phoneNumber: user.phoneNumber || '',
      avatar: user.avatar || '',
    })
    setAvatarError(false)
  }, [user.fullName, user.phoneNumber, user.avatar])

  const handleChange = (e) => {
    const { name, value } = e.target
    if (name === 'avatar') setAvatarError(false)
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    if (form.fullName.trim().length < 2) {
      setError('Full name must be at least 2 characters.')
      return
    }

    setSaving(true)

    const result = await updateProfile({
      full_name: form.fullName.trim(),
      phone_number: form.phoneNumber.trim() || null,
      profile_image: form.avatar.trim() || null,
    })

    setSaving(false)

    if (!result.success) {
      setError(result.message)
      return
    }

    setAvatarError(false)
    pushToast('Profile updated')
  }

  const avatarUrl = form.avatar.trim()
  const showAvatarImage = avatarUrl && !avatarError

  return (
    <div className="max-w-2xl">
      <h1 className="font-display text-2xl font-medium text-ink-900">Profile &amp; Settings</h1>
      <p className="mt-1 text-sm text-ink-500">{description}</p>

      <div className="mt-6 rounded-2xl bg-white p-6 shadow-sm">
        <div className="flex items-center gap-4">
          {showAvatarImage ? (
            <img
              src={avatarUrl}
              alt={user.fullName}
              onError={() => setAvatarError(true)}
              className="h-20 w-20 rounded-full object-cover"
            />
          ) : (
            <div
              aria-label={`${user.fullName} avatar`}
              className="flex h-20 w-20 items-center justify-center rounded-full bg-teal-900 text-xl font-semibold text-white"
            >
              {getInitials(user.fullName)}
            </div>
          )}
          <div>
            <p className="font-display text-lg font-medium text-ink-900">{user.fullName}</p>
            <p className="text-sm capitalize text-ink-500">
              {user.role}
              {user.joinedDate ? ` · joined ${user.joinedDate}` : ''}
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="mt-6 flex flex-col gap-4">
          <div>
            <label htmlFor="profile-full-name" className="mb-1.5 block text-sm font-medium text-ink-700">
              Full name
            </label>
            <input
              id="profile-full-name"
              name="fullName"
              required
              value={form.fullName}
              onChange={handleChange}
              className="w-full rounded-xl border border-ink-900/10 px-4 py-2.5 text-sm focus:border-teal-500 focus:outline-none"
            />
          </div>

          <div>
            <label htmlFor="profile-email" className="mb-1.5 block text-sm font-medium text-ink-700">
              Email
            </label>
            <input
              id="profile-email"
              type="email"
              name="email"
              value={user.email}
              readOnly
              className="w-full cursor-not-allowed rounded-xl border border-ink-900/10 bg-sand-50 px-4 py-2.5 text-sm text-ink-500 focus:outline-none"
            />
            <p className="mt-1 text-xs text-ink-500">Email cannot be changed yet.</p>
          </div>

          <div>
            <label htmlFor="profile-phone" className="mb-1.5 block text-sm font-medium text-ink-700">
              Phone number
            </label>
            <input
              id="profile-phone"
              type="tel"
              name="phoneNumber"
              value={form.phoneNumber}
              onChange={handleChange}
              placeholder="+977 98XXXXXXXX"
              className="w-full rounded-xl border border-ink-900/10 px-4 py-2.5 text-sm focus:border-teal-500 focus:outline-none"
            />
          </div>

          <div>
            <label htmlFor="profile-avatar" className="mb-1.5 block text-sm font-medium text-ink-700">
              Profile photo URL
            </label>
            <input
              id="profile-avatar"
              type="text"
              inputMode="url"
              name="avatar"
              value={form.avatar}
              onChange={handleChange}
              placeholder="https://example.com/photo.jpg"
              className="w-full rounded-xl border border-ink-900/10 px-4 py-2.5 text-sm focus:border-teal-500 focus:outline-none"
            />
            <p className="mt-1 text-xs text-ink-500">
              Leave empty to use your initials. Photo uploads arrive with the media service.
            </p>
          </div>

          {error && (
            <p role="alert" className="text-sm text-red-500">
              {error}
            </p>
          )}

          <Button type="submit" loading={saving} className="self-start">
            Save changes
          </Button>
        </form>
      </div>
    </div>
  )
}
