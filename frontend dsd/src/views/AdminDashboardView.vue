
<template>
  <div class="admin-layout">

    <!-- SIDEBAR -->
    <aside class="sidebar">
      <h3 class="text-white mb-4">ExamPortal</h3>
      <p class="text-white-50 small">ADMIN PANEL</p>

      <button
        v-for="item in sections"
        :key="item"
        @click="changeSection(item)"
        class="nav-button"
        :class="{ active: activeSection === item }"
      >
        {{ item }}
      </button>

      <hr class="border-secondary">

      <p class="text-white-50 small mt-3">ACCOUNT</p>

      <button class="nav-button" @click="router.push('/admin/monthly-reports')">
        Monthly Reports
      </button>

      <button class="nav-button" @click="router.push('/notifications/admin')">
        Notifications
      </button>

      <button class="nav-button" @click="router.push('/admin/profile')">
        My Profile
      </button>

      <button class="nav-button logout" @click="logout">
        Logout
      </button>
    </aside>

    <!-- MAIN CONTENT -->
    <main class="main-content">

      <div class="top-bar">
        <h2>Admin Dashboard</h2>
        <p class="text-muted">Welcome to Examination Management Portal</p>
      </div>

      <!-- DASHBOARD -->
      <div v-if="activeSection === 'Dashboard'">

        <h4 class="mb-4">Dashboard Overview</h4>

        <div class="row g-3">
          <div
            class="col-md-3"
            v-for="item in overview"
            :key="item.title"
          >
            <div class="card overview-card shadow-sm">
              <h6>{{ item.title }}</h6>
              <h3>{{ item.value }}</h3>
            </div>
          </div>
        </div>

      </div>

      <!-- COURSES -->
      <div v-else-if="activeSection === 'Courses'">

        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-4">
          <div>
            <h4>Course Management</h4>
            <p class="text-muted mb-0">Add, view, edit and manage courses.</p>
          </div>

          <div class="d-flex gap-2">
            <button class="btn btn-outline-secondary" @click="getCourses">
              Refresh
            </button>

            <button class="btn btn-primary" @click="openAddForm">
              + Add Course
            </button>
          </div>
        </div>

        <!-- COURSE FORM -->
        <div v-if="showCourseForm" class="card shadow-sm p-4 mb-4">

          <h5 class="mb-3">
            {{ isEditing ? 'Edit Course' : 'Add New Course' }}
          </h5>

          <form @submit.prevent="saveCourse">

            <div class="row">

              <div class="col-md-6 mb-3">
                <label class="form-label">Course Code</label>
                <input
                  v-model.trim="courseForm.code"
                  type="text"
                  class="form-control"
                  placeholder="Enter course code"
                  required
                  :disabled="isEditing"
                >
              </div>

              <div class="col-md-6 mb-3">
                <label class="form-label">Course Name</label>
                <input
                  v-model.trim="courseForm.name"
                  type="text"
                  class="form-control"
                  placeholder="Enter course name"
                  required
                >
              </div>

              <div class="col-12 mb-3">
                <label class="form-label">Description</label>
                <textarea
                  v-model.trim="courseForm.description"
                  class="form-control"
                  rows="3"
                  placeholder="Enter course description"
                ></textarea>
              </div>

              <div class="col-md-6 mb-3" v-if="isEditing">
                <label class="form-label">Status</label>
                <select v-model="courseForm.status" class="form-select">
                  <option value="Active">Active</option>
                  <option value="Inactive">Inactive</option>
                  <option value="Archived">Archived</option>
                </select>
              </div>

            </div>

            <div class="d-flex gap-2">
              <button
                type="submit"
                class="btn btn-success"
                :disabled="saving"
              >
                {{ saving ? 'Saving...' : (isEditing ? 'Update Course' : 'Save Course') }}
              </button>

              <button
                type="button"
                class="btn btn-secondary"
                @click="closeCourseForm"
              >
                Cancel
              </button>
            </div>

          </form>
        </div>

        <!-- COURSE DETAILS -->
        <div v-if="selectedCourse" class="card shadow-sm p-4 mb-4">

          <div class="d-flex justify-content-between">
            <h5>Course Details</h5>
            <button class="btn-close" @click="selectedCourse = null"></button>
          </div>

          <p><strong>Course ID:</strong> {{ selectedCourse.id }}</p>
          <p><strong>Course Code:</strong> {{ selectedCourse.code }}</p>
          <p><strong>Course Name:</strong> {{ selectedCourse.name }}</p>
          <p><strong>Description:</strong> {{ selectedCourse.description || 'Not provided' }}</p>

          <p>
            <strong>Status:</strong>
            <span :class="statusClass(selectedCourse.status)">
              {{ selectedCourse.status }}
            </span>
          </p>

        </div>

        <!-- SEARCH AND FILTER -->
        <div class="card shadow-sm p-3 mb-3">
          <div class="row align-items-center">

            <div class="col-md-9">
              <input
                v-model="searchQuery"
                type="text"
                class="form-control"
                placeholder="Search by course name or course code..."
              >
            </div>

            <div class="col-md-3 mt-2 mt-md-0">
              <select v-model="statusFilter" class="form-select">
                <option value="All">All Statuses</option>
                <option value="Active">Active</option>
                <option value="Inactive">Inactive</option>
                <option value="Archived">Archived</option>
              </select>
            </div>

          </div>
        </div>

        <!-- MESSAGES -->
        <div v-if="courseMessage" class="alert alert-success">
          {{ courseMessage }}
        </div>

        <div v-if="courseError" class="alert alert-danger">
          {{ courseError }}
        </div>

        <!-- COURSE TABLE -->
        <div class="card shadow-sm p-3">

          <div class="d-flex justify-content-between mb-3">
            <h5>All Courses</h5>
            <span class="text-muted">
              Total: {{ filteredCourses.length }}
            </span>
          </div>

          <div v-if="loading" class="text-center p-4">
            Loading courses...
          </div>

          <div v-else-if="filteredCourses.length === 0" class="text-center p-4">
            No courses found.
          </div>

          <div v-else class="table-responsive">

            <table class="table table-bordered table-hover align-middle">

              <thead class="table-light">
                <tr>
                  <th>ID</th>
                  <th>Code</th>
                  <th>Course Name</th>
                  <th>Description</th>
                  <th>Status</th>
                  <th style="min-width: 250px;">Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="course in filteredCourses"
                  :key="course.id"
                >
                  <td>{{ course.id }}</td>
                  <td>{{ course.code }}</td>
                  <td>{{ course.name }}</td>
                  <td>{{ course.description || '-' }}</td>

                  <td>
                    <span :class="statusClass(course.status)">
                      {{ course.status }}
                    </span>
                  </td>

                  <td>
                    <div class="d-flex flex-wrap gap-1">

                      <button
                        class="btn btn-sm btn-outline-primary"
                        @click="viewCourse(course.id)"
                      >
                        View
                      </button>

                      <button
                        v-if="course.status === 'Active'"
                        class="btn btn-sm btn-outline-warning"
                        @click="openEditForm(course)"
                      >
                        Edit
                      </button>

                      <button
                        v-if="course.status === 'Active'"
                        class="btn btn-sm btn-outline-secondary"
                        @click="changeCourseStatus(course, 'Inactive')"
                      >
                        Deactivate
                      </button>

                      <button
                        v-if="course.status !== 'Archived'"
                        class="btn btn-sm btn-outline-dark"
                        @click="changeCourseStatus(course, 'Archived')"
                      >
                        Archive
                      </button>

                      <button
                        v-if="course.status !== 'Active'"
                        class="btn btn-sm btn-outline-success"
                        @click="changeCourseStatus(course, 'Active')"
                      >
                        Activate
                      </button>

                      <button
                        v-if="course.status === 'Inactive' || course.status === 'Archived'"
                        class="btn btn-sm btn-outline-danger"
                        @click="deleteCourse(course)"
                      >
                        Delete
                      </button>

                    </div>
                  </td>
                </tr>
              </tbody>

            </table>

          </div>
        </div>

      </div>

   
