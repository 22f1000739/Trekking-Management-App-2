<template>
  <div>
    <h2 class="mb-4">My Dashboard</h2>

    <LoadingSpinner v-if="loading" />
    <AlertMessage :message="errorMsg" type="error" />

    <template v-if="!loading && data">
      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <div class="card text-center shadow-sm">
            <div class="card-body">
              <h6 class="text-muted">Available Treks</h6>
              <h2>{{ data.available_treks_count }}</h2>
              <router-link to="/trekker/treks" class="btn btn-sm btn-primary mt-2">Browse Treks</router-link>
            </div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card text-center shadow-sm">
            <div class="card-body">
              <h6 class="text-muted">My Bookings</h6>
              <h2>{{ data.my_bookings.length }}</h2>
              <router-link to="/trekker/bookings" class="btn btn-sm btn-outline-primary mt-2">View All</router-link>
            </div>
          </div>
        </div>
      </div>

      <h5>Recent Bookings</h5>
      <div class="table-responsive">
        <table class="table table-striped align-middle">
          <thead>
            <tr>
              <th>Trek</th>
              <th>Booking Date</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="b in data.my_bookings.slice(0, 5)" :key="b.id">
              <td>{{ b.trek_name }}</td>
              <td>{{ formatDate(b.booking_date) }}</td>
              <td><span class="badge bg-secondary">{{ b.status }}</span></td>
            </tr>
            <tr v-if="data.my_bookings.length === 0">
              <td colspan="3" class="text-center text-muted">
                No bookings yet. <router-link to="/trekker/treks">Browse treks</router-link> to get started.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import trekkerService from '../../services/trekkerService'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import AlertMessage from '../../components/AlertMessage.vue'

const data = ref(null)
const loading = ref(true)
const errorMsg = ref('')

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString() : '-'
}

onMounted(async () => {
  try {
    const res = await trekkerService.dashboard()
    data.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load dashboard.'
  } finally {
    loading.value = false
  }
})
</script>
