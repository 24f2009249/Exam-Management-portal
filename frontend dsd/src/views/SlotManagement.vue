
<template>
  <div class="slot-management">

    <!-- PAGE HEADER -->
    <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-4">
      <div>
        <h4>Slot Management</h4>
        <p class="text-muted mb-0">
          Manage examiner assignments, slot creation and examination slots.
        </p>
      </div>

      <button class="btn btn-outline-secondary" @click="loadAll">
        Refresh
      </button>
    </div>

    <!-- STATISTICS -->
    <div class="row g-3 mb-4">
      <div class="col-md-3">
        <div class="card stat-card">
          <h6>Total Slots</h6>
          <h3>{{ slots.length }}</h3>
        </div>
      </div>

      <div class="col-md-3">
        <div class="card stat-card">
          <h6>Available Slots</h6>
          <h3>{{ availableSlots }}</h3>
        </div>
      </div>

      <div class="col-md-3">
        <div class="card stat-card">
          <h6>Fully Booked</h6>
          <h3>{{ fullSlots }}</h3>
        </div>
      </div>

      <div class="col-md-3">
        <div class="card stat-card">
          <h6>Booked Students</h6>
          <h3>{{ totalBookings }}</h3>
        </div>
      </div>
    </div>

    <!-- MESSAGES -->
    <div v-if="message" class="alert alert-success">
      {{ message }}
    </div>

    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <!-- EXAMINER SLOT CREATION CONTROL -->
    <div class="card shadow-sm p-4 mb-4">
      <h5 class="mb-3">Examiner Slot Creation</h5>

      <p class="text-muted">
        Select an examination to open or close its slot-creation period.
      </p>

      <div class="row align-items-end">
        <div class="col-md-6 mb-3">
          <label class="form-label">Select Examination</label>

          <select
            v-model="selectedExaminationId"
            class="form-select"
          >
            <option value="">Select Examination</option>

            <option
              v-for="exam in examinations"
              :key="exam.id"
              :value="String(exam.id)"
            >
              {{ exam.name }}
            </option>
          </select>
        </div>

        <div class="col-md-3 mb-3">
          <label class="form-label">Current Status</label>

          <div>
            <span
              class="badge"
              :class="selectedExamStatus === 'Slot Creation'
                ? 'bg-success'
                : 'bg-secondary'"
            >
              {{ selectedExamStatus || 'Not selected' }}
            </span>
          </div>
        </div>

        <div class="col-md-3 mb-3">
          <div class="d-flex gap-2">
            <button
              class="btn btn-success flex-fill"
              :disabled="
                !selectedExamination ||
                !canOpenSlotCreation ||
                updatingControl
              "
              @click="updateSlotCreation(true)"
            >
              Open
            </button>

            <button
              class="btn btn-danger flex-fill"
              :disabled="
                !selectedExamination ||
                !canCloseSlotCreation ||
                updatingControl
              "
              @click="updateSlotCreation(false)"
            >
              Close
            </button>
          </div>
        </div>
      </div>

      <small class="text-muted">
        Slot creation is controlled separately for each examination.
      </small>
    </div>

    <!-- EXAMINER ASSIGNMENT -->
    <div class="card shadow-sm p-4 mb-4">
      <h5 class="mb-2">Assign Examiners to Examinations</h5>

      <p class="text-muted">
        Assign approved examiners to examinations before they create slots.
      </p>

      <form @submit.prevent="assignExaminer">
        <div class="row align-items-end">

          <div class="col-md-5 mb-3">
            <label class="form-label">Select Examination</label>

            <select
              v-model="assignmentForm.examination_id"
              class="form-select"
              required
            >
              <option value="">Select Examination</option>

              <option
                v-for="exam in examinations"
                :key="exam.id"
                :value="String(exam.id)"
              >
                {{ exam.name }}
              </option>
            </select>
          </div>

          <div class="col-md-5 mb-3">
            <label class="form-label">Select Examiner</label>

            <select
              v-model="assignmentForm.examiner_id"
              class="form-select"
              required
            >
              <option value="">Select Approved Examiner</option>

              <option
                v-for="examiner in approvedExaminers"
                :key="examiner.id"
                :value="String(examiner.id)"
              >
                {{ examiner.full_name }}
              </option>
            </select>
          </div>

          <div class="col-md-2 mb-3">
            <button
              type="submit"
              class="btn btn-primary w-100"
              :disabled="assigning"
            >
              {{ assigning ? 'Assigning...' : 'Assign' }}
            </button>
          </div>

        </div>
      </form>

      <hr>

      <h6 class="mb-3">Existing Examiner Assignments</h6>

      <div v-if="assignments.length === 0" class="text-muted">
        No examiner assignments found.
      </div>

      <div v-else class="table-responsive">
        <table class="table table-bordered table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>Examination</th>
              <th>Assigned Examiner</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="assignment in assignments"
              :key="assignment.id"
            >
              <td>{{ assignment.examination_name }}</td>
              <td>{{ assignment.examiner_name }}</td>
              <td>
                <span class="badge bg-success">Assigned</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ALL SLOTS -->
    <div class="card shadow-sm p-4">
      <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
        <div>
          <h5>All Examination Slots</h5>
          <p class="text-muted mb-0">
            View slots created by assigned examiners.
          </p>
        </div>

        <span class="text-muted">
          Total: {{ filteredSlots.length }}
        </span>
      </div>

      <!-- SEARCH AND FILTER -->
      <div class="row mb-3">
        <div class="col-md-8 mb-2">
          <input
            v-model="searchQuery"
            type="text"
            class="form-control"
            placeholder="Search examination or examiner..."
          >
        </div>

        <div class="col-md-4 mb-2">
          <select v-model="statusFilter" class="form-select">
            <option value="All">All Statuses</option>
            <option value="Available">Available</option>
            <option value="Full">Full</option>
            <option value="Cancelled">Cancelled</option>
            <option value="Completed">Completed</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="text-center p-4">
        Loading examination slots...
      </div>

      <div v-else-if="filteredSlots.length === 0" class="text-center p-4">
        No examination slots found.
      </div>

      <div v-else class="table-responsive">
        <table class="table table-bordered table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Examination</th>
              <th>Examiner</th>
              <th>Date</th>
              <th>Start Time</th>
              <th>End Time</th>
              <th>Capacity</th>
              <th>Available Seats</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="slot in filteredSlots"
              :key="slot.slot_id"
            >
              <td>{{ slot.slot_id }}</td>
              <td>{{ slot.examination_name }}</td>
              <td>{{ slot.examiner_name }}</td>
              <td>{{ slot.slot_date || '-' }}</td>
              <td>{{ slot.Start_time || '-' }}</td>
              <td>{{ slot.end_time || '-' }}</td>
              <td>{{ slot.max_capacity }}</td>
              <td>{{ slot.seats_left }}</td>

              <td>
                <span
                  class="badge"
                  :class="statusClass(slot.status)"
                >
                  {{ slot.status }}
                </span>
              </td>

              <td>
                <button
                  class="btn btn-sm btn-outline-primary"
                  @click="viewSlotDetails(slot)"
                >
                  View Details
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- SINGLE SLOT DETAILS -->
    <div
      v-if="selectedSlot"
      class="details-backdrop"
      @click.self="selectedSlot = null"
    >
      <div class="details-modal">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 class="mb-0">Examination Slot Details</h5>

          <button
            class="btn-close"
            aria-label="Close"
            @click="selectedSlot = null"
          ></button>
        </div>

        <hr>

        <div class="detail-row">
          <strong>Slot ID</strong>
          <span>{{ selectedSlot.slot_id }}</span>
        </div>

        <div class="detail-row">
          <strong>Examination</strong>
          <span>{{ selectedSlot.examination_name || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Examination Type</strong>
          <span>{{ selectedSlot.exam_type || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Examiner</strong>
          <span>{{ selectedSlot.examiner_name || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Examiner ID</strong>
          <span>{{ selectedSlot.examiner_id || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Examination ID</strong>
          <span>{{ selectedSlot.examination_id || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Date</strong>
          <span>{{ selectedSlot.slot_date || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Start Time</strong>
          <span>{{ selectedSlot.Start_time || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>End Time</strong>
          <span>{{ selectedSlot.end_time || '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Maximum Capacity</strong>
          <span>{{ selectedSlot.max_capacity ?? '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Available Seats</strong>
          <span>{{ selectedSlot.seats_left ?? '-' }}</span>
        </div>

        <div class="detail-row">
          <strong>Status</strong>
          <span>
            <span
              class="badge"
              :class="statusClass(selectedSlot.status)"
            >
              {{ selectedSlot.status }}
            </span>
          </span>
        </div>

        <div class="text-end mt-4">
          <button
            class="btn btn-secondary"
            @click="selectedSlot = null"
          >
            Close
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://localhost:5000/api/admin'

// DATA
const slots = ref([])
const examinations = ref([])
const examiners = ref([])
const assignments = ref([])

const loading = ref(false)
const assigning = ref(false)
const updatingControl = ref(false)

const message = ref('')
const error = ref('')

const searchQuery = ref('')
const statusFilter = ref('All')

// SELECTED EXAMINATION
const selectedExaminationId = ref('')

// SELECTED SLOT DETAILS
const selectedSlot = ref(null)

// ASSIGNMENT FORM
const assignmentForm = ref({
  examination_id: '',
  examiner_id: ''
})

// SELECTED EXAMINATION OBJECT
const selectedExamination = computed(() => {
  return examinations.value.find(
    exam => String(exam.id) === String(selectedExaminationId.value)
  ) || null
})

// EXAMINATION STATUS
const selectedExamStatus = computed(() => {
  return selectedExamination.value?.status || ''
})

const canOpenSlotCreation = computed(() => {
  return ![
    'Slot Creation',
    'Booking Open',
    'Closed',
    'Completed',
    'Published'
  ].includes(selectedExamStatus.value)
})

const canCloseSlotCreation = computed(() => {
  return selectedExamStatus.value === 'Slot Creation'
})

// APPROVED EXAMINERS
const approvedExaminers = computed(() => {
  return examiners.value.filter(examiner =>
    examiner.is_active === 1 ||
    examiner.is_active === true
  )
})

// STATISTICS
const availableSlots = computed(() => {
  return slots.value.filter(slot =>
    slot.status === 'Available'
  ).length
})

const fullSlots = computed(() => {
  return slots.value.filter(slot =>
    slot.status === 'Full'
  ).length
})

const totalBookings = computed(() => {
  return slots.value.reduce((total, slot) => {
    const capacity = Number(slot.max_capacity || 0)
    const seatsLeft = Number(slot.seats_left || 0)

    return total + Math.max(0, capacity - seatsLeft)
  }, 0)
})

// FILTER SLOTS
const filteredSlots = computed(() => {
  return slots.value.filter(slot => {
    const search = searchQuery.value.toLowerCase()

    const matchesSearch =
      String(slot.examination_name || '')
        .toLowerCase().includes(search) ||
      String(slot.examiner_name || '')
        .toLowerCase().includes(search)

    const matchesStatus =
      statusFilter.value === 'All' ||
      slot.status === statusFilter.value

    return matchesSearch && matchesStatus
  })
})

// API REQUEST HELPER
async function apiRequest(endpoint, options = {}) {
  let response

  try {
    response = await fetch(`${API_URL}${endpoint}`, {
      credentials: 'include',
      ...options,
      headers: {
        ...(options.body ? { 'Content-Type': 'application/json' } : {}),
        ...options.headers
      }
    })
  } catch (err) {
    throw new Error(
      'Cannot connect to the backend. Check that Flask is running and that CORS/session settings allow this frontend request.'
    )
  }

  let result = {}

  try {
    result = await response.json()
  } catch (err) {
    throw new Error(`Backend returned an invalid response (${response.status}).`)
  }

  if (!response.ok) {
    throw new Error(result.error || 'Request failed.')
  }

  return result
}

// LOAD SLOTS
async function getSlots() {
  const result = await apiRequest('/slots')
  slots.value = result.slots || []
}

// LOAD EXAMINATIONS
async function getExaminations() {
  const result = await apiRequest('/examinations')
  examinations.value = result.examinations || []

  if (
    !selectedExaminationId.value &&
    examinations.value.length > 0
  ) {
    selectedExaminationId.value = String(examinations.value[0].id)
  }
}

// LOAD EXAMINERS
async function getExaminers() {
  const result = await apiRequest('/examiners')
  examiners.value = result.examiners || []
}

// LOAD ASSIGNMENTS
async function getAssignments() {
  const result = await apiRequest('/examination-assignments')
  assignments.value = result.assignments || []
}

// LOAD ALL DATA
async function loadAll() {
  loading.value = true
  message.value = ''
  error.value = ''

  try {
    await Promise.all([
      getSlots(),
      getExaminations(),
      getExaminers(),
      getAssignments()
    ])
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

// ASSIGN EXAMINER TO EXAMINATION
async function assignExaminer() {
  assigning.value = true
  message.value = ''
  error.value = ''

  try {
    await apiRequest('/examination-assignments', {
      method: 'POST',
      body: JSON.stringify({
        examination_id: Number(assignmentForm.value.examination_id),
        examiner_id: Number(assignmentForm.value.examiner_id)
      })
    })

    message.value = 'Examiner assigned successfully.'

    assignmentForm.value = {
      examination_id: '',
      examiner_id: ''
    }

    await getAssignments()
  } catch (err) {
    error.value = err.message
  } finally {
    assigning.value = false
  }
}

// OPEN OR CLOSE SLOT CREATION FOR SELECTED EXAMINATION
async function updateSlotCreation(open) {
  if (!selectedExamination.value) {
    error.value = 'Please select an examination.'
    return
  }

  updatingControl.value = true
  message.value = ''
  error.value = ''

  const examinationId = selectedExamination.value.id

  const action = open
    ? 'open-slot-creation'
    : 'close-slot-creation'

  try {
    await apiRequest(
      `/examinations/${examinationId}/${action}`,
      {
        method: 'PUT'
      }
    )

    // Update the selected examination status locally
    selectedExamination.value.status = open
      ? 'Slot Creation'
      : 'Draft'

    message.value = open
      ? 'Examiner slot creation opened successfully.'
      : 'Examiner slot creation closed successfully.'

    // Refresh examination data from backend
    await getExaminations()
  } catch (err) {
    error.value = err.message
  } finally {
    updatingControl.value = false
  }
}

// VIEW INDIVIDUAL SLOT DETAILS
function viewSlotDetails(slot) {
  selectedSlot.value = slot
}

// STATUS BADGE
function statusClass(status) {
  if (status === 'Available') return 'bg-success'
  if (status === 'Full') return 'bg-warning text-dark'
  if (status === 'Cancelled') return 'bg-danger'
  if (status === 'Completed') return 'bg-secondary'

  return 'bg-light text-dark'
}

// INITIAL LOAD
onMounted(() => {
  loadAll()
})
</script>

<style scoped>
.slot-management {
  width: 100%;
}

.stat-card {
  border: none;
  border-radius: 10px;
  padding: 22px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.stat-card h6 {
  color: #6c757d;
}

.stat-card h3 {
  margin-top: 12px;
  font-weight: 700;
}

.table td,
.table th {
  vertical-align: middle;
  white-space: nowrap;
}

.details-backdrop {
  position: fixed;
  inset: 0;
  z-index: 1050;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.details-modal {
  background: white;
  width: 100%;
  max-width: 600px;
  max-height: 85vh;
  overflow-y: auto;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 5px 25px rgba(0, 0, 0, 0.2);
}

.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding: 11px 0;
  border-bottom: 1px solid #eee;
}

.detail-row strong {
  color: #495057;
}

.detail-row span {
  text-align: right;
}

@media (max-width: 768px) {
  .stat-card {
    padding: 16px;
  }

  .detail-row {
    flex-direction: column;
    gap: 4px;
  }

  .detail-row span {
    text-align: left;
  }
}
</style>