<!-- EXAMINATIONS -->
<ExaminationsManagement
  v-else-if="activeSection === 'Examinations'"
/>
<AdminProfileView
  v-else-if="activeSection === 'Admin Profile'"
  @back="activeSection = 'Dashboard'"
/>
<!-- RUBRIC MANAGEMENT -->
<RubricManagement
  v-else-if="activeSection === 'Rubric Management'"
/>

<!-- SLOT MANAGEMENT -->
<SlotManagement
  v-else-if="activeSection === 'Slot Management'"
/>
<!-- BOOKING MANAGEMENT -->
<BookingManagement
  v-else-if="activeSection === 'Booking Management'"
/>

<!-- OTHER ADMIN SECTIONS -->
<AdminManagementPages
  v-else-if="['Examiners', 'Students', 'Results', 'Reports'].includes(activeSection)"
  :section="activeSection"
/>

      

    </main>
  </div>
</template>


<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

import ExaminationsManagement from './ExaminationsManagement.vue'
import AdminManagementPages from './AdminManagementPages.vue'
import SlotManagement from "./SlotManagement.vue";
import BookingManagement from "./BookingManagement.vue";
import RubricManagement from "./RubricManagement.vue";
import AdminProfile from "./AdminProfileView.vue";


const router = useRouter()

