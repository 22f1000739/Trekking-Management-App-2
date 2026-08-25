<template>
  <div>
    <h2 class="mb-4">Staff Dashboard</h2>

    <LoadingSpinner v-if="loading" />
    <AlertMessage :message="errorMsg" type="error" />

    <template v-if="!loading && data">
      <div class="card text-center shadow-sm mb-4" style="max-width: 250px;">
        <div class="card-body">
          <h6 class="text-muted">Assigned Treks</h6>
          <h2>{{ data.assigned_trek_count }}</h2>
        </div>
      </div>

      <h5>Your Treks</h5>
      <div class="table-responsive">
        <table class="table table-striped align-middle">
          <thead>
            <tr>
              <th>Name</th>
              <th>Location</th>
              <th>Dates</th>
              <th>Slots</th>
              <th>Status</th>
              <th>Registered</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="trek in data.treks" :key="trek.id">
              <td>{{ trek.name }}</td>
              <td>{{ trek.location }}</td>
              <td>{{ trek.start_date }} &rarr; {{ trek.end_date }}</td>
              <td>{{ trek.available_slots }}</td>
              <td><span class="badge bg-info text-dark">{{ trek.status }}</span></td>
              <td>{{ trek.registered_count }}</td>
              <td>
                <router-link :to="`/staff/treks/${trek.id}`" class="btn btn-sm btn-primary">
                  Manage
                </router-link>
              </td>
            </tr>
            <tr v-if="data.treks.length === 0">
              <td colspan="7" class="text-center text-muted">No treks assigned to you yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import staffService from '../../services/staffService'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import AlertMessage from '../../components/AlertMessage.vue'

const data = ref(null)
const loading = ref(true)
const errorMsg = ref('')

onMounted(async () => {
  try {
    const res = await staffService.dashboard()
    data.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load dashboard.'
  } finally {
    loading.value = false
  }
})
</script>
