
<template>
  <div class="examiner-layout">
    <!-- Sidebar -->
    <aside class="sidebar">
      <h4 class="text-white mb-1">Exam Portal</h4>
      <p class="text-white-50 small mb-4">EXAMINER PANEL</p>

      <div class="profile-mini mb-4">
        <div class="profile-avatar">{{ initials }}</div>
        <div>
          <strong>{{ profile.full_name || 'Examiner' }}</strong>
          <small>Approved Examiner</small>
        </div>
      </div>

      <button
        v-for="item in menu"
        :key="item.key"
        class="nav-item"
        :class="{ active: activeSection === item.key }"
        @click="openSection(item.key)"
      >
        {{ item.label }}
      </button>

      <button class="nav-item logout" @click="logout">
        Logout
      </button>
    </aside>

    <!-- Main Content -->
    <main class="main-content">
      <!-- Topbar -->
      <header class="topbar">
        <div>
          <h3>{{ currentTitle }}</h3>
          <p class="text-muted mb-0">Examiner workspace</p>
        </div>

        <div class="d-flex gap-2 align-items-center">
          <button
            class="btn btn-outline-secondary"
            @click="refreshCurrent"
          >
            Refresh
          </button>

          <span class="profile-name">
            {{ profile.full_name || 'Examiner' }}
          </span>
        </div>
      </header>

      <!-- Messages -->
      <div v-if="message" class="alert alert-success">
        {{ message }}
      </div>

      <div v-if="error" class="alert alert-danger">
        {{ error }}
      </div>

      <!-- Dashboard Overview -->
      <ExaminerOverview
        v-if="activeSection === 'dashboard'"
        :stats="stats"
        :examinations="assignedExaminations"
        :upcoming-examinations="upcomingExaminations"
        :evaluation-percentage="evaluationPercentage"
        @view-examination="viewExamination"
      />

      <!-- Assigned Examinations -->
      <ExaminerExaminations
  v-else-if="activeSection === 'examinations'"
  :examinations="assignedExaminations"
  @view-examination="viewExamination"
