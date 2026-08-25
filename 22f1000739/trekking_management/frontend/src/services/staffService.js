import api from './api'

export default {
  dashboard() {
    return api.get('/staff/dashboard')
  },
  listMyTreks() {
    return api.get('/staff/treks')
  },
  getTrek(id) {
    return api.get(`/staff/treks/${id}`)
  },
  updateTrek(id, data) {
    return api.put(`/staff/treks/${id}`, data)
  },
  viewParticipants(trekId) {
    return api.get(`/staff/treks/${trekId}/participants`)
  },
  updateBookingStatus(bookingId, status) {
    return api.put(`/staff/bookings/${bookingId}/status`, { status })
  },
}
