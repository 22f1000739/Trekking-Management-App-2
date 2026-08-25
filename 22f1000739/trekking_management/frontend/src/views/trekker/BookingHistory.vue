<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>My Booking History</h2>
      <button class="btn btn-outline-primary" :disabled="exporting" @click="handleExport">
        {{ exporting ? exportStatusLabel : 'Export as CSV' }}
      </button>
    </div>

    <AlertMessage :message="errorMsg" type="error" />
    <AlertMessage :message="successMsg" type="success" />

    <div v-if="readyExportFile" class="alert alert-success d-flex justify-content-between align-items-center">
      <span>Your export is ready!</span>
      <button class="btn btn-sm btn-success" @click="downloadReadyFile">Download CSV</button>
    </div>

    <LoadingSpinner v-if="loading" />
    <div v-if="!loading" class="table-responsive">
      <table class="table table-striped align-middle">
        <thead>
          <tr>
            <th>Trek</th>
            <th>Booking Date</th>
            <th>Status</th>
            <th>Payment</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="b in bookings" :key="b.id">
            <td>{{ b.trek_name }}</td>
            <td>{{ formatDate(b.booking_date) }}</td>
            <td><span class="badge bg-secondary">{{ b.status }}</span></td>
            <td>{{ b.payment_status }}</td>
            <td>
              <button
                v-if="b.status === 'Booked'"
                class="btn btn-sm btn-outline-danger"
                @click="handleCancel(b.id)"
              >
                Cancel
              </button>
            </td>
          </tr>
          <tr v-if="bookings.length === 0">
            <td colspan="5" class="text-center text-muted">
              No bookings yet. <router-link to="/trekker/treks">Browse treks</router-link>.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import trekkerService from '../../services/trekkerService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const bookings = ref([])
const loading = ref(true)
const errorMsg = ref('')
const successMsg = ref('')

const exporting = ref(false)
const exportStatusLabel = ref('Starting export...')
const readyExportFile = ref(null)
let pollInterval = null
let pollAttempts = 0

// Hard cap so polling can NEVER run forever, no matter which part of
// the export pipeline is broken (unreachable broker, worker not
// running, task genuinely stuck, etc.) - 30 attempts * 2s = 60s max.
const MAX_POLL_ATTEMPTS = 30
const POLL_INTERVAL_MS = 2000

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString() : '-'
}

async function loadBookings() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await trekkerService.myBookings()
    bookings.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load bookings.'
  } finally {
    loading.value = false
  }
}

async function handleCancel(bookingId) {
  if (!confirm('Cancel this booking?')) return
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await trekkerService.cancelBooking(bookingId)
    successMsg.value = 'Booking cancelled.'
    loadBookings()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to cancel booking.'
  }
}

// Turns any axios error into one clear, specific message instead of
// a generic fallback - this is what lets the UI tell "timed out",
// "service unavailable", and "normal validation error" apart.
function describeExportError(err) {
  if (err.code === 'ECONNABORTED') {
    return 'The request timed out. Check that the backend server is running and try again.'
  }
  if (err.response?.status === 503) {
    return err.response.data?.error || 'The export service is temporarily unavailable.'
  }
  return err.response?.data?.error || 'Something went wrong. Please try again.'
}

function stopExporting(message, isError) {
  clearInterval(pollInterval)
  pollInterval = null
  exporting.value = false
  if (isError) {
    errorMsg.value = message
  }
}

// Kicks off the Celery export task, then polls every 2s until it's
// done (or until MAX_POLL_ATTEMPTS is hit) - this is what "user-
// triggered async job... send an alert once done" looks like from
// the frontend side.
async function handleExport() {
  errorMsg.value = ''
  successMsg.value = ''
  readyExportFile.value = null
  exporting.value = true
  exportStatusLabel.value = 'Starting export...'
  pollAttempts = 0

  let taskId
  try {
    const res = await trekkerService.exportHistory()
    taskId = res.data.task_id
  } catch (err) {
    // Covers: axios timeout, 503 (Redis/Celery unreachable), and any
    // other error from POST /export-history.
    stopExporting(describeExportError(err), true)
    return
  }

  pollInterval = setInterval(() => pollExportStatus(taskId), POLL_INTERVAL_MS)
}

async function pollExportStatus(taskId) {
  pollAttempts++

  if (pollAttempts > MAX_POLL_ATTEMPTS) {
    stopExporting(
      'Export is taking much longer than expected. Check that the Celery worker is running, then try again.',
      true
    )
    return
  }

  try {
    const statusRes = await trekkerService.exportStatus(taskId)
    const state = statusRes.data.state
    exportStatusLabel.value = `Export: ${state}... (checked ${pollAttempts}/${MAX_POLL_ATTEMPTS})`

    if (state === 'SUCCESS') {
      readyExportFile.value = statusRes.data.result.filename
      stopExporting()
    } else if (state === 'FAILURE') {
      stopExporting(statusRes.data.error || 'Export failed while processing. Please try again.', true)
    }
    // PENDING / STARTED: keep polling, nothing to do here.
    // Note: a 503 (Redis/Celery unreachable) never reaches this try
    // block's success path at all - axios throws for any non-2xx
    // response, so that case is handled entirely in the catch below
    // via describeExportError().
  } catch (err) {
    // Covers: axios timeout on the status check itself, or any other
    // unexpected error while polling.
    stopExporting(describeExportError(err), true)
  }
}

async function downloadReadyFile() {
  try {
    await trekkerService.downloadExport(readyExportFile.value)
  } catch (err) {
    errorMsg.value = 'Failed to download file.'
  }
}

onMounted(loadBookings)
onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
})
</script>
