
<template>
  <div class="container-fluid py-3">

    <div class="d-flex justify-content-between align-items-center mb-4 flex-wrap gap-2">
      <div>
        <h3>Examinations Management</h3>
        <p class="text-muted mb-0">Create and manage course examinations.</p>
      </div>

      <button class="btn btn-primary" @click="openAddForm">
        + Add Examination
      </button>
    </div>

    <div v-if="errorMessage" class="alert alert-danger">
      {{ errorMessage }}
    </div>

    <div v-if="successMessage" class="alert alert-success">
      {{ successMessage }}
    </div>

    <!-- CREATE / EDIT FORM -->
    <div v-if="showForm" class="card shadow-sm mb-4">
      <div class="card-header">
        <h5 class="mb-0">
          {{ editingId ? 'Edit Examination' : 'Create New Examination' }}
        </h5>
      </div>

      <div class="card-body">
        <form @submit.prevent="saveExamination">
          <div class="row g-3">

            <div class="col-md-6">
              <label class="form-label">Course</label>
              <select v-model="form.course_id" class="form-select" required>
                <option value="">Select Course</option>
                <option
                  v-for="course in courses"
                  :key="course.id"
                  :value="String(course.id)"
                >
                  {{ course.code }} - {{ course.name }}
                </option>
              </select>
            </div>

            <div class="col-md-6">
              <label class="form-label">Examination Name</label>
              <input
                v-model="form.name"
                type="text"
                class="form-control"
                placeholder="Enter examination name"
                required
              />
            </div>

            <div class="col-md-6">
              <label class="form-label">Examination Type</label>
              <select v-model="form.exam_type" class="form-select" required>
                <option value="">Select Type</option>
                <option value="Viva">Viva</option>
                <option value="Practical">Practical</option>
                <option value="Project Demo">Project Demo</option>
                <option value="Assessment">Assessment</option>
              </select>
            </div>

            <div class="col-md-3">
              <label class="form-label">Duration (Minutes)</label>
              <input
                v-model.number="form.duration_min"
                type="number"
                min="1"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-3">
              <label class="form-label">Maximum Marks</label>
              <input
                v-model.number="form.max_marks"
                type="number"
                min="1"
                step="0.5"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-6">
              <label class="form-label">Slot Creation Start</label>
              <input
                v-model="form.slot_creation_start"
                type="datetime-local"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-6">
              <label class="form-label">Slot Creation End</label>
              <input
                v-model="form.slot_creation_end"
                type="datetime-local"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-6">
              <label class="form-label">Slot Booking Start</label>
              <input
                v-model="form.slot_booking_start"
                type="datetime-local"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-6">
              <label class="form-label">Slot Booking End</label>
              <input
                v-model="form.slot_booking_end"
                type="datetime-local"
                class="form-control"
                required
              />
            </div>

            <div class="col-12">
              <label class="form-label">Instructions</label>
              <textarea
                v-model="form.instruction"
                class="form-control"
                rows="3"
                placeholder="Enter examination instructions"
              ></textarea>
            </div>

          </div>

          <div class="mt-4 d-flex gap-2">
            <button
              type="submit"
              class="btn btn-success"
              :disabled="saving"
            >
              {{ saving ? 'Saving...' : (editingId ? 'Update Examination' : 'Create Examination') }}
            </button>

            <button
              type="button"
              class="btn btn-secondary"
              @click="closeForm"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- EXAMINATION DETAILS -->
    <div v-if="selectedExamination" class="card shadow-sm mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Examination Details</h5>
        <button class="btn-close" @click="selectedExamination = null"></button>
      </div>

      <div class="card-body">
        <p><strong>Examination:</strong> {{ selectedExamination.name }}</p>
        <p><strong>Course:</strong> {{ selectedExamination.course_code }} - {{ selectedExamination.course_name }}</p>
        <p><strong>Type:</strong> {{ selectedExamination.exam_type }}</p>
        <p><strong>Duration:</strong> {{ selectedExamination.duration_min }} minutes</p>
        {{ selectedExamination.Max_marks ?? selectedExamination.max_marks }}
        <p><strong>Status:</strong> {{ selectedExamination.status }}</p>
        <p><strong>Slot Creation:</strong> {{ selectedExamination.slot_creation_start }} to {{ selectedExamination.slot_creation_end }}</p>
        <p><strong>Slot Booking:</strong> {{ selectedExamination.slot_booking_start }} to {{ selectedExamination.slot_booking_end }}</p>
        <p><strong>Instructions:</strong> {{ selectedExamination.instruction || 'No instructions added' }}</p>
      </div>
    </div>

    <!-- ALL EXAMINATIONS -->
    <div class="card shadow-sm">
      <div class="card-header d-flex justify-content-between align-items-center flex-wrap gap-2">
        <h5 class="mb-0">
          All Examinations ({{ filteredExaminations.length }})
        </h5>

        <button class="btn btn-outline-primary btn-sm" @click="loadExaminations">
          Refresh
        </button>
      </div>

      <div class="card-body">

        <div class="row g-2 mb-3">
          <div class="col-md-8">
            <input
              v-model="searchText"
              class="form-control"
              placeholder="Search examination, course or type..."
            />
          </div>

          <div class="col-md-4">
            <select v-model="statusFilter" class="form-select">
              <option value="">All Statuses</option>
              <option>Draft</option>
              <option>Slot Creation</option>
              <option>Booking Open</option>
              <option>Closed</option>
              <option>Completed</option>
            </select>
          </div>
        </div>

        <div v-if="loading" class="text-center py-4">
          Loading examinations...
        </div>

        <div
          v-else-if="filteredExaminations.length === 0"
          class="text-center text-muted py-4"
        >
          No examinations found.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-bordered table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>ID</th>
                <th>Course</th>
                <th>Examination</th>
                <th>Type</th>
                <th>Duration</th>
                <th>max_marks</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="exam in filteredExaminations" :key="exam.id">
                <td>{{ exam.id }}</td>
                <td>{{ exam.course_code }} - {{ exam.course_name }}</td>
                <td>{{ exam.name }}</td>
                <td>{{ exam.exam_type }}</td>
                <td>{{ exam.duration_min }} min</td>
                <td>{{ exam.Max_marks ?? exam.max_marks }}</td>
                <td>
                  <span class="badge bg-secondary">
                    {{ exam.status }}
                  </span>
                </td>

                <td>
                  <div class="d-flex flex-wrap gap-1">
                    <button
                      class="btn btn-sm btn-info text-white"
                      @click="viewExamination(exam.id)"
                    >
                      View
                    </button>

                    <button
                      class="btn btn-sm btn-warning"
                      @click="editExamination(exam.id)"
                    >
                      Edit
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://localhost:5000/api/admin'

