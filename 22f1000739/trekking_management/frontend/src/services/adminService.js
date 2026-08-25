import api from './api'

export default {
  dashboard() {
    return api.get('/admin/dashboard')
  },

  // Treks
  listTreks(search = '') {
    return api.get('/admin/treks', { params: search ? { search } : {} })
  },
  getTrek(id) {
    return api.get(`/admin/treks/${id}`)
  },
  createTrek(data) {
    return api.post('/admin/treks', data)
  },
  updateTrek(id, data) {
    return api.put(`/admin/treks/${id}`, data)
  },
  deleteTrek(id) {
    return api.delete(`/admin/treks/${id}`)
  },
  assignStaff(trekId, staffId) {
    return api.put(`/admin/treks/${trekId}/assign-staff`, { staff_id: staffId })
  },

  // Staff
  createStaff(data) {
    return api.post('/admin/staff', data)
  },
  listStaff(search = '') {
    return api.get('/admin/staff', { params: search ? { search } : {} })
  },
  updateStaff(id, data) {
    return api.put(`/admin/staff/${id}`, data)
  },

  // Users
  listUsers(params = {}) {
    return api.get('/admin/users', { params })
  },
  updateUserStatus(id, status) {
    return api.put(`/admin/users/${id}/status`, { status })
  },

  // Bookings
  listBookings() {
    return api.get('/admin/bookings')
  },
}
