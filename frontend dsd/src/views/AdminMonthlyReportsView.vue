
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3>Monthly Examination Reports</h3>
        <p class="text-muted mb-0">
          Generate and download monthly examination reports.
        </p>
      </div>

      <button class="btn btn-outline-secondary" @click="goBack">
        Back to Dashboard
      </button>
    </div>

    <div class="card shadow-sm mb-4">
      <div class="card-body p-4">
        <h5 class="mb-3">Generate Monthly Report</h5>

        <div class="row mb-3">
          <div class="col-md-6">
            <label class="form-label">Select Month</label>
            <select v-model="month" class="form-select">
              <option value="">Select month</option>
              <option
                v-for="item in months"
                :key="item.value"
                :value="item.value"
              >
                {{ item.label }}
              </option>
            </select>
          </div>

          <div class="col-md-6">
            <label class="form-label">Select Year</label>
            <select v-model="year" class="form-select">
              <option value="">Select year</option>
              <option
                v-for="item in years"
                :key="item"
                :value="item"
              >
                {{ item }}
              </option>
            </select>
          </div>
        </div>

        <button
          class="btn btn-primary me-2"
          :disabled="loading || !month || !year"
          @click="generateReport"
        >
          {{ loading ? 'Submitting...' : 'Generate Report' }}
        </button>

        <button
          class="btn btn-outline-primary"
          :disabled="checking || !taskId"
          @click="checkStatus"
        >
          {{ checking ? 'Checking...' : 'Check Report Status' }}
        </button>

        <div v-if="message" class="alert alert-info mt-3 mb-0">
          {{ message }}
        </div>

        <div v-if="error" class="alert alert-danger mt-3 mb-0">
          {{ error }}
        </div>
      </div>
    </div>

    <div class="card shadow-sm">
      <div class="card-body p-4">
        <h5 class="mb-3">Report Details</h5>

        <p><strong>Selected Month:</strong> {{ selectedMonthLabel || 'Not selected' }}</p>
        <p><strong>Task ID:</strong> {{ taskId || 'Not generated' }}</p>
        <p>
          <strong>Report Status:</strong>
          <span class="badge bg-secondary">{{ status }}</span>
        </p>

        <button
          v-if="downloadUrl"
          class="btn btn-success"
          @click="downloadReport"
        >
          Download Monthly Report
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AdminMonthlyReportsView',

  data() {
    return {
      month: '',
      year: new Date().getFullYear(),
      loading: false,
      checking: false,
      message: '',
      error: '',
      taskId: '',
      status: 'Not started',
      downloadUrl: '',

      months: [
        { value: '01', label: 'January' },
        { value: '02', label: 'February' },
        { value: '03', label: 'March' },
        { value: '04', label: 'April' },
        { value: '05', label: 'May' },
        { value: '06', label: 'June' },
        { value: '07', label: 'July' },
        { value: '08', label: 'August' },
        { value: '09', label: 'September' },
        { value: '10', label: 'October' },
        { value: '11', label: 'November' },
        { value: '12', label: 'December' }
      ]
    }
  },

  computed: {
    years() {
      const currentYear = new Date().getFullYear()
      return Array.from(
        { length: 5 },
        (_, index) => currentYear - index
      )
    },

    selectedMonthLabel() {
      const selected = this.months.find(
        item => item.value === this.month
      )

      return selected
        ? `${selected.label} ${this.year}`
        : ''
    }
  },

  methods: {
    async generateReport() {
      this.loading = true
      this.error = ''
      this.message = ''
      this.taskId = ''
      this.downloadUrl = ''
      this.status = 'Pending'

      try {
        const response = await fetch(
          'http://localhost:5000/api/admin/reports/monthly/generate',
          {
            method: 'POST',
            credentials: 'include',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({
              month: this.month,
              year: this.year
            })
          }
        )

        const result = await response.json()

        if (!response.ok) {
          throw new Error(result.error || 'Unable to generate report')
        }

        this.taskId = result.task_id || ''
        this.status = result.status || 'Pending'
        this.message = result.message || 'Report generation started.'

        if (result.download_url) {
          this.downloadUrl = result.download_url
          this.status = 'Completed'
        }
      } catch (err) {
        this.error = err.message
        this.status = 'Failed'
      } finally {
        this.loading = false
      }
    },

    async checkStatus() {
      if (!this.taskId) return

      this.checking = true
      this.error = ''

      try {
        const response = await fetch(
          `http://localhost:5000/api/admin/reports/monthly/status/${encodeURIComponent(this.taskId)}`,
          {
            method: 'GET',
            credentials: 'include'
          }
        )

        const result = await response.json()

        if (!response.ok) {
          throw new Error(result.error || 'Unable to check report status')
        }

        this.status = result.status || 'Pending'
        this.message = result.message || 'Report status updated.'
        this.downloadUrl = result.download_url || ''

        if (this.status.toLowerCase() === 'completed' && !this.downloadUrl) {
          this.message = 'Report completed, but the download URL was not provided.'
        }
      } catch (err) {
        this.error = err.message
      } finally {
        this.checking = false
      }
    },

    downloadReport() {
      if (this.downloadUrl) {
        window.open(this.downloadUrl, '_blank')
      }
    },

    goBack() {
      this.$router.push('/admin/dashboard')
    }
  }
}
</script>
