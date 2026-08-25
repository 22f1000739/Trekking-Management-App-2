import api from './api'

export default {
  dashboard() {
    return api.get('/trekker/dashboard')
  },
  browseTreks(params = {}) {
    return api.get('/trekker/treks', { params })
  },
  trekDetail(id) {
    return api.get(`/trekker/treks/${id}`)
  },
  bookTrek(trekId) {
    return api.post('/trekker/bookings', { trek_id: trekId })
  },
  myBookings() {
    return api.get('/trekker/bookings')
  },
  cancelBooking(id) {
    return api.put(`/trekker/bookings/${id}/cancel`)
  },
  updateProfile(data) {
    return api.put('/trekker/profile', data)
  },
  exportHistory() {
    return api.post('/trekker/export-history')
  },
  exportStatus(taskId) {
    return api.get(`/trekker/export-history/${taskId}`)
  },

  // The backend only checks the Authorization header for the JWT (not
  // a query string), and a plain <a href> link can't send custom
  // headers - so the download has to go through Axios (which attaches
  // the header automatically) as a blob, then get saved via a
  // temporary in-memory link.
  async downloadExport(filename) {
    const response = await api.get(`/trekker/export-history/download/${filename}`, {
      responseType: 'blob',
    })
    const blobUrl = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = blobUrl
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  },
}