/>

      <!-- Examination Details -->
      <section
        v-else-if="activeSection === 'exam-details' && selectedExam"
      >
        <button
          class="btn btn-outline-secondary btn-sm mb-3"
          @click="openSection('examinations')"
        >
          Back to Examinations
        </button>

        <div class="content-card">
          <h4>{{ selectedExam.name }}</h4>

          <p class="text-muted">
            Examination ID: {{ selectedExam.id }}
          </p>

          <div class="row">
            <div class="col-md-6">
              <p>
                <strong>Type:</strong>
                {{ selectedExam.exam_type }}
              </p>

              <p>
                <strong>Duration:</strong>
                {{ selectedExam.duration_min }} minutes
              </p>

              <p>
                <strong>Maximum Marks:</strong>
                {{ selectedExam.Max_marks }}
              </p>
            </div>

            <div class="col-md-6">
              <p>
                <strong>Status:</strong>
                {{ selectedExam.status }}
              </p>

              <p>
                <strong>Slot Creation Starts:</strong>
                {{ selectedExam.slot_creation_start || '-' }}
              </p>

              <p>
                <strong>Slot Creation Ends:</strong>
                {{ selectedExam.slot_creation_end || '-' }}
              </p>
            </div>
          </div>

          <hr />

          <h6>Examination Instructions</h6>

          <p>
            {{ selectedExam.instruction || 'No instructions provided.' }}
          </p>

          <h6 class="mt-4">Booking Timeline</h6>

          <p>
            Booking starts:
            {{ selectedExam.slot_booking_start || '-' }}
          </p>

          <p>
            Booking ends:
            {{ selectedExam.slot_booking_end || '-' }}
          </p>
        </div>
      </section>

      <!-- Slot Management -->
      <section v-else-if="activeSection === 'slots'">
        <div class="section-heading">
          <div>
            <h5>My Examination Slots</h5>
            <p class="text-muted">
              Create and manage your slots during the permitted slot
              creation period.
            </p>
          </div>

          <button
            class="btn btn-primary"
            :disabled="!canCreateAnySlot"
            @click="openCreateSlot"
          >
            + Create Slot
          </button>
        </div>

        <div v-if="!canCreateAnySlot" class="alert alert-warning">
          Slot creation is currently unavailable. You can create slots
          only during the slot creation period of an assigned examination.
        </div>

        <div class="content-card mb-3">
          <label class="form-label fw-semibold">
            Search Your Slots
          </label>

          <input
            v-model="slotSearch"
            type="text"
            class="form-control"
            placeholder="Search by slot ID or examination name..."
          />
        </div>

        <div class="content-card">
          <div class="table-responsive">
            <table class="table table-hover align-middle">
              <thead>
                <tr>
                  <th>Slot ID</th>
                  <th>Examination</th>
                  <th>Date</th>
                  <th>Start Time</th>
                  <th>End Time</th>
                  <th>Capacity</th>
                  <th>Seats Left</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="slot in filteredSlots"
                  :key="slot.slot_id"
                >
                  <td>{{ slot.slot_id }}</td>
                  <td>{{ slot.examination_name }}</td>
                  <td>{{ slot.slot_date }}</td>
                  <td>{{ slot.Start_time }}</td>
                  <td>{{ slot.end_time }}</td>
                  <td>{{ slot.max_capacity }}</td>
                  <td>{{ slot.seats_left }}</td>
                  <td>{{ slot.status }}</td>

                  <td>
                    <div class="d-flex gap-1">
                      <button
                        class="btn btn-sm btn-outline-primary"
                        :disabled="!canModifySlot(slot)"
                        @click="openEditSlot(slot)"
                      >
                        Edit
                      </button>

                      <button
                        class="btn btn-sm btn-outline-danger"
                        :disabled="!canModifySlot(slot)"
                        @click="deleteSlot(slot)"
                      >
                        Remove
                      </button>
                    </div>
                  </td>
                </tr>

                <tr v-if="filteredSlots.length === 0">
                  <td
                    colspan="9"
                    class="text-center text-muted py-4"
                  >
                    No examination slots found.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- Booked Students -->
      <section v-else-if="activeSection === 'students'">
        <h5>Students Booked in My Slots</h5>

        <p class="text-muted">
          View students who booked slots assigned to you.
        </p>

        <div class="row g-2 mb-3">
          <div class="col-md-5">
            <input
              v-model="studentSearch"
              class="form-control"
              placeholder="Search student name or ID..."
            />
          </div>

          <div class="col-md-4">
            <select
              v-model="studentExamFilter"
              class="form-select"
            >
              <option value="">All examinations</option>

              <option
                v-for="exam in assignedExaminations"
                :key="exam.id"
                :value="String(exam.id)"
              >
                {{ exam.name }}
              </option>
            </select>
          </div>
        </div>

        <div class="content-card">
          <div class="table-responsive">
            <table class="table table-hover align-middle">
              <thead>
                <tr>
                  <th>Booking ID</th>
                  <th>Student ID</th>
                  <th>Student Name</th>
                  <th>Examination</th>
                  <th>Slot ID</th>
                  <th>Date</th>
                  <th>Time</th>
                  <th>Booking Status</th>
                  <th>Evaluation</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="booking in filteredStudents"
                  :key="booking.booking_id"
                >
                  <td>{{ booking.booking_id }}</td>
                  <td>{{ booking.student_id }}</td>
                  <td>{{ booking.student_name }}</td>
                  <td>{{ booking.examination_name }}</td>
                  <td>{{ booking.slot_id }}</td>
                  <td>{{ booking.slot_date }}</td>

                  <td>
                    {{ booking.Start_time }} - {{ booking.end_time }}
                  </td>

                  <td>{{ booking.booking_status }}</td>

                  <td>
                    <span
                      class="badge"
                      :class="booking.evaluation_status === 'Completed'
                        ? 'bg-success'
                        : 'bg-warning text-dark'"
                    >
                      {{ booking.evaluation_status || 'Pending' }}
                    </span>
                  </td>
                </tr>

                <tr v-if="filteredStudents.length === 0">
                  <td
                    colspan="9"
                    class="text-center text-muted py-4"
                  >
                    No booked students found.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      
<!-- Evaluations -->
<section v-else-if="activeSection === 'evaluations'">
  <h5>Student Evaluations</h5>

  <p class="text-muted">
    Evaluate students booked into your assigned examination slots.
  </p>

  <div class="row mb-3">
    <div class="col-md-5">
      <input
        v-model="evaluationSearch"
        class="form-control"
        placeholder="Search student or examination..."
      />
    </div>

    <div class="col-md-4">
      <select
        v-model="evaluationFilter"
        class="form-select"
      >
        <option value="">All evaluations</option>
        <option value="Pending">Pending</option>
        <option value="Completed">Completed</option>
      </select>
    </div>
  </div>

  <div class="content-card">
    <div class="table-responsive">
      <table class="table table-hover align-middle">
        <thead>
          <tr>
            <th>Booking ID</th>
            <th>Student</th>
            <th>Examination</th>
            <th>Slot Date</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="booking in filteredEvaluations"
            :key="booking.booking_id"
          >
            <td>{{ booking.booking_id }}</td>
            <td>{{ booking.student_name }}</td>
            <td>{{ booking.examination_name }}</td>
            <td>{{ booking.slot_date }}</td>

            <td>
              <span
                class="badge"
                :class="booking.evaluation_status === 'Completed'
                  ? 'bg-success'
                  : 'bg-warning text-dark'"
              >
                {{ booking.evaluation_status || 'Pending' }}
              </span>
            </td>

            <td>
              <button
                class="btn btn-sm btn-primary"
                :disabled="booking.evaluation_status === 'Completed'"
                @click="openEvaluation(booking)"
              >
                Evaluate
              </button>
            </td>
          </tr>

          <tr v-if="filteredEvaluations.length === 0">
            <td colspan="6" class="text-center text-muted py-4">
              No evaluations found.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</section>


      