const courses = ref([])
const examinations = ref([])
const selectedExamination = ref(null)

const loading = ref(false)
const saving = ref(false)
const showForm = ref(false)
const editingId = ref(null)

const searchText = ref('')
const statusFilter = ref('')

const errorMessage = ref('')
const successMessage = ref('')

function emptyForm() {
  return {
    course_id: '',
    name: '',
    exam_type: '',
    duration_min: '',
    max_marks: '',
    slot_creation_start: '',
    slot_creation_end: '',
    slot_booking_start: '',
    slot_booking_end: '',
    instruction: ''
  }
}

const form = ref(emptyForm())

const filteredExaminations = computed(() => {
  const search = searchText.value.toLowerCase()

  return examinations.value.filter(exam => {
    const matchesSearch =
      !search ||
      (exam.name || '').toLowerCase().includes(search) ||
      (exam.course_name || '').toLowerCase().includes(search) ||
      (exam.course_code || '').toLowerCase().includes(search) ||
      (exam.exam_type || '').toLowerCase().includes(search)

    const matchesStatus =
      !statusFilter.value || exam.status === statusFilter.value

    return matchesSearch && matchesStatus
  })
})

function clearMessages() {
  errorMessage.value = ''
  successMessage.value = ''
}

async function loadCourses() {
  try {
    const response = await fetch(`${API_URL}/courses`, {
      credentials: 'include'
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Could not load courses')
    }

    courses.value = (result.courses || []).filter(
      course => course.status === 'Active'
    )

  } catch (error) {
    errorMessage.value = error.message
  }
}

async function loadExaminations() {
  loading.value = true
  clearMessages()

  try {
    const response = await fetch(`${API_URL}/examinations`, {
      credentials: 'include'
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Could not load examinations')
    }

    examinations.value = result.examinations || []

  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function openAddForm() {
  clearMessages()
  editingId.value = null
  form.value = emptyForm()
  selectedExamination.value = null
  showForm.value = true
}

function closeForm() {
  showForm.value = false
  editingId.value = null
  form.value = emptyForm()
}

async function saveExamination() {
  clearMessages()
  saving.value = true

  try {
    const isEditing = editingId.value !== null

    const url = isEditing
      ? `${API_URL}/examinations/${editingId.value}`
      : `${API_URL}/examinations`

    const payload = {
      ...form.value,
      course_id: Number(form.value.course_id),
      duration_min: Number(form.value.duration_min),
      max_marks: Number(form.value.max_marks)
    }

    const response = await fetch(url, {
      method: isEditing ? 'PUT' : 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      credentials: 'include',
      body: JSON.stringify(payload)
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to save examination')
    }

    successMessage.value = result.message
    closeForm()
    await loadExaminations()

  } catch (error) {
    errorMessage.value = error.message
  } finally {
    saving.value = false
  }
}

async function viewExamination(id) {
  clearMessages()

  try {
    const response = await fetch(`${API_URL}/examinations/${id}`, {
      credentials: 'include'
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to load examination')
    }

    selectedExamination.value = result.examination
    showForm.value = false

  } catch (error) {
    errorMessage.value = error.message
  }
}

async function editExamination(id) {
  clearMessages()

  try {
    const response = await fetch(`${API_URL}/examinations/${id}`, {
      credentials: 'include'
    })

    const result = await response.json()

    if (!response.ok) {
      throw new Error(result.error || 'Unable to load examination')
    }

    const exam = result.examination

    editingId.value = exam.id
    selectedExamination.value = null

    form.value = {
      course_id: String(exam.course_id),
      name: exam.name || '',
      exam_type: exam.exam_type || '',
      duration_min: exam.duration_min,
      max_marks: exam.Max_marks ?? exam.max_marks ?? '',
      slot_creation_start: exam.slot_creation_start || '',
      slot_creation_end: exam.slot_creation_end || '',
      slot_booking_start: exam.slot_booking_start || '',
      slot_booking_end: exam.slot_booking_end || '',
      instruction: exam.instruction || ''
    }

    showForm.value = true

  } catch (error) {
    errorMessage.value = error.message
  }
}

onMounted(async () => {
  await loadCourses()
  await loadExaminations()
})
</script>
