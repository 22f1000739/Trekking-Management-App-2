<template>
  <div>
    <h2 class="mb-4">Browse Treks</h2>

    <div class="row g-2 mb-4">
      <div class="col-md-3">
        <input
          v-model="filters.search"
          type="text"
          class="form-control"
          placeholder="Search name/location..."
          @input="debouncedLoad"
        />
      </div>
      <div class="col-md-3">
        <select v-model="filters.difficulty" class="form-select" @change="loadTreks">
          <option value="">Any Difficulty</option>
          <option value="Easy">Easy</option>
          <option value="Moderate">Moderate</option>
          <option value="Hard">Hard</option>
        </select>
      </div>
      <div class="col-md-3">
        <input
          v-model="filters.location"
          type="text"
          class="form-control"
          placeholder="Location..."
          @input="debouncedLoad"
        />
      </div>
      <div class="col-md-3">
        <input
          v-model.number="filters.duration"
          type="number"
          min="1"
          class="form-control"
          placeholder="Duration (days)"
          @input="debouncedLoad"
        />
      </div>
    </div>

    <AlertMessage :message="errorMsg" type="error" />
    <LoadingSpinner v-if="loading" />

    <div v-if="!loading" class="row g-3">
      <div v-for="trek in treks" :key="trek.id" class="col-md-4">
        <div class="card h-100 shadow-sm">
          <div class="card-body">
            <h5 class="card-title">{{ trek.name }}</h5>
            <h6 class="card-subtitle mb-2 text-muted">{{ trek.location }}</h6>
            <p class="card-text mb-1">
              <span class="badge bg-info text-dark">{{ trek.difficulty }}</span>
              {{ trek.duration_days }} day(s)
            </p>
            <p class="card-text small text-muted">
              {{ trek.start_date }} &rarr; {{ trek.end_date }}<br />
              {{ trek.available_slots }} slot(s) left
            </p>
            <router-link :to="`/trekker/treks/${trek.id}`" class="btn btn-primary btn-sm">
              View Details
            </router-link>
          </div>
        </div>
      </div>
      <div v-if="treks.length === 0" class="text-center text-muted mt-4">
        No open treks match your search.
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import trekkerService from '../../services/trekkerService'
import AlertMessage from '../../components/AlertMessage.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'

const treks = ref([])
const loading = ref(true)
const errorMsg = ref('')
let searchTimeout = null

const filters = reactive({ search: '', difficulty: '', location: '', duration: null })

async function loadTreks() {
  loading.value = true
  errorMsg.value = ''
  try {
    const params = {}
    if (filters.search) params.search = filters.search
    if (filters.difficulty) params.difficulty = filters.difficulty
    if (filters.location) params.location = filters.location
    if (filters.duration) params.duration = filters.duration

    const res = await trekkerService.browseTreks(params)
    treks.value = res.data
  } catch (err) {
    errorMsg.value = err.response?.data?.error || 'Failed to load treks.'
  } finally {
    loading.value = false
  }
}

function debouncedLoad() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadTreks, 400)
}

onMounted(loadTreks)
</script>