<!-- Evaluation History -->
<section v-else-if="activeSection === 'history'">
  <h5>Evaluation History</h5>

  <p class="text-muted">
    View evaluations submitted by your examiner account.
  </p>

  <input
    v-model="historySearch"
    class="form-control search-input mb-3"
    placeholder="Search by student, examination or booking ID..."
  />

  <div class="content-card">
    <div class="table-responsive">
      <table class="table table-hover align-middle">
        <thead>
          <tr>
            <th>Booking ID</th>
            <th>Student</th>
            <th>Examination</th>
            <th>Date</th>
            <th>Marks</th>
            <th>Remarks</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="item in filteredHistory"
            :key="item.evaluation_id"
          >
            <td>{{ item.booking_id }}</td>
            <td>{{ item.student_name }}</td>
            <td>{{ item.examination_name }}</td>
            <td>{{ item.slot_date }}</td>
            <td>{{ item.total_marks }}</td>
            <td>{{ item.remarks }}</td>
            <td>
           <span
  class="badge"
  :class="item.result_status === 'Passed'
    ? 'bg-success'
    : 'bg-danger'"
>
  {{ item.result_status }}
</span>
            </td>
          </tr>

          <tr v-if="filteredHistory.length === 0">
            <td colspan="7" class="text-center text-muted py-4">
              No evaluation history found.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</section>


      <!-- Notifications -->
      <section v-else-if="activeSection === 'notifications'">
        <h5>Notifications</h5>

        <p class="text-muted">
          Important updates related to your examinations and assignments.
        </p>

        <div class="content-card">
          <div
            v-for="notification in notifications"
            :key="notification.id"
            class="notification-row"
          >
            <div>
              <strong>{{ notification.title }}</strong>

              <p class="text-muted mb-0">
                {{ notification.message }}
              </p>

              <small class="text-muted">
                {{ notification.created_at }}
              </small>
            </div>
          </div>

          <div
            v-if="notifications.length === 0"
            class="empty-state"
          >
            No notifications available.
          </div>
        </div>
      </section>

      
<!-- Profile -->
<section v-else-if="activeSection === 'profile'">
  <h5>My Profile</h5>

  <div class="content-card profile-card">
    <div class="profile-avatar large">
      {{ initials }}
    </div>

    <h5>{{ profile.full_name || 'Examiner' }}</h5>

    <p class="text-muted">
      {{ profile.email || '-' }}
    </p>

    <p>
      <strong>Account Role:</strong>
      Examiner
    </p>

    <p>
      <strong>Account Status:</strong>
      {{ profile.is_active ? 'Approved' : 'Inactive' }}
    </p>

    <hr />

    <h6>Professional Information</h6>

    <div class="text-start mb-3">
      <label class="form-label">Contact Details</label>
      <input
        v-model="profile.contact_details"
        class="form-control"
        placeholder="Enter contact number"
      />
    </div>

    <div class="text-start mb-3">
      <label class="form-label">Department</label>
      <input
        v-model="profile.department"
        class="form-control"
        placeholder="Enter department"
      />
    </div>

    <div class="text-start mb-3">
      <label class="form-label">Profile Status</label>
      <input
        :value="profile.profile_status || 'PEDNING'"
        class="form-control"
        disabled
      />
    </div>

    <button
      class="btn btn-primary"
      :disabled="saving"
      @click="updateProfile"
    >
      {{ saving ? 'Saving...' : 'Update Profile' }}
    </button>
  </div>