// BACKEND URL
const API_URL = 'http://localhost:5000/api/admin'

// SIDEBAR
const activeSection = ref('Dashboard')

const sections = [
  'Dashboard',
  'Courses',
  'Examinations',
  'Rubric Management',
  'Examiners',
  'Students',
  'Slot Management',
  'Booking Management',
  'Results',
  'Reports'
]

// DASHBOARD OVERVIEW
const dashboard = ref({
    total_courses: 0,
    total_examinations: 0,
    total_examiners: 0,
    total_students: 0,
    total_examination_slots: 0,
    total_bookings: 0
})
const overview = computed(() => [
  {
    title: 'Courses',
    value: dashboard.value.total_courses
  },
  {
    title: 'Examinations',
    value: dashboard.value.total_examinations
  },
  {
    title: 'Examiners',
    value: dashboard.value.total_examiners
  },
  {
    title: 'Students',
    value: dashboard.value.total_students
  }
])
// COURSE DATA
const courses = ref([])
const loading = ref(false)
const saving = ref(false)

const showCourseForm = ref(false)
const isEditing = ref(false)

const selectedCourse = ref(null)

const searchQuery = ref('')
const statusFilter = ref('All')

const courseMessage = ref('')
const courseError = ref('')

const editingCourseId = ref(null)

const courseForm = ref({
  code: '',
  name: '',
  description: '',
  status: 'Active'
})
async function loadDashboard() {
  try {
    const response = await fetch(`${API_URL}/dashboard`, {
      method: 'GET',
      credentials: 'include'
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.error || 'Unable to load dashboard')
    }

    dashboard.value = data.dashboard

  } catch (err) {
    console.error('Dashboard loading error:', err)
  }
}
// FILTER COURSES
const filteredCourses = computed(() => {
  return courses.value.filter(course => {

    const search = searchQuery.value.toLowerCase()

    const matchesSearch =
      String(course.name || '').toLowerCase().includes(search) ||
      String(course.code || '').toLowerCase().includes(search)

    const matchesStatus =
      statusFilter.value === 'All' ||
      course.status === statusFilter.value

    return matchesSearch && matchesStatus
  })
})

// SIDEBAR NAVIGATION
function changeSection(section) {
  activeSection.value = section

  if (section === 'Courses') {
    getCourses()
  }
}

// LOGOUT
function logout() {
  router.push('/login')
}

// RESET FORM
function resetCourseForm() {
  courseForm.value = {
    code: '',
    name: '',
    description: '',
    status: 'Active'
  }
}

// CLEAR MESSAGES
function clearMessages() {
  courseMessage.value = ''
  courseError.value = ''
}

// OPEN ADD FORM
function openAddForm() {
  isEditing.value = false
  editingCourseId.value = null

  resetCourseForm()

  selectedCourse.value = null
  showCourseForm.value = true

  clearMessages()
}

// OPEN EDIT FORM
function openEditForm(course) {
  if (course.status !== 'Active') {
    showError('Only Active courses can be edited.')
    return
  }

  editingCourseId.value = course.id
  isEditing.value = true

  courseForm.value = {
    code: course.code || '',
    name: course.name || '',
    description: course.description || '',
    status: course.status
  }

  selectedCourse.value = null
  showCourseForm.value = true

  clearMessages()
}

// CLOSE FORM
function closeCourseForm() {
  showCourseForm.value = false
  isEditing.value = false
  editingCourseId.value = null

  resetCourseForm()
}

