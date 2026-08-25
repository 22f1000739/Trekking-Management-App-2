<template>
  <div class="row justify-content-center">
    <div class="col-md-7">
      <h2 class="mb-3">{{ isEdit ? 'Edit Trek' : 'Add Trek' }}</h2>

      <AlertMessage :message="errorMsg" type="error" />
      <AlertMessage :message="successMsg" type="success" />
      <LoadingSpinner v-if="loading" />

      <form v-if="!loading" @submit.prevent="handleSubmit" novalidate>
        <div class="mb-3">
          <label class="form-label">Trek Name</label>
          <input v-model.trim="form.name" type="text" class="form-control" required />
        </div>
        <div class="mb-3">
          <label class="form-label">Location</label>
          <input v-model.trim="form.location" type="text" class="form-control" required />
        </div>
        <div class="row">
          <div class="col-md-6 mb-3">
            <label class="form-label">Difficulty</label>
            <select v-model="form.difficulty" class="form-select" required>
              <option value="">-- Select --</option>
              <option value="Easy">Easy</option>
              <option value="Moderate">Moderate</option>
              <option value="Hard">Hard</option>
            </select>
          </div>
          <div class="col-md-6 mb-3">
            <label class="form-label">Duration (days)</label>
            <input v-model.number="form.duration_days" type="number" min="1" class="form-control" required />
          </div>
        </div>
        <div class="row">
          <div class="col-md-6 mb-3">
            <label class="form-label">Available Slots</label>
            <input v-model.number="form.available_slots" type="number" min="0" class="form-control" required />
          </div>
          <div class="col-md-6 mb-3" v-if="isEdit">
            <label class="form-label">Status</label>
            <select v-model="form.status" class="form-select">
              <option v-for="s in statuses" :key="s" :value="s">{{ s }}</option>
            </select>
          </div>
        </div>
        <div class="row">
          <div class="col-md-6 mb-3">
            <label class="form-label">Start Date</label>
            <input v-model="form.start_date" type="date" class="form-control" required />
          </div>
          <div class="col-md-6 mb-3">
            <label class="form-label">End Date</label>
            <input v-model="form.end_date" type="date" class="form-control" required />
          </div>
        </div>
        <div class="mb-3">
          <label class="form-label">Description</label>
          <textarea v-model="form.description" class="form-control" rows="3"></textarea>
        </div>

        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? 'Saving...' : (isEdit ? 'Update Trek' : 'Create Trek') }}
        </button>
        <router-link to="/admin/treks" class="btn btn-outline-secondary ms-2">Cancel</router-link>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import adminService from '../../services/adminService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const route = useRoute()
const router = useRouter()

const isEdit = computed(() => !!route.params.id)
const statuses = ['Pending', 'Approved', 'Open', 'Closed', 'Completed']

const form = reactive({
  name: '',
  location: '',
  difficulty: '',
  duration_days: null,
  available_slots: null,
  start_date: '',
  end_date: '',
  description: '',
  status: 'Open',
})

const loading = ref(false)
const saving = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

function validate() {
  if (!form.name || !form.location) return 'Trek name and location are required.'
  if (!['Easy', 'Moderate', 'Hard'].includes(form.difficulty)) return 'Please select a difficulty.'
  if (!form.duration_days || form.duration_days <= 0) return 'Duration must be a positive number.'
  if (form.available_slots === null || form.available_slots < 0) return 'Available slots must be zero or more.'
  if (!form.start_date || !form.end_date) return 'Start and end dates are required.'
  if (form.end_date < form.start_date) return 'End date cannot be before start date.'
  return null
}

async function loadTrek() {
  loading.value = true
  try {
    const res = await adminService.getTrek(route.params.id)
    Object.assign(form, res.data)
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load trek.'
  } finally {
    loading.value = false
  }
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
    if (isEdit.value) {
      await adminService.updateTrek(route.params.id, form)
      successMsg.value = 'Trek updated successfully.'
    } else {
      await adminService.createTrek(form)
      successMsg.value = 'Trek created successfully.'
    }
    setTimeout(() => router.push('/admin/treks'), 1000)
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to save trek.'
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  if (isEdit.value) loadTrek()
})
</script>