</section>


      <!-- Loading -->
      <div v-if="loading" class="loading-message">
        Loading...
      </div>
    </main>

    <!-- Create / Edit Slot Modal -->
    <div v-if="showSlotForm" class="modal-overlay">
      <div class="modal-panel">
        <div class="d-flex justify-content-between mb-3">
          <h5>
            {{ editingSlot ? 'Update Slot' : 'Create Examination Slot' }}
          </h5>

          <button
            class="btn-close"
            @click="closeSlotForm"
          ></button>
        </div>

        <form @submit.prevent="saveSlot">
          <label class="form-label">Assigned Examination</label>

          <select
            v-model="slotForm.examination_id"
            class="form-select mb-3"
            required
            :disabled="Boolean(editingSlot)"
          >
            <option value="">Select examination</option>

            <option
              v-for="exam in slotEligibleExaminations"
              :key="exam.id"
              :value="String(exam.id)"
            >
              {{ exam.name }} (ID: {{ exam.id }})
            </option>
          </select>

          <label class="form-label">Slot Date</label>

          <input
            v-model="slotForm.slot_date"
            type="date"
            class="form-control mb-3"
            required
          />

          <label class="form-label">Start Time</label>

          <input
            v-model="slotForm.Start_time"
            type="time"
            class="form-control mb-3"
            required
          />

          <label class="form-label">End Time</label>

          <input
            v-model="slotForm.end_time"
            type="time"
            class="form-control mb-3"
            required
          />

          <label class="form-label">Maximum Capacity</label>

          <input
            v-model.number="slotForm.max_capacity"
            type="number"
            min="1"
            class="form-control mb-3"
            required
          />

          <label class="form-label">Meeting Link (Optional)</label>

          <input
            v-model="slotForm.meeting_link"
            type="url"
            class="form-control mb-3"
            placeholder="https://..."
          />

          <div class="d-flex gap-2">
            <button
              class="btn btn-primary"
              type="submit"
              :disabled="saving"
            >
              {{ saving ? 'Saving...' : 'Save Slot' }}
            </button>

            <button
              class="btn btn-secondary"
              type="button"
              @click="closeSlotForm"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Evaluation Modal -->
    <div v-if="showEvaluationForm" class="modal-overlay">
      <div class="modal-panel wide-panel">
        <div class="d-flex justify-content-between mb-3">
          <h5>Evaluate Student</h5>

          <button
            class="btn-close"
            @click="closeEvaluation"
          ></button>
        </div>

        <div
          v-if="selectedBooking"
          class="student-details mb-3"
        >
          <p>
            <strong>Student:</strong>
            {{ selectedBooking.student_name }}
          </p>

          <p>
            <strong>Student ID:</strong>
            {{ selectedBooking.student_id }}
          </p>

          <p>
            <strong>Examination:</strong>
            {{ selectedBooking.examination_name }}
          </p>

          <p>
            <strong>Booking ID:</strong>
            {{ selectedBooking.booking_id }}
          </p>
        </div>

        <div
          v-if="rubrics.length === 0"
          class="alert alert-warning"
        >
          No rubric criteria were returned for this examination.
          Please ask the Admin to configure the examination rubric.
        </div>

        <form @submit.prevent="submitEvaluation">
          <h6>Evaluation Rubric</h6>

          <div
            v-for="rubric in rubrics"
            :key="rubric.id"
            class="rubric-item"
          >
            <div class="d-flex justify-content-between">
              <strong>{{ rubric.criteria }}</strong>

              <span class="text-muted">
                Maximum: {{ rubric.max_marks }}
              </span>
            </div>

            <p class="text-muted small">
              {{ rubric.description }}
            </p>

            <label class="form-label">
              Marks Awarded
            </label>

            <input
              v-model.number="rubricMarks[rubric.id]"
              type="number"
              class="form-control"
              min="0"
              :max="Number(rubric.max_marks)"
              step="0.5"
              required
            />
          </div>

          <div class="total-marks mt-3">
            <strong>Total Marks:</strong>
            {{ calculatedTotalMarks }} / {{ maximumRubricMarks }}
          </div>

          <label class="form-label mt-3">
            Overall Remarks
          </label>

          <textarea
            v-model="evaluationRemarks"
            class="form-control mb-3"
            rows="3"
            placeholder="Enter evaluation remarks..."
            required
          ></textarea>

          <div class="d-flex gap-2">
            <button
              class="btn btn-primary"
              type="submit"
              :disabled="saving || rubrics.length === 0"
            >
              {{ saving ? 'Submitting...' : 'Submit Evaluation' }}
            </button>

            <button
              class="btn btn-secondary"
              type="button"
              @click="closeEvaluation"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import ExaminerOverview from './examiner/ExaminerOverview.vue'
import ExaminerExaminations from './examiner/ExaminerExaminations.vue'

const router = useRouter()

const API = 'http://localhost:5000/api/examiner'

// Sidebar menu
const menu = [
  { key: 'dashboard', label: 'Dashboard' },
  { key: 'examinations', label: 'Assigned Examinations' },
  { key: 'slots', label: 'My Examination Slots' },
  { key: 'students', label: 'Booked Students' },
  { key: 'evaluations', label: 'Evaluate Students' },
  { key: 'history', label: 'Evaluation History' },
  { key: 'notifications', label: 'Notifications' },
  { key: 'profile', label: 'My Profile' }
]

// General state
const activeSection = ref('dashboard')
const loading = ref(false)
const saving = ref(false)
const message = ref('')
const error = ref('')

