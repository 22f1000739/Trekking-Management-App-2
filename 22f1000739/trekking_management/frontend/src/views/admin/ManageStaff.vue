<template>
  <div>
    <h2 class="mb-4">Manage Trek Staff</h2>

    <AlertMessage :message="errorMsg" type="error" />
    <AlertMessage :message="successMsg" type="success" />

    <div class="card shadow-sm mb-4">
      <div class="card-header">{{ editingId ? 'Edit Staff' : 'Add New Staff' }}</div>
      <div class="card-body">
        <form @submit.prevent="handleSubmit" novalidate>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Name</label>
              <input v-model.trim="form.name" type="text" class="form-control" required />
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label">Email</label>
              <input
                v-model.trim="form.email"
                type="email"
                class="form-control"
                required
                :disabled="!!editingId"
              />
              <div v-if="editingId" class="form-text">Email cannot be changed after creation.</div>
            </div>
          </div>
          <div class="row">
            <div class="col-md-6 mb-3">
              <label class="form-label">Contact Number</label>
              <input v-model.trim="form.contact" type="text" class="form-control" />
            </div>
            <div class="col-md-6 mb-3" v-if="!editingId">
              <label class="form-label">Starting Password</label>
              <input v-model="form.password" type="password" class="form-control" required />
              <div class="form-text">At least 6 characters. Share this with the staff member directly.</div>
            </div>
          </div>
          <button type="submit" class="btn btn-primary" :disabled="saving">
            {{ saving ? 'Saving...' : (editingId ? 'Update Staff' : 'Add Staff') }}
          </button>
          <button v-if="editingId" type="button" class="btn btn-outline-secondary ms-2" @click="resetForm">
            Cancel Edit
          </button>
        </form>
      </div>
    </div>

    <div class="mb-3">
      <input
        v-model="search"
        type="text"
        class="form-control w-50"
        placeholder="Search staff by name or email..."
        @input="debouncedSearch"
      />
    </div>

    <LoadingSpinner v-if="loading" />
    <div v-if="!loading" class="table-responsive">
      <table class="table table-striped align-middle">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Contact</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in staffList" :key="s.id">
            <td>{{ s.name }}</td>
            <td>{{ s.email }}</td>
            <td>{{ s.contact || '-' }}</td>
            <td><span class="badge bg-secondary">{{ s.status }}</span></td>
            <td>
              <button class="btn btn-sm btn-outline-secondary" @click="editStaff(s)">Edit</button>
            </td>
          </tr>
          <tr v-if="staffList.length === 0">
            <td colspan="5" class="text-center text-muted">No staff found.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import adminService from '../../services/adminService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const staffList = ref([])
const search = ref('')
const loading = ref(true)
const saving = ref(false)
const errorMsg = ref('')
const successMsg = ref('')
const editingId = ref(null)
let searchTimeout = null

const form = reactive({ name: '', email: '', contact: '', password: '' })

function resetForm() {
  form.name = ''
  form.email = ''
  form.contact = ''
  form.password = ''
  editingId.value = null
}

function editStaff(staff) {
  editingId.value = staff.id
  form.name = staff.name
  form.email = staff.email
  form.contact = staff.contact || ''
  form.password = ''
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

async function loadStaff() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await adminService.listStaff(search.value)
    staffList.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load staff.'
  } finally {
    loading.value = false
  }
}

function debouncedSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadStaff, 400)
}

function validate() {
  if (!form.name || !form.email) return 'Name and email are required.'
  if (!editingId.value && (!form.password || form.password.length < 6)) {
    return 'Starting password must be at least 6 characters.'
  }
  return null
}

async function handleSubmit() {
  errorMsg.value = ''
  successMsg.value = ''

  const validationError = validate()
  if (validationError) {
    errorMsg.value = validationError
    return
  }

  saving.value = true
  try {
    if (editingId.value) {
      await adminService.updateStaff(editingId.value, { name: form.name, contact: form.contact })
      successMsg.value = 'Staff updated successfully.'
    } else {
      await adminService.createStaff(form)
      successMsg.value = 'Staff account created successfully.'
    }
    resetForm()
    loadStaff()
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to save staff.'
  } finally {
    saving.value = false
  }
}

onMounted(loadStaff)
</script>