// GET ALL COURSES
async function getCourses() {
  loading.value = true
  clearMessages()

  try {
    const response = await fetch(`${API_URL}/courses`, {
      method: 'GET',
      credentials: 'include'
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to load courses.')
    }

    courses.value = result.courses || []


  } catch (error) {
    showError(error.message)
  } finally {
    loading.value = false
  }
}

// ADD / EDIT COURSE
async function saveCourse() {
  saving.value = true
  clearMessages()

  try {
    const url = isEditing.value
      ? `${API_URL}/courses/${editingCourseId.value}`
      : `${API_URL}/courses`

    const method = isEditing.value ? 'PUT' : 'POST'

    const response = await fetch(url, {
      method,
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(courseForm.value)
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to save course.')
    }

    courseMessage.value =
      result.message || 'Course saved successfully.'

    closeCourseForm()
    await getCourses()

  } catch (error) {
    showError(error.message)
  } finally {
    saving.value = false
  }
}

// VIEW COURSE DETAILS
async function viewCourse(courseId) {
  clearMessages()

  try {
    const response = await fetch(`${API_URL}/courses/${courseId}`, {
      method: 'GET',
      credentials: 'include'
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to view course.')
    }

    selectedCourse.value = result.course

  } catch (error) {
    showError(error.message)
  }
}

// CHANGE COURSE STATUS
async function changeCourseStatus(course, newStatus) {
  const confirmed = window.confirm(
    `Are you sure you want to change "${course.name}" status to ${newStatus}?`
  )

  if (!confirmed) return

  clearMessages()

  try {
    const response = await fetch(
      `${API_URL}/courses/${course.id}/status`,
      {
        method: 'PUT',
        credentials: 'include',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          status: newStatus
        })
      }
    )

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to update course status.')
    }

    courseMessage.value =
      result.message || 'Course status updated.'

    await getCourses()

  } catch (error) {
    showError(error.message)
  }
}

// DELETE COURSE
async function deleteCourse(course) {
  if (course.status === 'Active') {
    showError('Active courses cannot be deleted.')
    return
  }

  const confirmed = window.confirm(
    `Are you sure you want to permanently delete "${course.name}"?`
  )

  if (!confirmed) return

  clearMessages()

  try {
    const response = await fetch(
      `${API_URL}/courses/${course.id}`,
      {
        method: 'DELETE',
        credentials: 'include'
      }
    )

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to delete course.')
    }

    courseMessage.value =
      result.message || 'Course deleted successfully.'

    if (selectedCourse.value?.id === course.id) {
      selectedCourse.value = null
    }

    await getCourses()

  } catch (error) {
    showError(error.message)
  }
}

// STATUS BADGE
function statusClass(status) {
  if (status === 'Active') return 'badge bg-success'
  if (status === 'Inactive') return 'badge bg-warning text-dark'
  if (status === 'Archived') return 'badge bg-secondary'

  return 'badge bg-light text-dark'
}

// DISPLAY ERROR
function showError(message) {
  courseError.value = message
  courseMessage.value = ''
}

// LOAD DASHBOARD
onMounted(() => {
    loadDashboard()
})
onMounted(() => {
  if (activeSection.value === 'Courses') {
    getCourses()
  }
})
</script>


<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
}

.sidebar {
  width: 250px;
  background: #172b4d;
  padding: 25px 15px;
  flex-shrink: 0;
}

.nav-button {
  width: 100%;
  display: block;
  padding: 11px 14px;
  margin-bottom: 7px;
  text-align: left;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: #ffffff;
  transition: 0.2s;
}

.nav-button:hover,
.nav-button.active {
  background: #344e73;
}

.nav-button.logout {
  margin-top: 15px;
  color: #ffb3b3;
}

.main-content {
  flex: 1;
  padding: 30px;
  min-width: 0;
}

.top-bar {
  margin-bottom: 30px;
}

.overview-card {
  padding: 25px;
  border: none;
  border-radius: 10px;
}

.overview-card h6 {
  color: #6c757d;
}

.overview-card h3 {
  margin-top: 12px;
  font-weight: 700;
}

.table td,
.table th {
  vertical-align: middle;
}

@media (max-width: 768px) {
  .admin-layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
  }

  .main-content {
    padding: 15px;
  }
}
</style>
