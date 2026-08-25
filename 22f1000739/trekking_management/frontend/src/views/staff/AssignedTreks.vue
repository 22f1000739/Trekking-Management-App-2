<template>
  <div>
    <h2 class="mb-4">Assigned Treks</h2>

    <AlertMessage :message="errorMsg" type="error" />
    <LoadingSpinner v-if="loading" />

    <div v-if="!loading" class="table-responsive">
      <table class="table table-striped align-middle">
        <thead>
          <tr>
            <th>Name</th>
            <th>Location</th>
            <th>Difficulty</th>
            <th>Dates</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="trek in treks" :key="trek.id">
            <td>{{ trek.name }}</td>
            <td>{{ trek.location }}</td>
            <td>{{ trek.difficulty }}</td>
            <td>{{ trek.start_date }} &rarr; {{ trek.end_date }}</td>
            <td><span class="badge bg-info text-dark">{{ trek.status }}</span></td>
            <td>
              <router-link :to="`/staff/treks/${trek.id}`" class="btn btn-sm btn-primary">
                Manage
              </router-link>
            </td>
          </tr>
          <tr v-if="treks.length === 0">
            <td colspan="6" class="text-center text-muted">No treks assigned to you yet.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import staffService from '../../services/staffService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const treks = ref([])
const loading = ref(true)
const errorMsg = ref('')

onMounted(async () => {
  try {
    const res = await staffService.listMyTreks()
    treks.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load assigned treks.'
  } finally {
    loading.value = false
  }
})
</script>
