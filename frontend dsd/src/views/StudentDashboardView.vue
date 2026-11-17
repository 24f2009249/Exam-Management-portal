
<template>
  <div class="student-layout">

    <!-- SIDEBAR -->
    <aside class="sidebar">
      <h3 class="text-white mb-4">ExamPortal</h3>
      <p class="text-white-50 small">STUDENT PANEL</p>

      <button
        v-for="item in sections"
        :key="item"
        class="nav-button"
        :class="{ active: activeSection === item }"
        @click="openSection(item)"
      >
        {{ item }}
      </button>

      <hr class="border-secondary">

      <p class="text-white-50 small mt-3">ACCOUNT</p>

      <button
        class="nav-button"
        @click="$router.push('/student/history-export')"
      >
        History Export
      </button>

      <button
        class="nav-button"
        @click="$router.push('/notifications/student')"
      >
        Notifications
      </button>

      <button
        class="nav-button"
        @click="$router.push('/student/profile')"
      >
        My Profile
      </button>

      <button class="nav-button logout" @click="logout">
        Logout
      </button>
    </aside>

    <!-- MAIN CONTENT -->
    <main class="main-content">

      <div class="topbar">
        <div>
          <h3 class="mb-1">Student Dashboard</h3>
          <p class="text-muted mb-0">
            Welcome to your Examination Management Portal
          </p>
        </div>
        <span class="badge bg-primary p-2">Student</span>
      </div>

      <div v-if="error" class="alert alert-danger mt-3">
        {{ error }}
        <button class="btn-close float-end" @click="error = ''"></button>
      </div>

      <div v-if="message" class="alert alert-success mt-3">
        {{ message }}
        <button class="btn-close float-end" @click="message = ''"></button>
      </div>

      <!-- DASHBOARD -->
      <section v-if="activeSection === 'Dashboard'">

        <h5 class="mb-3">Dashboard Overview</h5>

        <div class="row g-3 mb-4">

          <div class="col-md-3">
            <div class="stat-card">
              <h6>Available Examinations</h6>
              <h2>{{ examinations.length }}</h2>
            </div>
          </div>

          <div class="col-md-3">
            <div class="stat-card">
              <h6>My Bookings</h6>
              <h2>{{ bookings.length }}</h2>
            </div>
          </div>

          <div class="col-md-3">
            <div class="stat-card">
              <h6>Upcoming Examinations</h6>
              <h2>{{ upcomingExaminations.length }}</h2>
            </div>
          </div>

          <div class="col-md-3">
            <div class="stat-card">
              <h6>Published Results</h6>
              <h2>{{ results.length }}</h2>
            </div>
          </div>

        </div>

        <div class="row g-3">

          <div class="col-lg-7">
            <div class="content-card">
              <div class="d-flex justify-content-between align-items-center mb-3">
                <h5 class="mb-0">Available Examinations</h5>
                <button
                  class="btn btn-sm btn-outline-primary"
                  @click="openSection('Available Examinations')"
                >
                  View All
                </button>
              </div>

              <input
                v-model="examSearch"
                class="form-control mb-3"
                placeholder="Search examination by name or ID..."
              >

              <div
                v-if="dashboardExaminations.length === 0"
                class="empty-state"
              >
                No matching examinations found.
              </div>

              <div
                v-for="exam in dashboardExaminations.slice(0, 5)"
                :key="exam.id"
                class="exam-item"
              >
                <div>
                  <strong>{{ exam.name }}</strong>
                  <p class="text-muted small mb-1">
                    {{ exam.exam_type }} | ID: {{ exam.id }}
                  </p>
                  <span class="status-pill">{{ exam.status }}</span>
                </div>

                <button
                  class="btn btn-sm btn-primary"
                  @click="viewSlots(exam)"
                >
                  View Slots
                </button>
              </div>
            </div>
          </div>

          <div class="col-lg-5">
            <div class="content-card h-100">
              <h5 class="mb-3">Upcoming Examinations</h5>

              <div
                v-if="upcomingExaminations.length === 0"
                class="empty-state"
              >
                No upcoming examinations.
              </div>

              <div
                v-for="booking in upcomingExaminations.slice(0, 5)"
                :key="booking.booking_id"
                class="border-bottom py-3"
              >
                <strong>
                  {{ booking.examination_name || booking.name }}
                </strong>
                <p class="small text-muted mb-1">
                  {{ booking.slot_date }}
                </p>
                <p class="small mb-0">
                  {{ booking.Start_time }} - {{ booking.end_time }}
                </p>
              </div>
            </div>
          </div>

        </div>

        <div class="content-card mt-3">
          <h5 class="mb-3">Recent Results</h5>

          <div v-if="results.length === 0" class="empty-state">
            No published results available.
          </div>

          <div
            v-for="result in results.slice(0, 5)"
            :key="result.id || result.booking_id"
            class="exam-item"
          >
            <div>
              <strong>
                {{ result.examination_name || result.name }}
              </strong>
              <p class="small text-muted mb-0">
                Marks: {{ result.total_marks ?? 'Not available' }}
              </p>
            </div>

            <button
              class="btn btn-sm btn-outline-primary"
              @click="viewResult(result)"
            >
              View Result
            </button>
          </div>
        </div>

      </section>

      <!-- AVAILABLE EXAMINATIONS -->
      <section v-if="activeSection === 'Available Examinations'">

        <h5 class="mb-3">Available Examinations</h5>

        <div class="content-card mb-3">
          <div class="row g-2">
            <div class="col-md-6">
              <input
                v-model="examSearch"
                class="form-control"
                placeholder="Search by examination name or ID..."
              >
            </div>

            <div class="col-md-3">
              <select v-model="examTypeFilter" class="form-select">
                <option value="">All Types</option>
                <option value="Viva">Viva</option>
                <option value="Practical">Practical</option>
                <option value="Project Demo">Project Demo</option>
                <option value="Assessment">Assessment</option>
              </select>
            </div>

            <div class="col-md-3">
              <select v-model="examStatusFilter" class="form-select">
                <option value="">All Statuses</option>
                <option value="Booking Open">Booking Open</option>
                <option value="Slot Creation">Slot Creation</option>
                <option value="Completed">Completed</option>
              </select>
            </div>
          </div>
        </div>

        <div class="content-card">
          <div
            v-if="filteredExaminations.length === 0"
            class="empty-state"
          >
            No examinations found.
          </div>

          <div
            v-for="exam in filteredExaminations"
            :key="exam.id"
            class="exam-item"
          >
            <div>
              <strong>{{ exam.name }}</strong>
              <p class="text-muted small mb-1">
                Examination ID: {{ exam.id }}
              </p>
              <p class="small mb-1">
                Type: {{ exam.exam_type }}
              </p>
              <span class="status-pill">{{ exam.status }}</span>
            </div>

            <button
              class="btn btn-primary btn-sm"
              @click="viewSlots(exam)"
            >
              View Available Slots
            </button>
          </div>
        </div>

      </section>

      <!-- AVAILABLE SLOTS -->
      <section v-if="activeSection === 'Available Slots'">

        <h5 class="mb-3">Available Examination Slots</h5>

        <div class="content-card mb-3">
          <label class="form-label">Select Examination</label>

          <select
            v-model="selectedExamId"
            class="form-select"
            @change="loadSlots"
          >
            <option value="">Select an examination</option>
            <option
              v-for="exam in examinations"
              :key="exam.id"
              :value="String(exam.id)"
            >
              {{ exam.name }}
            </option>
          </select>
        </div>

        <div class="content-card">

          <div v-if="slotsLoading" class="text-muted">
            Loading slots...
          </div>

          <div v-else-if="selectedExamId && availableSlots.length === 0"
               class="empty-state">
            No available slots for this examination.
          </div>

          <div v-else-if="!selectedExamId" class="empty-state">
            Select an examination to view its slots.
          </div>

          <div
            v-for="slot in availableSlots"
            :key="slot.id"
            class="exam-item"
          >
            <div>
              <strong>Slot #{{ slot.id }}</strong>
              <p class="small text-muted mb-1">
                Date: {{ slot.slot_date }}
              </p>
              <p class="small mb-1">
                Time: {{ slot.Start_time }} - {{ slot.end_time }}
              </p>
              <p class="small mb-0">
                Seats available: {{ slot.seats_left ?? 'Not available' }}
              </p>
            </div>

            <button
              class="btn btn-success btn-sm"
              :disabled="bookingLoading || Number(slot.seats_left) <= 0"
              @click="bookSlot(slot)"
            >
              Book Slot
            </button>
          </div>

        </div>

      </section>

      <!-- MY BOOKINGS -->
     
