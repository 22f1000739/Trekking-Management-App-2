<template>
  <div>
    <h2 class="mb-4">All Bookings</h2>

    <AlertMessage :message="errorMsg" type="error" />
    <LoadingSpinner v-if="loading" />

    <div v-if="!loading" class="table-responsive">
      <table class="table table-striped align-middle">
        <thead>
          <tr>
            <th>Trekker</th>
            <th>Trek</th>
            <th>Booking Date</th>
            <th>Status</th>
            <th>Payment</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="b in bookings" :key="b.id">
            <td>{{ b.user_name }}</td>
            <td>{{ b.trek_name }}</td>
            <td>{{ formatDate(b.booking_date) }}</td>
            <td><span class="badge bg-secondary">{{ b.status }}</span></td>
            <td>{{ b.payment_status }}</td>
          </tr>
          <tr v-if="bookings.length === 0">
            <td colspan="5" class="text-center text-muted">No bookings yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import adminService from '../../services/adminService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const bookings = ref([])
const loading = ref(true)
const errorMsg = ref('')

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString() : '-'
}

onMounted(async () => {
  try {
    const res = await adminService.listBookings()
    bookings.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load bookings.'
  } finally {
    loading.value = false
  }
})
</script>