// Profile
const profile = ref({
  id: '',
  full_name: '',
  email: '',
  is_active: false,
  contact_details: '',
  department: '',
  profile_status: ''
})

// Dashboard statistics
const stats = ref({
  assigned_examinations: 0,
  created_slots: 0,
  students_booked: 0,
  pending_evaluations: 0,
  completed_evaluations: 0
})

// Data arrays
const assignedExaminations = ref([])
const slots = ref([])
const bookings = ref([])
const evaluations = ref([])
const notifications = ref([])

// Selected records
const selectedExam = ref(null)
const selectedBooking = ref(null)

// Search filters
const examSearch = ref('')
const slotSearch = ref('')
const studentSearch = ref('')
const studentExamFilter = ref('')
const evaluationSearch = ref('')
const evaluationFilter = ref('')
const historySearch = ref('')

// Slot modal
const showSlotForm = ref(false)
const editingSlot = ref(null)

const slotForm = ref({
  examination_id: '',
  slot_date: '',
  Start_time: '',
  end_time: '',
  max_capacity: 1,
  meeting_link: ''
})

// Evaluation modal
const showEvaluationForm = ref(false)
const rubrics = ref([])
const rubricMarks = ref({})
const evaluationRemarks = ref('')

// Current page title
const currentTitle = computed(() => {
  if (activeSection.value === 'exam-details') {
    return 'Examination Details'
  }

  const item = menu.find(
    entry => entry.key === activeSection.value
  )

  return item ? item.label : 'Examiner Dashboard'
})

// Examiner initials
const initials = computed(() => {
  const name = profile.value.full_name || 'Examiner'

  return name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map(part => part[0].toUpperCase())
    .join('')
})

// Upcoming examinations
const upcomingExaminations = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)

  return assignedExaminations.value.filter(exam => {
    if (!exam.next_slot_date) return false

    const date = new Date(
      `${exam.next_slot_date}T00:00:00`
    )

    return !Number.isNaN(date.getTime()) && date >= today
  })
})

// Filter examinations
const filteredExaminations = computed(() => {
  const query = examSearch.value.trim().toLowerCase()

  if (!query) {
    return assignedExaminations.value
  }

  return assignedExaminations.value.filter(exam =>
    String(exam.id).includes(query) ||
    String(exam.name || '').toLowerCase().includes(query)
  )
})

// Examinations accepting slot creation
const slotEligibleExaminations = computed(() => {
  return assignedExaminations.value.filter(exam =>
    isSlotCreationOpen(exam)
  )
})

const canCreateAnySlot = computed(() => {
  return slotEligibleExaminations.value.length > 0
})

// Filter slots
const filteredSlots = computed(() => {
  let result = slots.value

  if (slotSearch.value.trim()) {
    const query = slotSearch.value.trim().toLowerCase()

    result = result.filter(slot =>
      String(slot.slot_id || '').toLowerCase().includes(query) ||
      String(slot.examination_name || '').toLowerCase().includes(query)
    )
  }

  return result
})

// Filter booked students
const filteredStudents = computed(() => {
  let result = bookings.value

  if (studentSearch.value.trim()) {
    const query = studentSearch.value.toLowerCase()

    result = result.filter(booking =>
      String(booking.student_id).includes(query) ||
      String(booking.student_name || '').toLowerCase().includes(query)
    )
  }

  if (studentExamFilter.value) {
    result = result.filter(booking =>
      String(booking.examination_id) === studentExamFilter.value
    )
  }

  return result
})

// Filter evaluations

const filteredEvaluations = computed(() => {
  let result = bookings.value

  if (evaluationSearch.value.trim()) {
    const query = evaluationSearch.value.trim().toLowerCase()

    result = result.filter(booking =>
      String(booking.student_name || '').toLowerCase().includes(query) ||
      String(booking.examination_name || '').toLowerCase().includes(query) ||
      String(booking.booking_id).includes(query)
    )
  }

  if (evaluationFilter.value) {
    result = result.filter(booking =>
      booking.evaluation_status === evaluationFilter.value
    )
  }

  return result
})


// Filter evaluation history

const filteredHistory = computed(() => {
  let result = evaluations.value

  if (historySearch.value.trim()) {
    const query = historySearch.value.trim().toLowerCase()

    result = result.filter(item =>
      String(item.booking_id).includes(query) ||
      String(item.student_name || '').toLowerCase().includes(query) ||
      String(item.examination_name || '').toLowerCase().includes(query)
    )
  }

  return result
})


// Maximum rubric marks
const maximumRubricMarks = computed(() => {
  return rubrics.value.reduce((total, rubric) => {
    return total + Number(rubric.max_marks || 0)
  }, 0)
})

// Total marks awarded
const calculatedTotalMarks = computed(() => {
  return rubrics.value.reduce((total, rubric) => {
    return total + Number(rubricMarks.value[rubric.id] || 0)
  }, 0)
})

