<template>
  <Navbar v-if="showNavbar" />
  <div class="container mb-5">
    <router-view />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Navbar from './components/Navbar.vue'
import { useAuth } from './stores/auth'

const route = useRoute()
const { isLoggedIn } = useAuth()

const AUTH_PAGES = ['/login', '/register']

const showNavbar = computed(() => isLoggedIn() && !AUTH_PAGES.includes(route.path))
</script>
