import { reactive } from 'vue'

// A plain reactive object works fine here since we only need to share
// one thing across the whole app: who's logged in. Backed by
// localStorage so a page refresh doesn't log the user out.
const state = reactive({
  token: localStorage.getItem('token') || null,
  user: JSON.parse(localStorage.getItem('user') || 'null'),
})

function login(token, user) {
  state.token = token
  state.user = user
  localStorage.setItem('token', token)
  localStorage.setItem('user', JSON.stringify(user))
}

function logout() {
  state.token = null
  state.user = null
  localStorage.removeItem('token')
  localStorage.removeItem('user')
}

function isLoggedIn() {
  return !!state.token
}

export function useAuth() {
  return { state, login, logout, isLoggedIn }
}