<!-- My Bookings -->
<div v-if="activeSection === 'My Bookings'">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <div>
      <h3 class="fw-bold mb-1">My Bookings</h3>
      <p class="text-muted mb-0">View and manage your examination bookings.</p>
    </div>
    <span class="badge bg-primary fs-6">
      {{ bookings.length }} Bookings
    </span>
  </div>

  <div v-if="bookings.length === 0" class="alert alert-info">
    You have not booked any examination slots.
  </div>

  <div v-else class="card border-0 shadow-sm">
    <div class="table-responsive">
      <table class="table table-hover align-middle mb-0">
        <thead class="table-light">
          <tr>
            <th>Booking ID</th>
            <th>Examination</th>
            <th>Date</th>
            <th>Time</th>
            <th>Status</th>
            <th class="text-center">Action</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="booking in bookings" :key="booking.booking_id">
            <td class="fw-semibold">#{{ booking.booking_id }}</td>
            <td>{{ booking.examination_name }}</td>
            <td>{{ booking.slot_date }}</td>
            <td>
              {{ booking.Start_time }} - {{ booking.end_time }}
            </td>
            <td>
              <span
                class="badge"
                :class="booking.status === 'Booked' ? 'bg-success' :
                        booking.status === 'Cancelled' ? 'bg-danger' :
                        'bg-secondary'"
              >
                {{ booking.status }}
              </span>
            </td>
            <td class="text-center">
              <button
                v-if="booking.status === 'Booked'"
                class="btn btn-sm btn-outline-danger"
                :disabled="cancelling"
                @click="cancelBooking(booking)"
              >
                <span v-if="cancelling">Cancelling...</span>
                <span v-else>Cancel</span>
              </button>

              <span v-else class="text-muted small">No action</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</div>


      <!-- UPCOMING EXAMINATIONS -->
      <section v-if="activeSection === 'Upcoming Examinations'">

        <h5 class="mb-3">Upcoming Examinations</h5>

        <div class="content-card">
          <div v-if="upcomingExaminations.length === 0" class="empty-state">
            No upcoming examinations.
          </div>

          <div
            v-for="booking in upcomingExaminations"
            :key="booking.booking_id"
            class="exam-item"
          >
            <div>
              <strong>
                {{ booking.examination_name || booking.name }}
              </strong>
              <p class="small text-muted mb-1">
                Date: {{ booking.slot_date }}
              </p>
              <p class="small mb-0">
                Time: {{ booking.Start_time }} - {{ booking.end_time }}
              </p>
            </div>
            <span class="status-pill">{{ booking.status }}</span>
          </div>
        </div>

      </section>

      <!-- EXAMINATION SCHEDULE -->
      <section v-if="activeSection === 'Examination Schedule'">

        <h5 class="mb-3">My Examination Schedule</h5>

        <div class="content-card">
          <div v-if="bookings.length === 0" class="empty-state">
            No examination schedule available.
          </div>

          <div class="table-responsive" v-else>
            <table class="table table-bordered table-hover">
              <thead class="table-light">
                <tr>
                  <th>Examination</th>
                  <th>Date</th>
                  <th>Start Time</th>
                  <th>End Time</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="booking in bookings" :key="booking.booking_id">
                  <td>{{ booking.examination_name || booking.name }}</td>
                  <td>{{ booking.slot_date }}</td>
                  <td>{{ booking.Start_time }}</td>
                  <td>{{ booking.end_time }}</td>
                  <td>{{ booking.status }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

      </section>

      <!-- EXAMINATION HISTORY -->
      <section v-if="activeSection === 'Examination History'">

        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5>Examination History</h5>

          <button
            class="btn btn-primary btn-sm"
            @click="$router.push('/student/history-export')"
          >
            Export History CSV
          </button>
        </div>

        <div class="content-card">

          <div v-if="history.length === 0" class="empty-state">
            No examination history available.
          </div>

          <div class="table-responsive" v-else>
            <table class="table table-bordered table-hover">
              <thead class="table-light">
                <tr>
                  <th>Examination</th>
                  <th>Date</th>
                  <th>Examiner</th>
                  <th>Marks</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
  <tr v-for="(item, index) in history" :key="index">
    <td>{{ item.examination }}</td>
    <td>{{ item.date }}</td>
    <td>{{ item.examiner || 'Not available' }}</td>
    <td>{{ item.marks ?? 'Not published' }}</td>
    <td>
      <span
        class="badge"
        :class="item.status === 'Booked' ? 'bg-success' :
                item.status === 'Cancelled' ? 'bg-danger' :
                'bg-secondary'"
      >
        {{ item.status }}
      </span>
    </td>
  </tr>
</tbody>
            </table>
          </div>

        </div>

      </section>

      <!-- RESULTS -->
<section v-if="activeSection === 'Results and Feedback'">

  <h5 class="mb-3">Results and Feedback</h5>

  <div class="content-card">

    <div v-if="results.length === 0" class="empty-state">
      No published results available.
    </div>

    <div
      v-for="result in results"
      :key="result.booking_id"
      class="exam-item"
    >
      <div>
        <strong>{{ result.examination_name }}</strong>

        <p class="small text-muted mb-1">
          Marks: {{ result.total_marks }} / {{ result.max_marks }}
        </p>

        <p class="small mb-1">
          Remarks: {{ result.remarks || 'No remarks available' }}
        </p>

        <p class="small mb-0">
          Result:
          <span
            class="badge"
            :class="result.result_status === 'Passed'
              ? 'bg-success'
              : 'bg-danger'"
          >
            {{ result.result_status }}
          </span>
        </p>
      </div>

      <button
        class="btn btn-primary btn-sm"
        @click="viewResult(result)"
      >
        View Details
      </button>
    </div>

  </div>

</section>
    </main>
  </div>
</template>

<script>
const API = 'http://localhost:5000/api/student'

export default {
  name: 'StudentDashboardView',

  data() {
    return {
      sections: [
        'Dashboard',
        'Available Examinations',
        'Available Slots',
        'My Bookings',
        'Upcoming Examinations',
        'Examination Schedule',
        'Examination History',
        'Results and Feedback'
      ],

      activeSection: 'Dashboard',

      examinations: [],
      slots: [],
      bookings: [],
      history: [],
      results: [],

      selectedExamId: '',

      examSearch: '',
      examTypeFilter: '',
      examStatusFilter: '',

      loading: false,
      slotsLoading: false,
      bookingLoading: false,
      cancelling: false,

      error: '',
      message: ''
    }
  },

  computed: {
    filteredExaminations() {
      const search = this.examSearch.toLowerCase().trim()

      return this.examinations.filter(exam => {
        const matchesSearch =
          String(exam.name || '').toLowerCase().includes(search) ||
          String(exam.id || '').toLowerCase().includes(search)

        const matchesType =
          !this.examTypeFilter ||
          exam.exam_type === this.examTypeFilter

        const matchesStatus =
          !this.examStatusFilter ||
          exam.status === this.examStatusFilter

        return matchesSearch && matchesType && matchesStatus
      })
    },

    dashboardExaminations() {
      return this.filteredExaminations
    },

    availableSlots() {
      return this.slots.filter(slot =>
        slot.status === 'Available' &&
        Number(slot.seats_left) > 0
      )
    },

    upcomingExaminations() {
      const today = new Date().toISOString().slice(0, 10)

      return this.bookings.filter(booking =>
        booking.status !== 'Cancelled' &&
        booking.status !== 'Completed' &&
        booking.slot_date >= today
      )
    }
  },

  mounted() {
    this.loadDashboard()
  },

  methods: {
    async apiRequest(url, options = {}) {
      const response = await fetch(`${API}${url}`, {
        credentials: 'include',
        ...options,
        headers: {
          ...(options.headers || {})
        }
      })

      const result = await response.json().catch(() => ({}))

      if (!response.ok) {
        throw new Error(result.error || result.message || 'Request failed')
      }

      return result
    },

    async loadDashboard() {
      this.loading = true
      this.error = ''

      try {
        await Promise.all([
          this.loadExaminations(),
          this.loadBookings(),
          this.loadHistory(),
          this.loadResults()
        ])
      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    },

    async loadExaminations() {
  const result = await this.apiRequest('/available-examinations')

  const records = Array.isArray(result)
    ? result
    : result.examinations || []

  this.examinations = records.map(exam => ({
    ...exam,
    id: exam.examination_id,
    name: exam.examination_name,
    status: 'Booking Open'
  }))
},

    
async loadBookings() {
  const result = await this.apiRequest('/bookings')

  const records = Array.isArray(result)
    ? result
    : result.bookings || []

  this.bookings = records.map(booking => ({
    ...booking,
    status: booking.status || booking.booking_status
  }))
},

    async loadHistory() {
      const result = await this.apiRequest('/examination-history')

      this.history = Array.isArray(result)
        ? result
        : result.history || []
    },

    async loadResults() {
      const result = await this.apiRequest('/results')

      this.results = Array.isArray(result)
        ? result
        : result.results || []
    },

   async loadSlots() {
  if (!this.selectedExamId) {
    this.slots = []
    return
  }

  this.slotsLoading = true
  this.error = ''

  try {
    const result = await this.apiRequest(
      `/available-slots/${encodeURIComponent(this.selectedExamId)}`
    )

    const records = result.available_slots || []

    this.slots = records.map(slot => ({
      ...slot,
      id: slot.slot_id
    }))

  } catch (err) {
    this.error = err.message
    this.slots = []
  } finally {
    this.slotsLoading = false
  }
},

    async viewSlots(exam) {
      this.selectedExamId = String(exam.id)
      this.activeSection = 'Available Slots'
      await this.loadSlots()
    },

   async bookSlot(slot) {
  if (!this.selectedExamId) {
    this.error = 'Please select an examination first.'
    return
  }

  if (!confirm('Are you sure you want to book this examination slot?')) {
    return
  }

  this.bookingLoading = true
  this.error = ''
  this.message = ''

  try {
    const result = await this.apiRequest('/booking_slots', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        examination_slots_id: slot.id
      })
    })

    this.message = result.message || 'Slot booked successfully.'

    await Promise.all([
      this.loadBookings(),
      this.loadSlots()
    ])

  } catch (err) {
    this.error = err.message
  } finally {
    this.bookingLoading = false
  }
},

    canCancel(booking) {
      if (booking.status !== 'Booked' && booking.status !== 'Confirmed') {
        return false
      }

      if (!booking.slot_booking_end) {
        return true
      }

      return new Date() < new Date(booking.slot_booking_end)
    },

    


async cancelBooking(booking) {
  if (!confirm('Are you sure you want to cancel this examination booking?')) {
    return
  }

  this.cancelling = true
  this.error = ''
  this.message = ''

  try {
    const result = await this.apiRequest(
      `/cancel_booked_slots/${booking.booking_id}`,
      {
        method: 'POST'
      }
    )

    this.message = result.message || 'Booking cancelled successfully.'

    await Promise.all([
      this.loadBookings(),
      this.loadSlots()
    ])

  } catch (err) {
    this.error = err.message
  } finally {
    this.cancelling = false
  }
}


,

    async openSection(section) {
      this.activeSection = section
      this.error = ''
      this.message = ''

      try {
        if (section === 'Available Examinations') {
          await this.loadExaminations()
        } else if (section === 'My Bookings' ||
                   section === 'Upcoming Examinations' ||
                   section === 'Examination Schedule') {
          await this.loadBookings()
        } else if (section === 'Examination History') {
          await this.loadHistory()
        } else if (section === 'Results and Feedback') {
          await this.loadResults()
        }
      } catch (err) {
        this.error = err.message
      }
    },

    viewResult(result) {
      const id = result.id || result.booking_id

      if (!id) {
        this.error = 'Result ID is not available.'
        return
      }

      this.$router.push(`/student/results/${id}`)
    },

    async logout() {
      try {
        await fetch(`${API}/logout`, {
          method: 'POST',
          credentials: 'include'
        })
      } catch (err) {
        console.error('Logout request failed:', err)
      } finally {
        this.$router.push('/login')
      }
    }
  }
}
</script>

