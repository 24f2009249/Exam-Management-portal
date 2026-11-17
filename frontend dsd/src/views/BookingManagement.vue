
<template>
  <div class="container-fluid py-3">

    <!-- Page Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3 class="fw-bold mb-1">Booking Management</h3>
        <p class="text-muted mb-0">
          Manage student examination bookings
        </p>
      </div>

      <button class="btn btn-outline-primary" @click="loadData">
        Refresh
      </button>
    </div>

    <!-- Messages -->
    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-if="message" class="alert alert-success">
      {{ message }}
    </div>

    <!-- Statistics -->
    <div class="row g-3 mb-4">
      <div class="col-md-4">
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <p class="text-muted mb-1">Total Bookings</p>
            <h3>{{ bookings.length }}</h3>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <p class="text-muted mb-1">Booked</p>
            <h3 class="text-success">{{ bookedCount }}</h3>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <p class="text-muted mb-1">Cancelled</p>
            <h3 class="text-danger">{{ cancelledCount }}</h3>
          </div>
        </div>
      </div>
    </div>

    <!-- Examination Booking Controls -->
    <div class="card shadow-sm border-0 mb-4">
      <div class="card-header bg-white py-3">
        <h5 class="mb-0">Open / Close Student Booking</h5>
      </div>

      <div class="card-body">

        <div v-if="examinations.length === 0" class="text-muted">
          No examinations found.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Examination</th>
                <th>Exam Type</th>
                <th>Status</th>
                <th>Booking Control</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="exam in examinations"
                :key="exam.id"
              >
                <td>
                  <strong>{{ exam.name }}</strong>
                </td>

                <td>{{ exam.exam_type || '-' }}</td>

                <td>
                  <span
                    class="badge"
                    :class="statusClass(exam.status)"
                  >
                    {{ exam.status }}
                  </span>
                </td>

                <td>
                  <button
                    v-if="exam.status === 'Draft'"
                    class="btn btn-sm btn-success"
                    :disabled="actionLoading === exam.id"
                    @click="changeBookingStatus(exam, 'open')"
                  >
                    {{ actionLoading === exam.id
                      ? 'Please wait...'
                      : 'Open Booking' }}
                  </button>

                  <button
                    v-else-if="exam.status === 'Booking Open'"
                    class="btn btn-sm btn-danger"
                    :disabled="actionLoading === exam.id"
                    @click="changeBookingStatus(exam, 'close')"
                  >
                    {{ actionLoading === exam.id
                      ? 'Please wait...'
                      : 'Close Booking' }}
                  </button>

                  <span
                    v-else-if="exam.status === 'Closed'"
                    class="text-muted small"
                  >
                    Booking Closed
                  </span>

                  <span
                    v-else
                    class="text-muted small"
                  >
                    Not available
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <small class="text-muted">
          Opening booking requires the examination to be in Draft status
          and at least one non-cancelled slot to exist.
        </small>
      </div>
    </div>

    <!-- All Bookings -->
    <div class="card shadow-sm border-0">
      <div class="card-header bg-white py-3">
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
          <h5 class="mb-0">All Student Bookings</h5>

          <input
            v-model="search"
            type="text"
            class="form-control"
            style="max-width: 280px"
            placeholder="Search student or examination..."
          >
        </div>
      </div>

      <div class="card-body">

        <div v-if="loading" class="text-center py-4">
          Loading bookings...
        </div>

        <div
          v-else-if="filteredBookings.length === 0"
          class="text-center text-muted py-4"
        >
          No bookings found.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Booking ID</th>
                <th>Student ID</th>
                <th>Examination</th>
                <th>Exam Type</th>
                <th>Slot Date</th>
                <th>Start Time</th>
                <th>End Time</th>
                <th>Booking Status</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="booking in filteredBookings"
                :key="booking.booking_id"
              >
                <td>{{ booking.booking_id }}</td>
                <td>{{ booking.student_id }}</td>
                <td>{{ booking.examination_name }}</td>
                <td>{{ booking.exam_type || '-' }}</td>
                <td>{{ booking.slot_date }}</td>
                <td>{{ booking.Start_time }}</td>
                <td>{{ booking.end_time }}</td>

                <td>
                  <span
                   :class="booking.booking_status === 'Booked'
  ? 'bg-success'
  : booking.booking_status === 'Cancelled'
    ? 'bg-danger'
    : 'bg-secondary'"
>
  {{ booking.booking_status || 'Unknown' }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

      </div>
    </div>

  </div>
</template>

<script>
const API = 'http://localhost:5000/api/admin'

export default {
  name: 'BookingManagement',

  data() {
    return {
      examinations: [],
      bookings: [],
      search: '',
      loading: false,
      actionLoading: null,
      error: '',
      message: ''
    }
  },

  computed: {
   bookedCount() {
  return this.bookings.filter(
    booking => booking.booking_status === 'Booked'
  ).length
},

  cancelledCount() {
  return this.bookings.filter(
    booking => booking.booking_status === 'Cancelled'
  ).length
},

    filteredBookings() {
      const query = this.search.toLowerCase().trim()

      if (!query) return this.bookings

      return this.bookings.filter(booking =>
        String(booking.booking_id || '').includes(query) ||
        String(booking.student_id || '').includes(query) ||
        String(booking.student_name || '').toLowerCase().includes(query) ||
        String(booking.examination_name || '').toLowerCase().includes(query) ||
        String(booking.booking_status || booking.status || '').toLowerCase().includes(query)
      )
    }
  },

  mounted() {
    this.loadData()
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
        throw new Error(
          result.error || result.message || 'Request failed'
        )
      }

      return result
    },

    async loadData() {
      this.loading = true
      this.error = ''
      this.message = ''

      try {
        const [examResult, bookingResult] = await Promise.all([
          this.apiRequest('/examinations'),
          this.apiRequest('/bookings')
        ])

        this.examinations = Array.isArray(examResult)
          ? examResult
          : examResult.examinations || []

        this.bookings = Array.isArray(bookingResult)
          ? bookingResult
          : bookingResult.bookings || []

      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    },

    async changeBookingStatus(exam, action) {
      const actionText = action === 'open'
        ? 'open student booking for'
        : 'close student booking for'

      if (!confirm(`Are you sure you want to ${actionText} ${exam.name}?`)) {
        return
      }

      this.actionLoading = exam.id
      this.error = ''
      this.message = ''

      try {
        const result = await this.apiRequest(
          `/examinations/${exam.id}/${action}-booking`,
          {
            method: 'PUT'
          }
        )

        this.message = result.message || 'Booking status updated successfully.'

        await this.loadData()

      } catch (err) {
        this.error = err.message
      } finally {
        this.actionLoading = null
      }
    },

    statusClass(status) {
      if (status === 'Booking Open') return 'bg-success'
      if (status === 'Draft') return 'bg-warning text-dark'
      if (status === 'Closed') return 'bg-secondary'
      if (status === 'Completed') return 'bg-primary'
      return 'bg-light text-dark'
    }
  }
}
</script>
