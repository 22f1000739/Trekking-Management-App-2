<template>
  <div>
    <h2 class="mb-4">Manage Users</h2>

    <AlertMessage :message="errorMsg" type="error" />
    <AlertMessage :message="successMsg" type="success" />

    <div class="row mb-3">
      <div class="col-md-4">
        <input
          v-model="search"
          type="text"
          class="form-control"
          placeholder="Search by name or email..."
          @input="debouncedSearch"
        />
      </div>
      <div class="col-md-3">
        <select v-model="roleFilter" class="form-select" @change="loadUsers">
          <option value="">All Roles</option>
          <option value="trekker">Trekker</option>
          <option value="staff">Trek Staff</option>
          <option value="admin">Admin</option>
        </select>
      </div>
    </div>

    <LoadingSpinner v-if="loading" />
    <div v-if="!loading" class="table-responsive">
      <table class="table table-striped align-middle">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Role</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id">
            <td>{{ u.name }}</td>
            <td>{{ u.email }}</td>
            <td><span class="badge bg-info text-dark">{{ u.role }}</span></td>
            <td>
              <span class="badge" :class="u.status === 'active' ? 'bg-success' : 'bg-danger'">
                {{ u.status }}
              </span>
            </td>
            <td>
              <button
                v-if="u.role !== 'admin'"
                class="btn btn-sm"
                :class="u.status === 'active' ? 'btn-outline-danger' : 'btn-outline-success'"
                @click="toggleStatus(u)"
              >
                {{ u.status === 'active' ? 'Blacklist' : 'Reactivate' }}
              </button>
              <span v-else class="text-muted small">Protected</span>
            </td>
          </tr>
          <tr v-if="users.length === 0">
            <td colspan="5" class="text-center text-muted">No users found.</td>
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

const users = ref([])
const search = ref('')
const roleFilter = ref('')
const loading = ref(true)
const errorMsg = ref('')
const successMsg = ref('')
let searchTimeout = null

async function loadUsers() {
  loading.value = true
  errorMsg.value = ''
  try {
    const params = {}
    if (search.value) params.search = search.value
    if (roleFilter.value) params.role = roleFilter.value
    const res = await adminService.listUsers(params)
    users.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load users.'
  } finally {
    loading.value = false
  }
}

function debouncedSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadUsers, 400)
}

async function toggleStatus(user) {
  const newStatus = user.status === 'active' ? 'blacklisted' : 'active'
  const verb = newStatus === 'blacklisted' ? 'blacklist' : 'reactivate'
  if (!confirm(`Are you sure you want to ${verb} ${user.name}?`)) return

  errorMsg.value = ''
  successMsg.value = ''
  try {
    await adminService.updateUserStatus(user.id, newStatus)
    successMsg.value = `${user.name} has been ${newStatus === 'blacklisted' ? 'blacklisted' : 'reactivated'}.`
    loadUsers()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to update user status.'
  }
}

onMounted(loadUsers)
</script>
