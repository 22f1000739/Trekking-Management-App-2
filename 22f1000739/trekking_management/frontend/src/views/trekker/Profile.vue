<template>
  <div class="row justify-content-center">
    <div class="col-md-6">
      <h2 class="mb-4">My Profile</h2>

      <AlertMessage :message="errorMsg" type="error" />
      <AlertMessage :message="successMsg" type="success" />
      <LoadingSpinner v-if="loading" />

      <form v-if="!loading" @submit.prevent="handleSave" novalidate>
        <div class="mb-3">
          <label class="form-label">Email</label>
          <input :value="user.email" type="email" class="form-control" disabled />
          <div class="form-text">Email cannot be changed.</div>
        </div>
        <div class="mb-3">
          <label class="form-label">Full Name</label>
          <input v-model.trim="form.name" type="text" class="form-control" required />
        </div>
        <div class="mb-3">
          <label class="form-label">Contact Number</label>
          <input v-model.trim="form.contact" type="text" class="form-control" />
        </div>
        <button type="submit" class="btn btn-primary" :disabled="saving">
          {{ saving ? 'Saving...' : 'Save Changes' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import authService from '../../services/authService'
import trekkerService from '../../services/trekkerService'
import { useAuth } from '../../stores/auth'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const { state, login } = useAuth()

const user = ref({})
const form = reactive({ name: '', contact: '' })
const loading = ref(true)
const saving = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

async function loadProfile() {
  loading.value = true
  try {
    const res = await authService.me()
    user.value = res.data
    form.name = res.data.name
    form.contact = res.data.contact || ''
  } catch (err) {
    errorMsg.value = 'Failed to load profile.'
  } finally {
    loading.value = false
  }
}

async function handleSave() {
  errorMsg.value = ''
  successMsg.value = ''

  if (!form.name) {
    errorMsg.value = 'Name cannot be empty.'
    return
  }

  saving.value = true
  try {
    const res = await trekkerService.updateProfile(form)
    successMsg.value = 'Profile updated successfully.'
    // keep the shared auth state (used by the navbar) in sync too
    login(state.token, res.data.user)
    user.value = res.data.user
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to update profile.'
  } finally {
    saving.value = false
  }
}

onMounted(loadProfile)
</script>
