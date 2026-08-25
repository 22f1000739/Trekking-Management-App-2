<template>
  <div>
    <LoadingSpinner v-if="loading" />
    <AlertMessage :message="errorMsg" type="error" />
    <AlertMessage :message="successMsg" type="success" />

    <template v-if="!loading && trek">
      <h2 class="mb-3">{{ trek.name }}</h2>
      <p class="text-muted">
        {{ trek.location }} &middot; {{ trek.difficulty }} &middot; {{ trek.duration_days }} day(s)
        &middot; {{ trek.start_date }} &rarr; {{ trek.end_date }}
      </p>

      <div class="card shadow-sm mb-4" style="max-width: 500px;">
        <div class="card-header">Update Trek</div>
        <div class="card-body">
          <form @submit.prevent="handleUpdate" novalidate>
            <div class="mb-3">
              <label class="form-label">Available Slots</label>
              <input v-model.number="form.available_slots" type="number" min="0" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label">Status</label>
              <select v-model="form.status" class="form-select">
                <option value="Open">Open (trek is running / accepting bookings)</option>
                <option value="Closed">Closed (no more bookings)</option>
                <option value="Completed">Completed (trek has finished)</option>
              </select>
            </div>
            <button type="submit" class="btn btn-primary" :disabled="saving">
              {{ saving ? 'Saving...' : 'Save Changes' }}
            </button>
          </form>
        </div>
      </div>

      <h5>Registered Participants</h5>
      <div class="table-responsive">
        <table class="table table-striped align-middle">
          <thead>
            <tr>
              <th>Trekker</th>
              <th>Booking Date</th>
              <th>Status</th>
              <th>Payment</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="b in participants" :key="b.id">
              <td>{{ b.user_name }}</td>
              <td>{{ formatDate(b.booking_date) }}</td>
              <td><span class="badge bg-secondary">{{ b.status }}</span></td>
              <td>{{ b.payment_status }}</td>
              <td>
                <select
                  class="form-select form-select-sm"
                  style="width: auto; display: inline-block;"
                  :value="b.status"
                  @change="onBookingStatusChange(b.id, $event.target.value)"
                >
                  <option value="Booked">Booked</option>
                  <option value="Completed">Completed</option>
                  <option value="Cancelled">Cancelled</option>
                </select>
              </td>
            </tr>
            <tr v-if="participants.length === 0">
              <td colspan="5" class="text-center text-muted">No participants registered yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import staffService from '../../services/staffService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const route = useRoute()
const trekId = route.params.id

const trek = ref(null)
const participants = ref([])
const form = reactive({ available_slots: 0, status: 'Open' })

const loading = ref(true)
const saving = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString() : '-'
}

async function loadAll() {
  loading.value = true
  errorMsg.value = ''
  try {
    const [trekRes, participantsRes] = await Promise.all([
      staffService.getTrek(trekId),
      staffService.viewParticipants(trekId),
    ])
    trek.value = trekRes.data
    form.available_slots = trekRes.data.available_slots
    form.status = trekRes.data.status
    participants.value = participantsRes.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load trek details.'
  } finally {
    loading.value = false
  }
}

async function handleUpdate() {
  errorMsg.value = ''
  successMsg.value = ''
  saving.value = true
  try {
    await staffService.updateTrek(trekId, form)
    successMsg.value = 'Trek updated successfully.'
    loadAll()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to update trek.'
  } finally {
    saving.value = false
  }
}

async function onBookingStatusChange(bookingId, newStatus) {
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await staffService.updateBookingStatus(bookingId, newStatus)
    successMsg.value = 'Booking status updated.'
    loadAll()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to update booking status.'
  }
}

onMounted(loadAll)
</script>
