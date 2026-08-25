<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
    <div class="container">
      <router-link class="navbar-brand" :to="homeLink">Trekking Management</router-link>

      <div class="navbar-nav me-auto">
        <template v-if="state.user?.role === 'admin'">
          <router-link class="nav-link" to="/admin/dashboard">Dashboard</router-link>
          <router-link class="nav-link" to="/admin/treks">Treks</router-link>
          <router-link class="nav-link" to="/admin/staff">Staff</router-link>
          <router-link class="nav-link" to="/admin/users">Users</router-link>
          <router-link class="nav-link" to="/admin/bookings">Bookings</router-link>
        </template>

        <template v-else-if="state.user?.role === 'staff'">
          <router-link class="nav-link" to="/staff/dashboard">Dashboard</router-link>
          <router-link class="nav-link" to="/staff/treks">Assigned Treks</router-link>
        </template>

        <template v-else-if="state.user?.role === 'trekker'">
          <router-link class="nav-link" to="/trekker/dashboard">Dashboard</router-link>
          <router-link class="nav-link" to="/trekker/treks">Browse Treks</router-link>
          <router-link class="nav-link" to="/trekker/bookings">My Bookings</router-link>
          <router-link class="nav-link" to="/trekker/profile">Profile</router-link>
        </template>
      </div>

      <div class="d-flex align-items-center">
        <span class="text-light small me-3">{{ state.user?.name }} ({{ state.user?.role }})</span>
        <button class="btn btn-outline-light btn-sm" @click="handleLogout">Logout</button>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'

const router = useRouter()
const { state, logout } = useAuth()

const homeLink = computed(() => {
  if (state.user?.role === 'admin') return '/admin/dashboard'
  if (state.user?.role === 'staff') return '/staff/dashboard'
  return '/trekker/dashboard'
})

function handleLogout() {
  logout()
  router.push('/login')
}
</script>