<style scoped>
.student-layout {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
}

.sidebar {
  width: 250px;
  min-width: 250px;
  background: #172b4d;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
}

.nav-button {
  width: 100%;
  text-align: left;
  padding: 11px 14px;
  margin-bottom: 7px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: #dce5f2;
  cursor: pointer;
  transition: 0.2s;
}

.nav-button:hover,
.nav-button.active {
  background: #315b91;
  color: white;
}

.nav-button.logout {
  margin-top: auto;
  background: #a83240;
  color: white;
}

.nav-button.logout:hover {
  background: #872431;
}

.main-content {
  flex: 1;
  padding: 30px;
  min-width: 0;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 20px;
  border-radius: 10px;
  margin-bottom: 25px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.stat-card {
  background: white;
  padding: 22px;
  border-radius: 10px;
  height: 100%;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-card h6 {
  color: #667085;
  font-size: 14px;
}

.stat-card h2 {
  color: #245b9b;
  margin-top: 12px;
}

.content-card {
  background: white;
  border-radius: 10px;
  padding: 22px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.exam-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
  padding: 15px 0;
  border-bottom: 1px solid #edf0f4;
}

.exam-item:last-child {
  border-bottom: none;
}

.status-pill {
  display: inline-block;
  background: #e8f1ff;
  color: #245b9b;
  border-radius: 20px;
  padding: 4px 10px;
  font-size: 12px;
}

.empty-state {
  text-align: center;
  color: #8993a4;
  padding: 25px 10px;
}

@media (max-width: 768px) {
  .student-layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
    min-width: 0;
  }

  .main-content {
    padding: 15px;
  }

  .exam-item {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
