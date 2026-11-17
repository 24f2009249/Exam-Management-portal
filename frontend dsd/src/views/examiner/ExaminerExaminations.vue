
<template>
  <div>
    <div class="content-card">
      <div class="section-heading">
        <div>
          <h5>My Assigned Examinations</h5>
          <p class="text-muted mb-0">
            View the examinations assigned to you.
          </p>
        </div>

        <span class="status-pill">
          {{ examinations.length }} Examinations
        </span>
      </div>

      <!-- Search -->
      <div class="mb-3">
        <input
          v-model="search"
          type="text"
          class="form-control search-input"
          placeholder="Search by examination name or ID"
        />
      </div>

      <!-- Examination table -->
      <div class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>Exam ID</th>
              <th>Examination Name</th>
              <th>Exam Type</th>
              <th>Status</th>
              <th>Slot Creation</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="exam in filteredExaminations"
              :key="exam.id"
            >
              <td>{{ exam.id }}</td>

              <td>
                <strong>{{ exam.name || 'Unnamed Examination' }}</strong>
              </td>

              <td>{{ exam.exam_type || 'Not specified' }}</td>

              <td>
                <span class="status-pill">
                  {{ exam.status || 'Assigned' }}
                </span>
              </td>

              <td>
                <span
                  :class="isSlotCreationOpen(exam)
                    ? 'text-success'
                    : 'text-secondary'"
                >
                  {{
                    isSlotCreationOpen(exam)
                      ? 'Open'
                      : 'Closed'
                  }}
                </span>
              </td>

              <td>
                <button
                  class="btn btn-sm btn-primary"
                  @click="$emit('view-examination', exam)"
                >
                  View Details
                </button>
              </td>
            </tr>

            <tr v-if="filteredExaminations.length === 0">
              <td colspan="6" class="empty-state">
                No examinations found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  examinations: {
    type: Array,
    default: () => []
  }
})

defineEmits(['view-examination'])

const search = ref('')

const filteredExaminations = computed(() => {
  const query = search.value.trim().toLowerCase()

  if (!query) {
    return props.examinations
  }

  return props.examinations.filter(exam =>
    String(exam.id || '').toLowerCase().includes(query) ||
    String(exam.name || '').toLowerCase().includes(query) ||
    String(exam.exam_type || '').toLowerCase().includes(query)
  )
})

function isSlotCreationOpen(exam) {
  if (exam.status && exam.status !== 'Slot Creation') {
    return false
  }

  if (!exam.slot_creation_start || !exam.slot_creation_end) {
    return false
  }

  const now = new Date()
  const start = new Date(exam.slot_creation_start)
  const end = new Date(exam.slot_creation_end)

  if (
    Number.isNaN(start.getTime()) ||
    Number.isNaN(end.getTime())
  ) {
    return false
  }

  return now >= start && now <= end
}
</script>

<style scoped>
.content-card {
  background: white;
  border: 1px solid #e5e9ef;
  border-radius: 10px;
  padding: 22px;
  box-shadow: 0 2px 7px rgba(0, 0, 0, 0.035);
}

.section-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.section-heading h5 {
  color: #263c58;
  font-weight: 650;
  margin-bottom: 5px;
}

.status-pill {
  display: inline-block;
  background: #e8f0fa;
  color: #31577f;
  padding: 5px 10px;
  border-radius: 20px;
  font-size: 12px;
  white-space: nowrap;
}

.search-input {
  max-width: 450px;
}

.table thead th {
  background: #eaf0f7;
  color: #263c58;
  white-space: nowrap;
}

.table td {
  white-space: nowrap;
}

.empty-state {
  color: #77869a;
  text-align: center;
  padding: 25px;
}

@media (max-width: 600px) {
  .section-heading {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
