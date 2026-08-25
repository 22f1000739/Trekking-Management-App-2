<template>
  <div>
    <LoadingSpinner v-if="loading" />
    <AlertMessage :message="errorMsg" type="error" />
    <AlertMessage :message="successMsg" type="success" />

    <template v-if="!loading && trek">
      <div class="card shadow-sm" style="max-width: 600px;">
        <div class="card-body">
          <h3 class="card-title">{{ trek.name }}</h3>
          <h6 class="text-muted mb-3">{{ trek.location }}</h6>

          <p>
            <span class="badge bg-info text-dark me-2">{{ trek.difficulty }}</span>
            <span class="badge bg-secondary">{{ trek.status }}</span>
          </p>

          <ul class="list-unstyled">
            <li><strong>Duration:</strong> {{ trek.duration_days }} day(s)</li>
            <li><strong>Dates:</strong> {{ trek.start_date }} &rarr; {{ trek.end_date }}</li>
            <li><strong>Available Slots:</strong> {{ trek.available_slots }}</li>
          </ul>

          <p v-if="trek.description">{{ trek.description }}</p>

          <button
            class="btn btn-primary"
            :disabled="trek.available_slots <= 0 || booking"
            @click="handleBook"
          >
            {{ booking ? 'Booking...' : (trek.available_slots <= 0 ? 'Fully Booked' : 'Book This Trek') }}
          </button>
          <router-link to="/trekker/treks" class="btn btn-outline-secondary ms-2">Back</router-link>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import trekkerService from '../../services/trekkerService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const route = useRoute()
const router = useRouter()
const trekId = route.params.id

const trek = ref(null)
const loading = ref(true)
const booking = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

async function loadTrek() {
  loading.value = true
  errorMsg.value = ''
  try {
    const res = await trekkerService.trekDetail(trekId)
    trek.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Trek not found.'
  } finally {
    loading.value = false
  }
}

async function handleBook() {
  errorMsg.value = ''
  successMsg.value = ''
  booking.value = true
  try {
    await trekkerService.bookTrek(trekId)
    successMsg.value = 'Trek booked successfully! Redirecting to your bookings...'
    setTimeout(() => router.push('/trekker/bookings'), 1200)
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to book trek.'
  } finally {
    booking.value = false
  }
}

onMounted(loadTrek)
</script>
