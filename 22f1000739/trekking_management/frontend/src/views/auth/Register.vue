<template>
  <div class="row justify-content-center mt-5">
    <div class="col-md-5">
      <div class="card shadow-sm">
        <div class="card-body">
          <h3 class="card-title mb-3 text-center">Trekker Registration</h3>
          <AlertMessage :message="errorMsg" type="error" />
          <AlertMessage :message="successMsg" type="success" />
          <form @submit.prevent="handleRegister" novalidate>
            <div class="mb-3">
              <label class="form-label">Full Name</label>
              <input v-model.trim="form.name" type="text" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Email</label>
              <input v-model.trim="form.email" type="email" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Contact Number</label>
              <input v-model.trim="form.contact" type="text" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input v-model="form.password" type="password" class="form-control" required />
              <div class="form-text">At least 6 characters</div>
            </div>
            <button type="submit" class="btn btn-primary w-100" :disabled="loading">
              {{ loading ? 'Creating account...' : 'Register' }}
            </button>
          </form>
          <p class="text-center mt-3 mb-0">
            Already have an account? <router-link to="/login">Login</router-link>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import authService from '../../services/authService'
import AlertMessage from '../../components/AlertMessage.vue'

const form = reactive({ name: '', email: '', contact: '', password: '' })
const loading = ref(false)
const errorMsg = ref('')
const successMsg = ref('')
const router = useRouter()

const EMAIL_REGEX = /^[\w.-]+@[\w.-]+\.\w+$/

function validate() {
  if (!form.name || !form.email || !form.password) {
    return 'Name, email and password are required.'
  }
  if (!EMAIL_REGEX.test(form.email)) {
    return 'Please enter a valid email address.'
  }
  if (form.password.length < 6) {
    return 'Password must be at least 6 characters.'
  }
  return null
}

async function handleRegister() {
  errorMsg.value = ''
  successMsg.value = ''

  const validationError = validate()
  if (validationError) {
    errorMsg.value = validationError
    return
  }

  loading.value = true
  try {
    await authService.register(form)
    successMsg.value = 'Registration successful! Redirecting to login...'
    setTimeout(() => router.push('/login'), 1500)
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Registration failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>
