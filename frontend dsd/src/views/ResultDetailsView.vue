
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between mb-4">
      <h3>Examination Result Details</h3>
      <button class="btn btn-outline-secondary" @click="$router.push('/student/dashboard')">
        Back to Dashboard
      </button>
    </div>

    <div v-if="loading" class="text-muted">Loading result...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="result && !loading" class="card shadow-sm">
      <div class="card-body p-4">
        <h5 class="mb-3">{{ result.examination_name || result.name }}</h5>

        <table class="table table-bordered">
          <tbody>
            <tr>
              <th>Result ID</th>
              <td>{{ result.id || result.booking_id }}</td>
            </tr>
            <tr>
              <th>Course</th>
              <td>{{ result.course_name || 'Not available' }}</td>
            </tr>
            <tr>
              <th>Examination Type</th>
              <td>{{ result.exam_type || 'Not available' }}</td>
            </tr>
            <tr>
              <th>Examiner</th>
              <td>{{ result.examiner_name || 'Not available' }}</td>
            </tr>
            <tr>
              <th>Total Marks</th>
              <td>{{ result.total_marks ?? 'Not published' }}</td>
            </tr>
            <tr>
              <th>Maximum Marks</th>
              <td>{{ result.max_marks ?? 'Not available' }}</td>
            </tr>
            <tr>
              <th>Remarks / Feedback</th>
              <td>{{ result.remarks || 'No remarks provided.' }}</td>
            </tr>
            <tr>
              <th>Evaluation Date</th>
              <td>{{ result.evaluation_date || 'Not available' }}</td>
            </tr>
            <tr>
              <th>Status</th>
              <td>{{ result.status || 'Not available' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ResultDetailsView',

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
        const resultId = this.$route.params.id
        const response = await fetch(
          `http://localhost:5000/api/student/results/${encodeURIComponent(resultId)}`,
          { credentials: 'include' }
        )

        const data = await response.json()
        if (!response.ok) throw new Error(data.error || 'Unable to load result')

        this.result = data.result || data
      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    }
  }
}
</script>