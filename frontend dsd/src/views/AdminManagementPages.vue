
<template>
  <div class="management-page">
    <div class="page-header">
      <div>
        <h2>{{ pageTitle }}</h2>
        <p>{{ pageDescription }}</p>
      </div>
      <span class="status-label">Admin Panel</span>
    </div>

    <!-- EXAMINERS MANAGEMENT -->
    <div v-if="currentPage === 'Examiners'">
      <div class="content-card">
        <div class="toolbar">
          <div>
            <h4>All Examiners</h4>
            <p class="muted">Manage examiner registrations and approvals.</p>
          </div>

          <input
            v-model="searchQuery"
            type="text"
            class="form-control search-input"
            placeholder="Search by name or email..."
          />
        </div>

        <div class="d-flex flex-wrap gap-2 mb-4">
          <button
            v-for="status in ['All', 'Pending', 'Approved']"
            :key="status"
            class="btn"
            :class="selectedStatus === status ? 'btn-primary' : 'btn-outline-secondary'"
            @click="selectedStatus = status"
          >
            {{ status }}
          </button>
        </div>

        <p v-if="loading" class="text-center py-3">
          Loading examiners...
        </p>

        <p v-if="loadError" class="text-danger">
          {{ loadError }}
        </p>

        <div v-if="!loading && !loadError" class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>ID</th>
                <th>Examiner Name</th>
                <th>Email</th>
                <th>Status</th>
                <th>Assigned Examinations</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="examiner in filteredExaminers"
                :key="examiner.id"
              >
                <td>{{ examiner.id }}</td>
                <td>{{ examiner.full_name }}</td>
                <td>{{ examiner.email }}</td>
                <td>
                  <span
                    class="badge"
                    :class="{
                      'bg-success': examiner.status === 'Approved',
                      'bg-warning text-dark': examiner.status === 'Pending'
                    }"
                  >
                    {{ examiner.status }}
                  </span>
                </td>
                <td>{{ examiner.assigned_examinations }}</td>
                <td>
                  <button
                    class="btn btn-sm btn-outline-primary me-2"
                    @click="viewExaminer(examiner)"
                  >
                    View
                  </button>

                  <button
                    v-if="examiner.status === 'Pending'"
                    class="btn btn-sm btn-success"
                    @click="approveExaminer(examiner)"
                  >
                    Approve
                  </button>
                </td>
              </tr>

              <tr v-if="filteredExaminers.length === 0">
                <td colspan="6" class="empty-state">
                  No examiner records available.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="selectedExaminer" class="content-card mt-4">
        <div class="d-flex justify-content-between">
          <h4>Examiner Details</h4>

          <button
            class="btn btn-sm btn-outline-secondary"
            @click="selectedExaminer = null"
          >
            Close
          </button>
        </div>

        <p><strong>ID:</strong> {{ selectedExaminer.id }}</p>
        <p><strong>Name:</strong> {{ selectedExaminer.full_name }}</p>
        <p><strong>Email:</strong> {{ selectedExaminer.email }}</p>
        <p><strong>Status:</strong> {{ selectedExaminer.status }}</p>
        <p>
          <strong>Assigned Examinations:</strong>
          {{ selectedExaminer.assigned_examinations }}
        </p>
      </div>
    </div>

    <!-- STUDENTS MANAGEMENT -->
    <div v-else-if="currentPage === 'Students'">
      <div class="content-card">
        <div class="toolbar">
          <div>
            <h4>All Students</h4>
            <p class="muted">View and manage registered students.</p>
          </div>

          <input
            v-model="searchQuery"
            type="text"
            class="form-control search-input"
            placeholder="Search by student name or email..."
          />
        </div>

        <p v-if="studentLoading" class="text-center py-3">
          Loading students...
        </p>

        <p v-if="studentError" class="text-danger">
          {{ studentError }}
        </p>

        <div
          v-if="!studentLoading && !studentError"
          class="table-responsive"
        >
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>ID</th>
                <th>Student Name</th>
                <th>Email</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="student in filteredStudents"
                :key="student.id"
              >
                <td>{{ student.id }}</td>
                <td>{{ student.full_name }}</td>
                <td>{{ student.email }}</td>
                <td>
                  <span
                    class="badge"
                    :class="student.status === 'Active'
                      ? 'bg-success'
                      : 'bg-secondary'"
                  >
                    {{ student.status }}
                  </span>
                </td>
                <td>
                  <button
                    class="btn btn-sm btn-outline-primary"
                    @click="viewStudent(student)"
                  >
                    View
                  </button>
                </td>
              </tr>

              <tr v-if="filteredStudents.length === 0">
                <td colspan="5" class="empty-state">
                  No student records available.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="selectedStudent" class="content-card mt-4">
        <div class="d-flex justify-content-between">
          <h4>Student Details</h4>

          <button
            class="btn btn-sm btn-outline-secondary"
            @click="selectedStudent = null"
          >
            Close
          </button>
        </div>

        <p><strong>ID:</strong> {{ selectedStudent.id }}</p>
        <p><strong>Name:</strong> {{ selectedStudent.full_name }}</p>
        <p><strong>Email:</strong> {{ selectedStudent.email }}</p>
        <p><strong>Status:</strong> {{ selectedStudent.status }}</p>
      </div>
    </div>

    <!-- RESULTS MANAGEMENT -->
    <div v-else-if="currentPage === 'Results'">
      <div class="content-card mb-4">
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
          <div>
            <h4 class="mb-1">Examination Results</h4>
            <p class="muted mb-0">Review evaluations and publish results for completed examinations.</p>
          </div>
          <button class="btn btn-outline-primary" @click="loadResults" :disabled="resultsLoading">
            {{ resultsLoading ? 'Refreshing...' : 'Refresh Results' }}
          </button>
        </div>

        <div class="summary-grid results-summary">
          <div class="summary-card">
            <span>Total Evaluations</span>
            <h2>{{ results.length }}</h2>
          </div>
          <div class="summary-card">
            <span>Published</span>
            <h2>{{ publishedResultsCount }}</h2>
          </div>
          <div class="summary-card">
            <span>Not Published</span>
            <h2>{{ unpublishedResultsCount }}</h2>
          </div>
        </div>

        <div v-if="resultsError" class="alert alert-danger">{{ resultsError }}</div>
        <div v-if="resultsMessage" class="alert alert-success">{{ resultsMessage }}</div>

        <div class="toolbar">
          <div>
            <h5 class="mb-1">All Student Results</h5>
            <p class="muted mb-0">Search by student, course, examination or examiner.</p>
          </div>
          <input
            v-model="resultsSearch"
            type="text"
            class="form-control search-input"
            placeholder="Search results..."
          />
        </div>

        <p v-if="resultsLoading" class="text-center py-4">Loading examination results...</p>
        <div v-else-if="!resultsError && filteredResults.length === 0" class="empty-state">
          No examination results found.
        </div>
        <div v-else-if="!resultsLoading && filteredResults.length" class="table-responsive">
          <table class="table table-hover align-middle">
            <thead>
              <tr>
                <th>Result ID</th>
                <th>Student</th>
                <th>Course</th>
                <th>Examination</th>
                <th>Examiner</th>
                <th>Marks</th>
                <th>Result</th>
                <th>Publication</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in filteredResults" :key="resultKey(item)">
                <td>{{ resultKey(item) }}</td>
                <td>{{ item.student_name || item.full_name || 'Not available' }}</td>
                <td>{{ item.course_name || 'Not available' }}</td>
                <td>{{ item.examination_name || item.exam_name || 'Not available' }}</td>
                <td>{{ item.examiner_name || item.examiner_full_name || 'Not available' }}</td>
                <td>{{ item.total_marks ?? '-' }} / {{ item.max_marks ?? item.maximum_marks ?? '-' }}</td>
                <td>
                  <span class="badge" :class="(item.result_status || item.status) === 'Passed' ? 'bg-success' : (item.result_status || item.status) === 'Failed' ? 'bg-danger' : 'bg-secondary'">
                    {{ item.result_status || item.status || 'Not evaluated' }}
                  </span>
                </td>
                <td>
                  <span class="badge" :class="isPublished(item) ? 'bg-success' : 'bg-warning text-dark'">
                    {{ isPublished(item) ? 'Published' : 'Not Published' }}
                  </span>
                </td>
                <td>
                  <button class="btn btn-sm btn-outline-primary me-1 mb-1" @click="selectedResult = item">
                    View
                  </button>
                  <button
                    v-if="!isPublished(item)"
                    class="btn btn-sm btn-success mb-1"
                    @click="publishResults(item)"
                    :disabled="publishingExamId === Number(item.examination_id) || !item.examination_id"
                  >
                    {{ publishingExamId === Number(item.examination_id) ? 'Publishing...' : 'Publish exam' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="selectedResult" class="content-card">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h4 class="mb-0">Result Details</h4>
          <button class="btn btn-sm btn-outline-secondary" @click="selectedResult = null">Close</button>
        </div>
        <div class="row">
          <div class="col-md-6 mb-2"><strong>Result ID:</strong> {{ resultKey(selectedResult) }}</div>
          <div class="col-md-6 mb-2"><strong>Student:</strong> {{ selectedResult.student_name || selectedResult.full_name || 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Course:</strong> {{ selectedResult.course_name || 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Examination:</strong> {{ selectedResult.examination_name || selectedResult.exam_name || 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Exam Type:</strong> {{ selectedResult.exam_type || 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Examiner:</strong> {{ selectedResult.examiner_name || selectedResult.examiner_full_name || 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Total Marks:</strong> {{ selectedResult.total_marks ?? 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Maximum Marks:</strong> {{ selectedResult.max_marks ?? selectedResult.maximum_marks ?? 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Status:</strong> {{ selectedResult.result_status || selectedResult.status || 'Not available' }}</div>
          <div class="col-md-6 mb-2"><strong>Evaluation Date:</strong> {{ selectedResult.evaluation_date || 'Not available' }}</div>
          <div class="col-12 mt-2"><strong>Remarks:</strong><p class="mb-0">{{ selectedResult.remarks || 'No remarks provided.' }}</p></div>
        </div>
      </div>
    </div>

    <!-- REPORTS MANAGEMENT -->
<div v-else-if="currentPage === 'Reports'">

  <!-- REPORT LOADING / ERROR -->
  <p v-if="reportsLoading" class="text-center py-3">
    Loading reports...
  </p>

  <p v-if="reportsError" class="text-danger">
    {{ reportsError }}
  </p>

  <div v-if="!reportsLoading && !reportsError">

    <!-- SUMMARY CARDS -->
    <div class="summary-grid">

      <div class="summary-card">
        <span>Total Examinations</span>
        <h2>{{ reports.examinations.total }}</h2>
      </div>

      <div class="summary-card">
        <span>Total Students</span>
        <h2>{{ reports.students.total }}</h2>
      </div>

      <div class="summary-card">
        <span>Total Examiners</span>
        <h2>{{ reports.examiners.total }}</h2>
      </div>

      <div class="summary-card">
        <span>Completed Examinations</span>
        <h2>{{ reports.examinations.completed }}</h2>
      </div>

    </div>

    <!-- EXAMINATION REPORTS -->
    <div class="content-card mb-4">
      <h4>Examination Reports</h4>
      <p class="muted">Overview of examination progress.</p>

      <div class="report-grid">

        <div class="report-item">
          <h5>Total Examinations</h5>
          <h3>{{ reports.examinations.total }}</h3>
        </div>

        <div class="report-item">
          <h5>Completed Examinations</h5>
          <h3>{{ reports.examinations.completed }}</h3>
        </div>

        <div class="report-item">
          <h5>Published Examinations</h5>
          <h3>{{ reports.examinations.published }}</h3>
        </div>

      </div>
    </div>

    <!-- BOOKING REPORTS -->
    <div class="content-card mb-4">
      <h4>Booking Reports</h4>
      <p class="muted">Overview of student examination bookings.</p>

      <div class="report-grid">

        <div class="report-item">
          <h5>Total Bookings</h5>
          <h3>{{ reports.bookings.total }}</h3>
        </div>

        <div class="report-item">
          <h5>Active Bookings</h5>
          <h3>{{ reports.bookings.active }}</h3>
        </div>

        <div class="report-item">
          <h5>Cancelled Bookings</h5>
          <h3>{{ reports.bookings.cancelled }}</h3>
        </div>

      </div>
    </div>

    <!-- EVALUATION REPORTS -->
    <div class="content-card">
      <h4>Evaluation Reports</h4>
      <p class="muted">Overview of examiner evaluation progress.</p>

      <div class="report-grid">

        <div class="report-item">
          <h5>Submitted Evaluations</h5>
          <h3>{{ reports.evaluations.submitted }}</h3>
        </div>

        <div class="report-item">
          <h5>Pending Evaluations</h5>
          <h3>{{ reports.evaluations.pending }}</h3>
        </div>

      </div>
    </div>

  </div>
</div>
</div>
</template>

<script>
export default {
  name: "AdminManagementPages",

  props: {
    section: {
      type: String,
      required: true
    }
  },

  data() {
    return {
      searchQuery: "",
      selectedStatus: "All",

      // Examiner data
      examiners: [],
      selectedExaminer: null,
      loading: false,
      loadError: "",

      // Student data
      students: [],
      selectedStudent: null,
      studentLoading: false,
      studentError: "",
      // Results data
      results: [],
      resultsLoading: false,
      resultsError: "",
      resultsMessage: "",
      resultsSearch: "",
      selectedResult: null,
      publishingExamId: null,

      // Reports data
reports: {
  examinations: {
    total: 0,
    completed: 0,
    published: 0
  },
  students: {
    total: 0
  },
  examiners: {
    total: 0
  },
  bookings: {
    total: 0,
    active: 0,
    cancelled: 0
  },
  evaluations: {
    pending: 0,
    submitted: 0
  }
},
reportsLoading: false,
reportsError: ""
    };
  },

  computed: {
    currentPage() {
      const section = this.section.toLowerCase();

      if (section.includes("examiner")) return "Examiners";
      if (section.includes("student")) return "Students";
      if (section.includes("slot")) return "Slot Management";
      if (section.includes("result")) return "Results";
      if (section.includes("report")) return "Reports";

      return this.section;
    },

    pageTitle() {
      const titles = {
        Examiners: "Examiners Management",
        Students: "Students Management",
        "Slot Management": "Slot Management",
        Results: "Results Management",
        Reports: "Reports Management"
      };

      return titles[this.currentPage] || this.currentPage;
    },

    pageDescription() {
      const descriptions = {
        Examiners: "View and manage registered examiners.",
        Students: "View and manage registered students.",
        "Slot Management": "Manage examination slots and examiner assignments.",
        Results: "View, manage and publish examination results.",
        Reports: "View examination statistics and generate reports."
      };

      return descriptions[this.currentPage] || "";
    },

    filteredExaminers() {
      const search = this.searchQuery.toLowerCase();

      return (this.examiners || []).filter(examiner => {
        const name = (examiner.full_name || "").toLowerCase();
        const email = (examiner.email || "").toLowerCase();

        const matchesSearch =
          name.includes(search) || email.includes(search);

        const matchesStatus =
          this.selectedStatus === "All" ||
          examiner.status === this.selectedStatus;

        return matchesSearch && matchesStatus;
      });
    },

    filteredStudents() {
      const search = this.searchQuery.toLowerCase();

      return (this.students || []).filter(student => {
        const name = (student.full_name || "").toLowerCase();
        const email = (student.email || "").toLowerCase();

        return name.includes(search) || email.includes(search);
      });
    }
,
    filteredResults() {
      const query = this.resultsSearch.trim().toLowerCase();
      if (!query) return this.results;
      return this.results.filter(item => {
        const fields = [
          item.student_name, item.full_name, item.course_name,
          item.examination_name, item.exam_name, item.examiner_name,
          item.examiner_full_name, item.result_status, item.status
        ];
        return fields.some(value => String(value || "").toLowerCase().includes(query));
      });
    },
    publishedResultsCount() {
      return this.results.filter(item => this.isPublished(item)).length;
    },
    unpublishedResultsCount() {
      return this.results.length - this.publishedResultsCount;
    }
  },

  methods: {
    // LOAD EXAMINERS
    async loadExaminers() {
      this.loading = true;
      this.loadError = "";

      try {
        const response = await fetch(
          "http://localhost:5000/api/admin/examiners",
          {
            method: "GET",
            credentials: "include"
          }
        );

        const result = await response.json();

        if (!response.ok) {
          throw new Error(result.error || "Unable to load examiners.");
        }

        this.examiners = (result.examiners || []).map(examiner => ({
          ...examiner,
          status: Number(examiner.is_active) === 1
            ? "Approved"
            : "Pending",
          assigned_examinations: 0
        }));

      } catch (error) {
        console.error("Loading examiners failed:", error);
        this.loadError = error.message;
      } finally {
        this.loading = false;
      }
    },

    // VIEW EXAMINER
    viewExaminer(examiner) {
      this.selectedExaminer = examiner;
    },

    // APPROVE EXAMINER
    async approveExaminer(examiner) {
      try {
        const response = await fetch(
          `http://localhost:5000/api/admin/approve/${examiner.id}`,
          {
            method: "PUT",
            credentials: "include"
          }
        );

        const result = await response.json();

        if (!response.ok) {
          throw new Error(result.error || "Unable to approve examiner.");
        }

        examiner.status = "Approved";
        examiner.is_active = 1;

        if (
          this.selectedExaminer &&
          this.selectedExaminer.id === examiner.id
        ) {
          this.selectedExaminer.status = "Approved";
          this.selectedExaminer.is_active = 1;
        }

        alert("Examiner approved successfully.");

      } catch (error) {
        console.error("Approval error:", error);
        alert(error.message || "Unable to connect to the backend.");
      }
    },

    // LOAD STUDENTS
    async loadStudents() {
      this.studentLoading = true;
      this.studentError = "";

      try {
        const response = await fetch(
          "http://localhost:5000/api/admin/students",
          {
            method: "GET",
            credentials: "include"
          }
        );

        const result = await response.json();

        if (!response.ok) {
          throw new Error(result.error || "Unable to load students.");
        }

        this.students = (result.enroll_students || []).map(student => ({
          ...student,
          status: Number(student.is_active) === 1
            ? "Active"
            : "Inactive"
        }));

      } catch (error) {
        console.error("Loading students failed:", error);
        this.studentError = error.message;
      } finally {
        this.studentLoading = false;
      }
    },
    // RESULTS MANAGEMENT
    resultKey(item) {
      return item.result_id ?? item.evaluation_id ?? item.id ?? item.booking_id ?? "-";
    },

    isPublished(item) {
      return item.is_published === true || Number(item.is_published) === 1;
    },

    async loadResults() {
      this.resultsLoading = true;
      this.resultsError = "";
      this.resultsMessage = "";

      try {
        const response = await fetch("http://localhost:5000/api/admin/results", {
          method: "GET",
          credentials: "include"
        });
        const result = await response.json();
        if (!response.ok) {
          throw new Error(result.error || result.message || "Unable to load results.");
        }
        this.results = Array.isArray(result.results) ? result.results : [];
      } catch (error) {
        console.error("Loading results failed:", error);
        this.resultsError = error.message || "Unable to load results.";
        this.results = [];
      } finally {
        this.resultsLoading = false;
      }
    },

    async publishResults(item) {
      const examinationId = Number(item.examination_id);
      if (!examinationId) {
        this.resultsError = "Examination ID is missing for this result.";
        return;
      }

      const examinationName = item.examination_name || item.exam_name || "this examination";
      if (!window.confirm(`Publish all evaluated results for ${examinationName}?`)) return;

      this.publishingExamId = examinationId;
      this.resultsError = "";
      this.resultsMessage = "";

      try {
        const response = await fetch(
          `http://localhost:5000/api/admin/examinations/${examinationId}/publish-results`,
          { method: "PUT", credentials: "include" }
        );
        const result = await response.json();
        if (!response.ok) {
          throw new Error(result.error || result.message || "Unable to publish results.");
        }
        this.resultsMessage = result.message || "Examination results published successfully.";
        await this.loadResults();
      } catch (error) {
        console.error("Publishing results failed:", error);
        this.resultsError = error.message || "Unable to publish results.";
      } finally {
        this.publishingExamId = null;
      }
    },

    // LOAD REPORTS
async loadReports() {
  this.reportsLoading = true;
  this.reportsError = "";

  try {
    const response = await fetch(
      "http://localhost:5000/api/admin/reports/overview",
      {
        method: "GET",
        credentials: "include"
      }
    );

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || "Unable to load reports.");
    }

    this.reports = {
      examinations: result.examinations || {
        total: 0,
        completed: 0,
        published: 0
      },
      students: result.students || { total: 0 },
      examiners: result.examiners || { total: 0 },
      bookings: result.bookings || {
        total: 0,
        active: 0,
        cancelled: 0
      },
      evaluations: result.evaluations || {
        pending: 0,
        submitted: 0
      }
    };

  } catch (error) {
    console.error("Loading reports failed:", error);
    this.reportsError = error.message;
  } finally {
    this.reportsLoading = false;
  }
},

    // VIEW STUDENT
    viewStudent(student) {
      this.selectedStudent = student;
    }
  },

  mounted() {
  if (this.currentPage === "Examiners") {
    this.loadExaminers();
  }

  if (this.currentPage === "Students") {
    this.loadStudents();
  }

  if (this.currentPage === "Results") {
    this.loadResults();
  }

  if (this.currentPage === "Reports") {
    this.loadReports();
  }
},

  watch: {
    section() {
      this.searchQuery = "";
      this.selectedStatus = "All";
      this.selectedExaminer = null;
      this.selectedStudent = null;

      if (this.currentPage === "Examiners") {
        this.loadExaminers();
      }

      this.selectedResult = null;
      this.resultsSearch = "";

      if (this.currentPage === "Students") {
        this.loadStudents();
      }

      if (this.currentPage === "Results") {
        this.loadResults();
      }

     if (this.currentPage === "Reports") {
  this.loadReports();
}
    }
  }
};
</script>

<style scoped>
.management-page {
  padding: 25px;
  color: #263445;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
  gap: 15px;
}

.page-header h2 {
  font-size: 26px;
  font-weight: 700;
  margin-bottom: 6px;
}

.page-header p,
.muted {
  color: #788493;
  font-size: 14px;
}

.status-label {
  background: #e8f0ff;
  color: #2859a8;
  padding: 8px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.content-card,
.summary-card {
  background: white;
  border: 1px solid #e8edf2;
  border-radius: 12px;
  padding: 22px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
}

.content-card h4 {
  font-size: 19px;
  font-weight: 650;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 22px;
}

.search-input {
  max-width: 300px;
  border-radius: 8px;
  padding: 10px 13px;
}

.table {
  margin-bottom: 0;
  white-space: nowrap;
}

.table thead th {
  background: #f5f7fa;
  color: #566273;
  font-size: 13px;
  padding: 14px;
}

.table tbody td {
  padding: 14px;
}

.empty-state {
  text-align: center;
  padding: 65px 20px !important;
  white-space: normal;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
  margin-bottom: 25px;
}

.summary-card span {
  color: #778394;
  font-size: 13px;
}

.summary-card h2 {
  font-size: 28px;
  font-weight: 700;
  margin-top: 12px;
}

.report-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  margin-top: 22px;
}

.report-item {
  padding: 20px;
  border: 1px solid #e8edf2;
  border-radius: 10px;
}

.report-item h5 {
  font-size: 16px;
  font-weight: 650;
}

.report-item p {
  color: #788493;
  font-size: 13px;
  margin: 8px 0 0;
}

@media (max-width: 768px) {
  .management-page {
    padding: 15px;
  }

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .report-grid {
    grid-template-columns: 1fr;
  }

  .toolbar {
    align-items: stretch;
    flex-direction: column;
  }

  .search-input {
    max-width: 100%;
  }
}
</style>
