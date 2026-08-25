<template>
  <div class="row justify-content-center mt-5">
    <div class="col-md-5">
      <div class="card shadow-sm">
        <div class="card-body">
          <h3 class="card-title mb-3 text-center">Login</h3>
          <AlertMessage :message="errorMsg" type="error" />
          <form @submit.prevent="handleLogin" novalidate>
            <div class="mb-3">
              <label class="form-label">Email</label>
              <input v-model.trim="email" type="email" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input v-model="password" type="password" class="form-control" required />
            </div>
            <button type="submit" class="btn btn-primary w-100" :disabled="loading">
              {{ loading ? 'Logging in...' : 'Login' }}
            </button>
          </form>
          <p class="text-center mt-3 mb-0">
            New trekker? <router-link to="/register">Register here</router-link>
          </p>
          <p class="text-center text-muted small mt-2 mb-0">
            
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import authService from '../../services/authService'
import { useAuth } from '../../stores/auth'
import AlertMessage from '../../components/AlertMessage.vue'

const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')

const router = useRouter()
const { login } = useAuth()

async function handleLogin() {
  errorMsg.value = ''

  if (!email.value || !password.value) {
    errorMsg.value = 'Please enter both email and password.'
    return
  }

  loading.value = true
  try {
    const res = await authService.login({ email: email.value, password: password.value })
    login(res.data.access_token, res.data.user)

    const role = res.data.user.role
    if (role === 'admin') router.push('/admin/dashboard')
    else if (role === 'staff') router.push('/staff/dashboard')
    else router.push('/trekker/dashboard')
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>