// Evaluation percentage
const evaluationPercentage = computed(() => {
  const total =
    stats.value.pending_evaluations +
    stats.value.completed_evaluations

  if (total === 0) return 0

  return Math.round(
    (stats.value.completed_evaluations / total) * 100
  )
})

// Clear messages
function clearMessages() {
  message.value = ''
  error.value = ''
}

// Common API request function
async function apiRequest(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    credentials: 'include',
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {})
    }
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(
      data.error ||
      data.message ||
      `Request failed (${response.status})`
    )
  }

  return data
}

// Extract arrays from API responses
function getArray(data) {
  if (Array.isArray(data)) return data

  return (
    data.records ||
    data.data ||
    data.items ||
    data.slots ||
    data.examinations ||
    data.students ||
    data.bookings ||
    data.rubrics ||
    data.notifications ||
    []
  )
}

// Normalize rubric response fields
function normalizeRubric(rubric) {
  return {
    ...rubric,
    id: rubric.id ??
      rubric.exam_rubric_id ??
      rubric.rubric_id,

    criteria: rubric.criteria ??
      rubric.criterion_name ??
      rubric.criterion
  }
}

async function loadProfile() {
  const data = await apiRequest('/profile')

  profile.value = {
    ...profile.value,
    ...(data.profile || data)
  }
}
async function updateProfile() {
  saving.value = true
  clearMessages()

  try {
    const data = await apiRequest('/profile', {
      method: 'PUT',
      body: JSON.stringify({
        contact_details: profile.value.contact_details,
        department: profile.value.department
      })
    })

    message.value = data.message

    await loadProfile()

  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}
// Load dashboard statistics
async function loadDashboard() {
  const data = await apiRequest('/dashboard')

  stats.value = {
    assigned_examinations:
      data.assigned_examinations ?? 0,

    created_slots:
      data.total_slots ?? data.created_slots ?? 0,

    students_booked:
      data.booked_students ?? data.students_booked ?? 0,

    pending_evaluations:
      data.pending_evaluations ?? 0,

    completed_evaluations:
      data.completed_evaluations ?? 0
  }
}

// Load assigned examinations
async function loadExaminations() {
  const data = await apiRequest('/examinations')
  assignedExaminations.value = getArray(data)
}

// Load examiner slots
async function loadSlots() {
  const data = await apiRequest('/examination_slots')

  slots.value = getArray(data).map(slot => ({
    ...slot,
    slot_id: slot.slot_id ?? slot.id
  }))
}

// Load booked students
async function loadBookings() {
  const data = await apiRequest('/booked-students')
  bookings.value = getArray(data)

  // Fetch submitted evaluation history
  const historyData = await apiRequest('/evaluation-history')
  evaluations.value = historyData.evaluations || []

  // Identify evaluated booking IDs
  const evaluatedIds = new Set(
    evaluations.value.map(item => Number(item.booking_id))
  )

  // Add evaluation status to every booking
  bookings.value = bookings.value.map(booking => ({
    ...booking,
    evaluation_status: evaluatedIds.has(Number(booking.booking_id))
      ? 'Completed'
      : 'Pending'
  }))
}

// Load evaluation history
async function loadEvaluationHistory() {
  const data = await apiRequest('/evaluation-history')
  evaluations.value = data.evaluations || []
}

// Load notifications
async function loadNotifications() {
  const data = await apiRequest('/notifications')
  notifications.value = getArray(data)
}

// Load initial dashboard data
async function loadAllDashboardData() {
  loading.value = true
  clearMessages()

  const tasks = [
    loadProfile(),
    loadDashboard(),
    loadExaminations(),
    loadSlots(),
    loadBookings()
  ]

  const results = await Promise.allSettled(tasks)

  const failed = results.find(
    result => result.status === 'rejected'
  )

  if (failed) {
    error.value =
      failed.reason?.message ||
      'Some dashboard information could not be loaded.'
  }

  loading.value = false
}

// Open sidebar section
async function openSection(section) {
  activeSection.value = section
  clearMessages()

  loading.value = true

  try {
    if (section === 'dashboard') {
      await loadAllDashboardData()
      return
    }

    if (section === 'examinations') {
      await loadExaminations()
    } else if (section === 'slots') {
      await Promise.all([
        loadExaminations(),
        loadSlots()
      ])
    } else if (
      section === 'students' ||
      section === 'evaluations'
    ) {
      await loadBookings()
    } else if (section === 'history') {
      await loadEvaluationHistory()
    } else if (section === 'notifications') {
      await loadNotifications()
    } else if (section === 'profile') {
      await loadProfile()
    }
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

// Refresh current section
async function refreshCurrent() {
  await openSection(activeSection.value)
}

// View examination details
function viewExamination(exam) {
  selectedExam.value = exam
  activeSection.value = 'exam-details'
}

// Parse date and time
function parseDateTime(value) {
  if (!value) return null

  const date = new Date(value)

  return Number.isNaN(date.getTime()) ? null : date
}

// Check whether slot creation is open
function isSlotCreationOpen(exam) {
  if (exam.status && exam.status !== 'Slot Creation') {
    return false
  }

  const now = new Date()

  const start = parseDateTime(
    exam.slot_creation_start
  )

  const end = parseDateTime(
    exam.slot_creation_end
  )

  if (!start || !end) return false

  return now >= start && now <= end
}

// Check whether student booking has started
function isBookingStarted(exam) {
  const now = new Date()

  const start = parseDateTime(
    exam.slot_booking_start
  )

  if (!start) return false

  return now >= start
}

// Check whether a slot can be modified
function canModifySlot(slot) {
  const exam = assignedExaminations.value.find(
    item => Number(item.id) === Number(slot.examination_id)
  )

  if (!exam || isBookingStarted(exam)) {
    return false
  }

  if (!isSlotCreationOpen(exam)) {
    return false
  }

  return Number(slot.booked_count ?? 0) === 0
}

// Open create slot modal
function openCreateSlot() {
  if (!canCreateAnySlot.value) {
    error.value =
      'There is no assigned examination currently accepting slot creation.'

    return
  }

  editingSlot.value = null

  slotForm.value = {
    examination_id: '',
    slot_date: '',
    Start_time: '',
    end_time: '',
    max_capacity: 1,
    meeting_link: ''
  }

  showSlotForm.value = true
}

// Open edit slot modal
function openEditSlot(slot) {
  if (!canModifySlot(slot)) {
    error.value =
      'This slot cannot be modified after student booking starts or students have booked it.'

    return
  }

  editingSlot.value = slot

  slotForm.value = {
    examination_id: String(slot.examination_id),
    slot_date: slot.slot_date || '',
    Start_time: slot.Start_time || '',
    end_time: slot.end_time || '',
    max_capacity: Number(slot.max_capacity || 1),
    meeting_link: slot.meeting_link || ''
  }

  showSlotForm.value = true
}

// Close slot modal
function closeSlotForm() {
  showSlotForm.value = false
  editingSlot.value = null
}

// Create or update slot
async function saveSlot() {
  clearMessages()

  if (slotForm.value.end_time <= slotForm.value.Start_time) {
    error.value = 'End time must be later than start time.'
    return
  }

  const exam = assignedExaminations.value.find(
    item =>
      Number(item.id) ===
      Number(slotForm.value.examination_id)
  )

  if (!exam || !isSlotCreationOpen(exam)) {
    error.value =
      'Slot creation is not open for this examination.'

    return
  }

  saving.value = true

  try {
    const isEditing = Boolean(editingSlot.value)

    const path = isEditing
      ? `/examination_slots/${editingSlot.value.slot_id}`
      : '/examination_slots'

    await apiRequest(path, {
      method: isEditing ? 'PUT' : 'POST',
      body: JSON.stringify(slotForm.value)
    })

    message.value = isEditing
      ? 'Slot updated successfully.'
      : 'Slot created successfully.'

    closeSlotForm()

    await Promise.all([
      loadSlots(),
      loadDashboard()
    ])
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}

// Delete slot
async function deleteSlot(slot) {
  if (!canModifySlot(slot)) {
    error.value =
      'This slot cannot be removed after booking starts or students have booked it.'

    return
  }

  if (!confirm(
    `Are you sure you want to remove slot ${slot.slot_id}?`
  )) {
    return
  }

  clearMessages()
  saving.value = true

  try {
    await apiRequest(
      `/examination_slots/${slot.slot_id}`,
      {
        method: 'DELETE'
      }
    )

    message.value = 'Slot removed successfully.'

    await Promise.all([
      loadSlots(),
      loadDashboard()
    ])
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}

// Open evaluation modal
async function openEvaluation(booking) {
  selectedBooking.value = booking
  rubricMarks.value = {}
  evaluationRemarks.value = ''
  rubrics.value = []

  clearMessages()
  loading.value = true

  try {
    const data = await apiRequest(
      `/bookings/${booking.booking_id}/rubrics`
    )

    rubrics.value = getArray(data).map(normalizeRubric)

    for (const rubric of rubrics.value) {
      rubricMarks.value[rubric.id] = ''
    }

    showEvaluationForm.value = true
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

// Close evaluation modal
function closeEvaluation() {
  showEvaluationForm.value = false
  selectedBooking.value = null
  rubrics.value = []
  rubricMarks.value = {}
  evaluationRemarks.value = ''
}

// Submit evaluation
async function submitEvaluation() {
  clearMessages()

  if (!selectedBooking.value) return

  if (!evaluationRemarks.value.trim()) {
    error.value = 'Please enter evaluation remarks.'
    return
  }

  for (const rubric of rubrics.value) {
    const mark = rubricMarks.value[rubric.id]

    if (
      mark === '' ||
      mark === null ||
      mark === undefined
    ) {
      error.value =
        `Please enter marks for ${rubric.criteria}.`

      return
    }

    if (
      Number(mark) < 0 ||
      Number(mark) > Number(rubric.max_marks)
    ) {
      error.value =
        `Marks for ${rubric.criteria} must be between 0 and ${rubric.max_marks}.`

      return
    }
  }

  if (
    calculatedTotalMarks.value >
    maximumRubricMarks.value
  ) {
    error.value =
      'Total marks cannot exceed the maximum rubric marks.'

    return
  }

  saving.value = true

  try {
const payload = {
  criteria: rubrics.value.map(rubric => ({
    rubric_id: Number(rubric.id),
    marks_obtained: Number(rubricMarks.value[rubric.id])
  })),

  remarks: evaluationRemarks.value.trim()
}

    await apiRequest(
      `/bookings/${selectedBooking.value.booking_id}/evaluate`,
      {
        method: 'POST',
        body: JSON.stringify(payload)
      }
    )

    message.value = 'Evaluation submitted successfully.'

    closeEvaluation()

   await Promise.all([
  loadBookings(),
  loadDashboard()
])
  } catch (err) {
    error.value = err.message
  } finally {
    saving.value = false
  }
}

// Logout
async function logout() {
  try {
    await apiRequest('/logout', {
      method: 'POST',
      body: JSON.stringify({})
    })
  } catch (err) {
    // Continue to login if logout endpoint is unavailable.
  }

  router.push('/login')
}

// Initial dashboard loading
onMounted(() => {
  loadAllDashboardData()
})
</script>

<style scoped>
.examiner-layout {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
}

.sidebar {
  width: 250px;
  min-width: 250px;
  background: #17243a;
  padding: 24px 15px;
  display: flex;
  flex-direction: column;
}

.profile-mini {
  display: flex;
  align-items: center;
  gap: 12px;
  color: white;
}

.profile-mini strong {
  display: block;
  font-size: 14px;
}

.profile-mini small {
  display: block;
  color: #aebed1;
}

.profile-avatar {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: #456b98;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

.profile-avatar.large {
  width: 70px;
  height: 70px;
  font-size: 23px;
  margin: 0 auto 15px;
}

.nav-item {
  width: 100%;
  border: none;
  background: transparent;
  color: #d8e0ec;
  text-align: left;
  padding: 12px 14px;
  border-radius: 7px;
  margin-bottom: 5px;
  cursor: pointer;
}

.nav-item:hover,
.nav-item.active {
  background: #304866;
  color: white;
}

.logout {
  margin-top: auto;
  color: #ffb6b6;
}

.main-content {
  flex: 1;
  min-width: 0;
  padding: 28px;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.profile-name {
  color: #344b68;
  font-weight: 600;
}

.content-card {
  background: white;
  border: 1px solid #e5e9ef;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 2px 7px rgba(0, 0, 0, 0.035);
}

.section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18px;
}

.status-pill {
  display: inline-block;
  background: #e8f0fa;
  color: #31577f;
  padding: 4px 9px;
  border-radius: 20px;
  font-size: 12px;
}

.table thead th {
  background: #eaf0f7;
  color: #263c58;
  white-space: nowrap;
}

.table td {
  white-space: nowrap;
}

.search-input {
  max-width: 500px;
}

.empty-state {
  color: #77869a;
  padding: 25px 5px;
  text-align: center;
}

.notification-row {
  padding: 14px 0;
  border-bottom: 1px solid #edf0f4;
}

.profile-card {
  max-width: 550px;
  text-align: center;
  padding: 30px;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(12, 22, 38, 0.55);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
  z-index: 1000;
}

.modal-panel {
  width: 100%;
  max-width: 550px;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 10px 35px rgba(0, 0, 0, 0.2);
}

.wide-panel {
  max-width: 700px;
}

.student-details {
  background: #f4f7fb;
  border-radius: 8px;
  padding: 15px;
}

.student-details p {
  margin-bottom: 6px;
}

.rubric-item {
  padding: 15px 0;
  border-bottom: 1px solid #e9edf2;
}

.total-marks {
  background: #edf3fa;
  border-radius: 8px;
  padding: 12px;
}

.loading-message {
  color: #53657c;
  margin-top: 15px;
}

@media (max-width: 850px) {
  .examiner-layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
    min-width: 0;
  }

  .main-content {
    padding: 18px;
  }

  .topbar,
  .section-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }
}
</style>
