
<template>
  <div class="result-management container-fluid">
    <div class="d-flex justify-content-between align-items-center flex-wrap mb-4">
      <div>
        <h3 class="mb-1">Result Management</h3>
        <p class="text-muted mb-0">
          View, manage and publish examination results.
        </p>
      </div>

      <button class="btn btn-outline-primary" @click="fetchResults">
        Refresh Results
      </button>
    </div>

    <!-- STATISTICS -->
    <div class="row g-3 mb-4">
      <div class="col-md-4">
        <div class="stat-card">
          <h6>Total Results</h6>
          <h3>{{ results.length }}</h3>
        </div>
      </div>

      <div class="col-md-4">
        <div class="stat-card">
          <h6>Pending Publication</h6>
          <h3>{{ pendingCount }}</h3>
        </div>
      </div>

      <div class="col-md-4">
        <div class="stat-card">
          <h6>Published Results</h6>
          <h3>{{ publishedCount }}</h3>
        </div>
      </div>
    </div>

    <!-- SEARCH AND FILTERS -->
    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-5">
            <label class="form-label">Search Results</label>
            <input
              v-model="searchQuery"
              type="text"
              class="form-control"
              placeholder="Search student, examination or examiner"
            />
          </div>

          <div class="col-md-4">
            <label class="form-label">Examination</label>
            <select v-model="selectedExamination" class="form-select">
              <option value="">All Examinations</option>
              <option
                v-for="exam in examinations"
                :key="exam"
                :value="exam"
              >
                {{ exam }}
              </option>
            </select>
          </div>

          <div class="col-md-3">
            <label class="form-label">Publication Status</label>
            <select v-model="selectedStatus" class="form-select">
              <option value="">All Statuses</option>
              <option value="Pending">Pending</option>
              <option value="Published">Published</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <!-- ERROR MESSAGE -->
    <div v-if="errorMessage" class="alert alert-danger">
      {{ errorMessage }}
    </div>

    <!-- RESULTS TABLE -->
    <div class="card shadow-sm">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 class="mb-0">Examination Results</h5>
          <span class="text-muted">
            {{ filteredResults.length }} result(s)
          </span>
        </div>

        <div v-if="loading" class="text-center py-4">
          Loading results...
        </div>

        <div
          v-else-if="filteredResults.length === 0"
          class="text-center text-muted py-5"
        >
          No examination results found.
        </div>

        <div v-else class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Student</th>
                <th>Examination</th>
                <th>Examiner</th>
                <th>Marks</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="result in filteredResults"
                :key="result.result_id"
              >
                <td>
                  <strong>{{ result.student_name }}</strong>
                  <div class="small text-muted">
                    {{ result.student_email }}
                  </div>
                </td>

                <td>{{ result.examination_name }}</td>

                <td>{{ result.examiner_name }}</td>

                <td>
                  {{ result.marks_obtained }} /
                  {{ result.total_marks }}
                </td>

                <td>
                  <span
                    class="badge"
                    :class="isPublished(result) ? 'bg-success' : 'bg-warning text-dark'"
                  >
                    {{ isPublished(result) ? "Published" : "Pending" }}
                  </span>
                </td>

                <td>
                  <button
                    class="btn btn-sm btn-outline-primary me-2 mb-1"
                    @click="viewResult(result)"
                  >
                    View
                  </button>

                  <button
                    v-if="!isPublished(result)"
                    class="btn btn-sm btn-success mb-1"
                    :disabled="publishingId === result.result_id"
                    @click="publishResult(result)"
                  >
                    {{
                      publishingId === result.result_id
                        ? "Publishing..."
                        : "Publish"
                    }}
                  </button>

                  <span
                    v-else
                    class="text-success small"
                  >
                    Published
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- RESULT DETAILS MODAL -->
    <div
      v-if="selectedResult"
      class="modal-backdrop-custom"
      @click.self="selectedResult = null"
    >
      <div class="result-modal">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 class="mb-0">Result Details</h5>
          <button
            class="btn-close"
            @click="selectedResult = null"
          ></button>
        </div>

        <hr />

        <div class="detail-row">
          <strong>Student:</strong>
          <span>{{ selectedResult.student_name }}</span>
        </div>

        <div class="detail-row">
          <strong>Email:</strong>
          <span>{{ selectedResult.student_email || "Not available" }}</span>
        </div>

        <div class="detail-row">
          <strong>Examination:</strong>
          <span>{{ selectedResult.examination_name }}</span>
        </div>

        <div class="detail-row">
          <strong>Examiner:</strong>
          <span>{{ selectedResult.examiner_name }}</span>
        </div>

        <div class="detail-row">
          <strong>Marks Obtained:</strong>
          <span>{{ selectedResult.marks_obtained }}</span>
        </div>

        <div class="detail-row">
          <strong>Maximum Marks:</strong>
          <span>{{ selectedResult.total_marks }}</span>
        </div>

        <div class="detail-row">
          <strong>Status:</strong>
          <span>{{ isPublished(selectedResult) ? "Published" : "Pending" }}</span>
        </div>

        <div class="mt-3">
          <strong>Examiner Remarks</strong>
          <p class="remarks-box mt-2">
            {{ selectedResult.remarks || "No remarks provided." }}
          </p>
        </div>

        <div class="text-end mt-3">
          <button
            v-if="!isPublished(selectedResult)"
            class="btn btn-success me-2"
            :disabled="publishingId === selectedResult.result_id"
            @click="publishResult(selectedResult)"
          >
            Publish Result
          </button>

          <button
            class="btn btn-secondary"
            @click="selectedResult = null"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "ResultManagement",

  data() {
    return {
      results: [],
      loading: false,
      errorMessage: "",
      searchQuery: "",
      selectedExamination: "",
      selectedStatus: "",
      selectedResult: null,
      publishingId: null
    };
  },

  computed: {
    examinations() {
      return [
        ...new Set(
          this.results.map(result => result.examination_name).filter(Boolean)
        )
      ];
    },

    pendingCount() {
      return this.results.filter(result => !this.isPublished(result)).length;
    },

    publishedCount() {
      return this.results.filter(result => this.isPublished(result)).length;
    },

    filteredResults() {
      return this.results.filter(result => {
        const query = this.searchQuery.toLowerCase();

        const matchesSearch =
          (result.student_name || "").toLowerCase().includes(query) ||
          (result.examination_name || "").toLowerCase().includes(query) ||
          (result.examiner_name || "").toLowerCase().includes(query) ||
          (result.student_email || "").toLowerCase().includes(query);

        const matchesExamination =
          !this.selectedExamination ||
          result.examination_name === this.selectedExamination;

        const status = this.isPublished(result)
          ? "Published"
          : "Pending";

        const matchesStatus =
          !this.selectedStatus || status === this.selectedStatus;

        return matchesSearch && matchesExamination && matchesStatus;
      });
    }
  },

  mounted() {
    this.fetchResults();
  },

  methods: {
    isPublished(result) {
      return String(result.status || "").toLowerCase() === "published";
    },

    async fetchResults() {
      this.loading = true;
      this.errorMessage = "";

      try {
        const response = await fetch(
          "http://localhost:5000/api/admin/results",
          {
            method: "GET",
            credentials: "include"
          }
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Failed to fetch results.");
        }

        this.results = data.results || [];
      } catch (error) {
        this.errorMessage = error.message;
      } finally {
        this.loading = false;
      }
    },

    viewResult(result) {
      this.selectedResult = result;
    },

    async publishResult(result) {
      const confirmed = window.confirm(
        `Are you sure you want to publish the result of ${result.student_name}?`
      );

      if (!confirmed) return;

      this.publishingId = result.result_id;
      this.errorMessage = "";

      try {
        const response = await fetch(
          `http://localhost:5000/api/admin/results/${result.result_id}/publish`,
          {
            method: "PUT",
            credentials: "include",
            headers: {
              "Content-Type": "application/json"
            }
          }
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Failed to publish result.");
        }

        const index = this.results.findIndex(
          item => item.result_id === result.result_id
        );

        if (index !== -1) {
          this.results[index].status = "Published";
        }

        if (this.selectedResult) {
          this.selectedResult.status = "Published";
        }

        alert(data.message || "Result published successfully.");
      } catch (error) {
        this.errorMessage = error.message;
      } finally {
        this.publishingId = null;
      }
    }
  }
};
</script>

<style scoped>
.result-management {
  padding: 20px;
}

.stat-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 20px;
  height: 100%;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.04);
}

.stat-card h6 {
  color: #6b7280;
  margin-bottom: 10px;
}

.stat-card h3 {
  font-weight: 700;
  margin-bottom: 0;
}

.table th {
  white-space: nowrap;
}

.modal-backdrop-custom {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 15px;
  z-index: 2000;
}

.result-modal {
  background: white;
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
  padding: 25px;
  border-radius: 12px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding: 10px 0;
  border-bottom: 1px solid #eee;
}

.detail-row span {
  text-align: right;
}

.remarks-box {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 12px;
  min-height: 50px;
  white-space: pre-wrap;
}
</style>
