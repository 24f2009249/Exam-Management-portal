
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3>Examination Result Details</h3>
        <p class="text-muted mb-0">View your published examination result.</p>
      </div>
      <button class="btn btn-outline-secondary" @click="$router.push('/student/dashboard')">
        Back to Dashboard
      </button>
    </div>

    <div v-if="loading" class="alert alert-info">
      Loading result details...
    </div>

    <div v-else-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-else-if="result" class="card shadow-sm">
      <div class="card-body p-4">
        <h4 class="mb-3">{{ result.examination_name }}</h4>

        <table class="table table-bordered">
          <tbody>
            <tr><th>Result ID</th><td>{{ result.booking_id }}</td></tr>
            <tr><th>Course</th><td>{{ result.course_name || 'Not available' }}</td></tr>
            <tr><th>Examination Type</th><td>{{ result.exam_type }}</td></tr>
            <tr><th>Examiner</th><td>{{ result.examiner_name }}</td></tr>
            <tr><th>Total Marks</th><td>{{ result.total_marks }}</td></tr>
            <tr><th>Maximum Marks</th><td>{{ result.max_marks }}</td></tr>
            <tr><th>Remarks / Feedback</th><td>{{ result.remarks || 'No remarks available' }}</td></tr>
            <tr><th>Evaluation Date</th><td>{{ result.evaluation_date }}</td></tr>
            <tr>
              <th>Status</th>
              <td>
                <span
                  class="badge"
                  :class="result.result_status === 'Passed' ? 'bg-success' :
                          result.result_status === 'Failed' ? 'bg-danger' : 'bg-secondary'"
                >
                  {{ result.result_status || 'Not available' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'StudentResultDetailsView',

  data() {
    return {
      result: null,
      loading: false,
      error: ''
    }
  },

  mounted() {
    this.loadResult()
  },

  methods: {
    async loadResult() {
      this.loading = true
      this.error = ''

      try {
        const bookingId = this.$route.params.id

        const response = await fetch(
          `http://localhost:5000/api/student/results/${bookingId}`,
          { credentials: 'include' }
        )

        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.error || data.message || 'Unable to load result')
        }

        this.result = data.result
      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
