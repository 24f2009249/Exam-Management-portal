
import { createRouter, createWebHistory } from 'vue-router'
import StudentResultDetailsView from '@/views/StudentResultDetailsView.vue'
const routes = [
  { path: '/', redirect: '/login' },
  

  { path: '/login', name: 'login', component: () => import('../views/LoginView.vue') },

  { path: '/student/register', name: 'student-register', component: () => import('../views/StudentRegisterView.vue') },

  { path: '/examiner/register', name: 'examiner-register', component: () => import('../views/ExaminerRegisterView.vue') },

  { path: '/admin/dashboard', name: 'admin-dashboard', component: () => import('../views/AdminDashboardView.vue') },

  { path: '/student/dashboard', name: 'student-dashboard', component: () => import('../views/StudentDashboardView.vue') },

  { path: '/examiner/dashboard', name: 'examiner-dashboard', component: () => import('../views/ExaminerDashboardView.vue') },

  { path: '/student/history-export', name: 'student-history-export', component: () => import('../views/StudentHistoryExportView.vue') },

  { path: '/admin/monthly-reports', name: 'admin-monthly-reports', component: () => import('../views/AdminMonthlyReportsView.vue') },

{
  path: '/notifications/:role',
  name: 'notifications',
  component: () => import('../views/NotificationsView.vue')
},
{
  path: '/student/profile',
  name: 'student-profile',
  component: () => import('../views/StudentProfileView.vue')
},
{
  path: '/student/results/:id',
  name: 'StudentResultDetails',
  component: StudentResultDetailsView
},
{
  path: '/examiner/profile',
  name: 'examiner-profile',
  component: () => import('../views/ExaminerProfileView.vue')
},
{
  path: '/admin/profile',
  name: 'admin-profile',
  component: () => import('../views/AdminProfileView.vue')
},
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router
