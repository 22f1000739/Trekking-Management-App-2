<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h2>Manage Treks</h2>
      <router-link to="/admin/treks/new" class="btn btn-primary">+ Add Trek</router-link>
    </div>

    <div class="row mb-3">
      <div class="col-md-4">
        <input
          v-model="search"
          type="text"
          class="form-control"
          placeholder="Search by name or location..."
          @input="debouncedSearch"
        />
      </div>
    </div>

    <AlertMessage :message="successMsg" type="success" />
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
            <th>Slots</th>
            <th>Status</th>
            <th>Assigned Staff</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="trek in treks" :key="trek.id">
            <td>{{ trek.name }}</td>
            <td>{{ trek.location }}</td>
            <td>{{ trek.difficulty }}</td>
            <td>{{ trek.start_date }} &rarr; {{ trek.end_date }}</td>
            <td>{{ trek.available_slots }}</td>
            <td><span class="badge bg-info text-dark">{{ trek.status }}</span></td>
            <td>
              <select
                class="form-select form-select-sm"
                :value="trek.staff_id || ''"
                @change="onAssignStaff(trek.id, $event.target.value)"
              >
                <option value="">-- Unassigned --</option>
                <option v-for="s in staffList" :key="s.id" :value="s.id">{{ s.name }}</option>
              </select>
            </td>
            <td class="text-nowrap">
              <router-link :to="`/admin/treks/${trek.id}/edit`" class="btn btn-sm btn-outline-secondary me-1">
                Edit
              </router-link>
              <button class="btn btn-sm btn-outline-danger" @click="onDelete(trek.id)">Delete</button>
            </td>
          </tr>
          <tr v-if="treks.length === 0">
            <td colspan="8" class="text-center text-muted">No treks found.</td>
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

const treks = ref([])
const staffList = ref([])
const search = ref('')
const loading = ref(true)
const errorMsg = ref('')
const successMsg = ref('')
let searchTimeout = null

async function loadTreks() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await adminService.listTreks(search.value)
    treks.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load treks.'
  } finally {
    loading.value = false
  }
}

async function loadStaff() {
  try {
    const res = await adminService.listStaff()
    staffList.value = res.data
  } catch (err) {
    // non-fatal for this page - the trek list still works without it
    console.error('Failed to load staff list', err)
  }
}

function debouncedSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadTreks, 400)
}

async function onAssignStaff(trekId, staffId) {
  if (!staffId) return
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await adminService.assignStaff(trekId, staffId)
    successMsg.value = 'Staff assigned successfully.'
    loadTreks()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to assign staff.'
  }
}

async function onDelete(trekId) {
  if (!confirm('Delete this trek? This cannot be undone.')) return
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await adminService.deleteTrek(trekId)
    successMsg.value = 'Trek deleted.'
    loadTreks()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to delete trek.'
  }
}

onMounted(() => {
  loadTreks()
  loadStaff()
})
</script>
