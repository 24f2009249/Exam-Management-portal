
<template>
  <div>
    <h5 class="mb-3">Dashboard Overview</h5>

    <!-- Statistics -->
    <div class="row g-3">
      <div class="col-md-6 col-xl-3">
        <div class="stat-card">
          <p>Assigned Examinations</p>
          <h2>{{ stats.assigned_examinations }}</h2>
        </div>
      </div>

      <div class="col-md-6 col-xl-3">
        <div class="stat-card">
          <p>Created Slots</p>
          <h2>{{ stats.created_slots }}</h2>
        </div>
      </div>

      <div class="col-md-6 col-xl-3">
        <div class="stat-card">
          <p>Students Booked</p>
          <h2>{{ stats.students_booked }}</h2>
        </div>
      </div>

      <div class="col-md-6 col-xl-3">
        <div class="stat-card">
          <p>Pending Evaluations</p>
          <h2>{{ stats.pending_evaluations }}</h2>
        </div>
      </div>
    </div>

    <!-- Assigned examinations and evaluation progress -->
    <div class="row g-3 mt-2">
      <div class="col-lg-7">
        <div class="content-card h-100">
          <h5>My Assigned Examinations</h5>

          <div v-if="examinations.length === 0" class="empty-state">
            No examinations have been assigned to you.
          </div>

          <div
            v-for="exam in examinations.slice(0, 5)"
            :key="exam.id"
            class="exam-summary"
          >
            <div>
              <strong>{{ exam.name }}</strong>
              <p class="text-muted small mb-1">
                {{ exam.exam_type }} · Examination ID: {{ exam.id }}
              </p>
              <span class="status-pill">{{ exam.status }}</span>
            </div>

            <button
              class="btn btn-sm btn-outline-primary"
              @click="$emit('view-examination', exam)"
            >
              View
            </button>
          </div>
        </div>
      </div>

      <div class="col-lg-5">
        <div class="content-card h-100">
          <h5>Evaluation Progress</h5>

          <div class="progress-row">
            <span>Pending</span>
            <strong>{{ stats.pending_evaluations }}</strong>
          </div>

          <div class="progress-row">
            <span>Completed</span>
            <strong>{{ stats.completed_evaluations }}</strong>
          </div>

          <div class="progress-row">
            <span>Total booked students</span>
            <strong>{{ stats.students_booked }}</strong>
          </div>

          <div class="progress mt-3" style="height: 12px">
            <div
              class="progress-bar"
              role="progressbar"
              :style="{ width: evaluationPercentage + '%' }"
            ></div>
          </div>

          <p class="text-muted small mt-2">
            {{ evaluationPercentage }}% evaluations completed
          </p>
        </div>
      </div>
    </div>

    <!-- Upcoming examinations -->
    <div class="content-card mt-3">
      <h5>Upcoming Assigned Examinations</h5>

      <div class="table-responsive">
        <table class="table align-middle">
          <thead>
            <tr>
              <th>Examination</th>
              <th>Type</th>
              <th>Date</th>
              <th>Status</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="exam in upcomingExaminations"
              :key="exam.id"
            >
              <td>{{ exam.name }}</td>
              <td>{{ exam.exam_type }}</td>
              <td>{{ exam.next_slot_date || '-' }}</td>
              <td>{{ exam.status }}</td>
            </tr>

            <tr v-if="upcomingExaminations.length === 0">
              <td colspan="4" class="text-center text-muted">
                No upcoming examinations found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  stats: {
    type: Object,
    required: true
  },
  examinations: {
    type: Array,
    default: () => []
  },
  upcomingExaminations: {
    type: Array,
    default: () => []
  },
  evaluationPercentage: {
    type: Number,
    default: 0
  }
})

defineEmits(['view-examination'])
</script>

<style scoped>
.stat-card,
.content-card {
  background: white;
  border: 1px solid #e5e9ef;
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 2px 7px rgba(0, 0, 0, 0.035);
}

.stat-card {
  min-height: 125px;
}

.stat-card p {
  color: #68778b;
  margin-bottom: 8px;
}

.stat-card h2 {
  color: #1e3555;
  font-weight: 700;
}

.exam-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  border-bottom: 1px solid #edf0f4;
  padding: 14px 0;
}

.exam-summary:last-child {
  border-bottom: none;
}

.status-pill {
  display: inline-block;
  background: #e8f0fa;
  color: #31577f;
  padding: 4px 9px;
  border-radius: 20px;
  font-size: 12px;
}

.progress-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #edf0f4;
}

.table thead th {
  background: #eaf0f7;
  color: #263c58;
  white-space: nowrap;
}

.empty-state {
  color: #77869a;
  padding: 25px 5px;
  text-align: center;
}
</style>
