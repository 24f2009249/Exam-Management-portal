
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3>Examination History Export</h3>
        <p class="text-muted mb-0">
          Generate and download your examination history as a CSV file.
        </p>
      </div>

      <button class="btn btn-outline-secondary" @click="goBack">
        Back to Dashboard
      </button>
    </div>

    <div class="card shadow-sm">
      <div class="card-body p-4">
        <h5 class="mb-3">Export Examination History</h5>

        <p>Your CSV report will contain:</p>

        <ul>
          <li>Student ID</li>
          <li>Examination Name</li>
          <li>Course</li>
          <li>Examination Date</li>
          <li>Examiner</li>
          <li>Marks Obtained</li>
          <li>Booking Status</li>
        </ul>

        <button
          class="btn btn-primary"
          :disabled="loading"
          @click="generateExport"
        >
          {{ loading ? 'Generating...' : 'Generate CSV Report' }}
        </button>

        <div v-if="message" class="alert alert-info mt-3">
          {{ message }}
        </div>

        <div v-if="error" class="alert alert-danger mt-3">
          {{ error }}
        </div>

        <button
          v-if="downloadReady"
          class="btn btn-success mt-3"
          :disabled="downloading"
          @click="downloadCSV"
        >
          {{ downloading ? 'Downloading...' : 'Download CSV' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script>
const API = 'http://localhost:5000/api/student'

export default {
  name: 'StudentHistoryExportView',

  data() {
    return {
      loading: false,
      downloading: false,
      message: '',
      error: '',
      taskId: '',
      downloadReady: false
    }
  },

  methods: {
    async generateExport() {
      this.loading = true
      this.message = ''
      this.error = ''
      this.taskId = ''
      this.downloadReady = false

      try {
        // Start CSV export
        const response = await fetch(`${API}/export-history`, {
          method: 'POST',
          credentials: 'include'
        })

        const result = await response.json()

        if (!response.ok) {
          throw new Error(result.error || 'Unable to start export')
        }

        this.taskId = result.task_id

        if (!this.taskId) {
          throw new Error('Export task ID was not returned.')
        }

        this.message = 'Export started. Your report is being generated.'

        // Automatically check task status
        const maxAttempts = 60

        for (let attempt = 0; attempt < maxAttempts; attempt++) {
          await new Promise(resolve => setTimeout(resolve, 2000))

          const statusResponse = await fetch(
            `${API}/export-history/status/${encodeURIComponent(this.taskId)}`,
            {
              method: 'GET',
              credentials: 'include'
            }
          )

          const statusResult = await statusResponse.json()

          if (!statusResponse.ok) {
            throw new Error(
              statusResult.error || 'Unable to check export status'
            )
          }

          if (statusResult.status === 'SUCCESS') {
            this.downloadReady = true
            this.message =
              `CSV report is ready! ${statusResult.total_records} records exported.`
            return
          }

          if (statusResult.status === 'FAILURE') {
            throw new Error(statusResult.error || 'CSV export failed.')
          }

          if (statusResult.status === 'REVOKED') {
            throw new Error('CSV export was cancelled.')
          }

          this.message = 'Your report is being generated. Please wait...'
        }

        this.message =
          'Export is taking longer than expected. Please try again later.'

      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    },

    async downloadCSV() {
      this.downloading = true
      this.error = ''

      try {
        const response = await fetch(
          `${API}/export-history/download/${encodeURIComponent(this.taskId)}`,
          {
            method: 'GET',
            credentials: 'include'
          }
        )

        if (!response.ok) {
          const result = await response.json().catch(() => ({}))
          throw new Error(result.error || 'CSV download failed')
        }

        const blob = await response.blob()
        const fileUrl = window.URL.createObjectURL(blob)

        const link = document.createElement('a')
        link.href = fileUrl
        link.download = 'examination_history.csv'

        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)

        window.URL.revokeObjectURL(fileUrl)

        this.message = 'CSV downloaded successfully.'

      } catch (err) {
        this.error = err.message
      } finally {
        this.downloading = false
      }
    },

    goBack() {
      this.$router.push('/student/dashboard')
    }
  }
}
</script>
