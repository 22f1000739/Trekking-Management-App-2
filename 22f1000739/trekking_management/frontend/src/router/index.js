import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '../stores/auth'

import Login from '../views/auth/Login.vue'
import Register from '../views/auth/Register.vue'
import Unauthorized from '../views/Unauthorized.vue'
import NotFound from '../views/NotFound.vue'

import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ManageTreks from '../views/admin/ManageTreks.vue'
import TrekForm from '../views/admin/TrekForm.vue'
import ManageStaff from '../views/admin/ManageStaff.vue'
import ManageUsers from '../views/admin/ManageUsers.vue'
import AllBookings from '../views/admin/AllBookings.vue'

import StaffDashboard from '../views/staff/StaffDashboard.vue'
import AssignedTreks from '../views/staff/AssignedTreks.vue'
import StaffTrekDetail from '../views/staff/TrekDetail.vue'

import TrekkerDashboard from '../views/trekker/TrekkerDashboard.vue'
import BrowseTreks from '../views/trekker/BrowseTreks.vue'
import TrekkerTrekDetail from '../views/trekker/TrekDetail.vue'
import BookingHistory from '../views/trekker/BookingHistory.vue'
import Profile from '../views/trekker/Profile.vue'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login, meta: { guestOnly: true } },
  { path: '/register', component: Register, meta: { guestOnly: true } },

  // ---- Admin ----
  { path: '/admin/dashboard', component: AdminDashboard, meta: { role: 'admin' } },
  { path: '/admin/treks', component: ManageTreks, meta: { role: 'admin' } },
  { path: '/admin/treks/new', component: TrekForm, meta: { role: 'admin' } },
  { path: '/admin/treks/:id/edit', component: TrekForm, meta: { role: 'admin' } },
  { path: '/admin/staff', component: ManageStaff, meta: { role: 'admin' } },
  { path: '/admin/users', component: ManageUsers, meta: { role: 'admin' } },
  { path: '/admin/bookings', component: AllBookings, meta: { role: 'admin' } },

  // ---- Trek Staff ----
  { path: '/staff/dashboard', component: StaffDashboard, meta: { role: 'staff' } },
  { path: '/staff/treks', component: AssignedTreks, meta: { role: 'staff' } },
  { path: '/staff/treks/:id', component: StaffTrekDetail, meta: { role: 'staff' } },

  // ---- Trekker ----
  { path: '/trekker/dashboard', component: TrekkerDashboard, meta: { role: 'trekker' } },
  { path: '/trekker/treks', component: BrowseTreks, meta: { role: 'trekker' } },
  { path: '/trekker/treks/:id', component: TrekkerTrekDetail, meta: { role: 'trekker' } },
  { path: '/trekker/bookings', component: BookingHistory, meta: { role: 'trekker' } },
  { path: '/trekker/profile', component: Profile, meta: { role: 'trekker' } },

  { path: '/unauthorized', component: Unauthorized },
  { path: '/:pathMatch(.*)*', component: NotFound },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

function roleHomePath(role) {
  if (role === 'admin') return '/admin/dashboard'
  if (role === 'staff') return '/staff/dashboard'
  return '/trekker/dashboard'
}

// Single guard handles all 3 cases the spec needs:
//  1. Logged-in users can't revisit /login or /register
//  2. Routes tagged with a role require that exact role
//  3. Anyone not logged in gets sent to /login first
router.beforeEach((to, from, next) => {
  const { state, isLoggedIn } = useAuth()

  if (to.meta.guestOnly && isLoggedIn()) {
    next(roleHomePath(state.user.role))
    return
  }

  if (to.meta.role) {
    if (!isLoggedIn()) {
      next('/login')
      return
    }
    if (state.user.role !== to.meta.role) {
      next('/unauthorized')
      return
    }
  }

  next()
})

export default router
