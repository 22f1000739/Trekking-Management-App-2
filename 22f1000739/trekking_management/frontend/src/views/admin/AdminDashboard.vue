<template>
  <div>
    <h2 class="mb-4">Admin Dashboard</h2>

    <LoadingSpinner v-if="loading" />
    <AlertMessage :message="errorMsg" type="error" />

    <template v-if="!loading && stats">
      <div class="row g-3 mb-4">
        <div class="col-md-3">
          <div class="card text-center shadow-sm">
            <div class="card-body">
              <h6 class="text-muted">Total Treks</h6>
              <h2>{{ stats.total_treks }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card text-center shadow-sm">
            <div class="card-body">
              <h6 class="text-muted">Total Users</h6>
              <h2>{{ stats.total_users }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card text-center shadow-sm">
            <div class="card-body">
              <h6 class="text-muted">Total Staff</h6>
              <h2>{{ stats.total_staff }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card text-center shadow-sm">
            <div class="card-body">
              <h6 class="text-muted">Total Bookings</h6>
              <h2>{{ stats.total_bookings }}</h2>
            </div>
          </div>
        </div>
      </div>

      <!-- "View reports and trekking statistics" from the spec lives
           here, alongside the headline counts above, rather than as
           a separate page - it's the same data source. -->
      <div class="row g-3">
        <div class="col-md-6">
          <div class="card shadow-sm">
            <div class="card-header">Treks by Status</div>
            <ul class="list-group list-group-flush">
              <li
                v-for="(count, status) in stats.treks_by_status"
                :key="status"
                class="list-group-item d-flex justify-content-between"
              >
                {{ status }} <span class="badge bg-secondary">{{ count }}</span>
              </li>
            </ul>
          </div>
        </div>
        <div class="col-md-6">
          <div class="card shadow-sm">
            <div class="card-header">Bookings by Status</div>
            <ul class="list-group list-group-flush">
              <li
                v-for="(count, status) in stats.bookings_by_status"
                :key="status"
                class="list-group-item d-flex justify-content-between"
              >
                {{ status }} <span class="badge bg-secondary">{{ count }}</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import adminService from '../../services/adminService'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import AlertMessage from '../../components/AlertMessage.vue'

const stats = ref(null)
const loading = ref(true)
const errorMsg = ref('')

onMounted(async () => {
  try {
    const res = await adminService.dashboard()
    stats.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load dashboard.'
  } finally {
    loading.value = false
  }
})
</script>
