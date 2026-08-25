<template>
  <div v-if="message" class="alert" :class="type === 'error' ? 'alert-danger' : 'alert-success'" role="alert">
    {{ message }}
  </div>
</template>

<script setup>
defineProps({
  message: { type: String, default: '' },
  type: { type: String, default: 'success' },
})
</script>
